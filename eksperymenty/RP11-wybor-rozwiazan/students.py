"""RP11. Nine matched students per line. Same training loop, generator, scorer input and settings as RP10."""
from pathlib import Path
import gzip
import json
from fractions import Fraction
import math
import os
import subprocess
import sys
import time
import tarfile

from likelihood import ROOT,ARMS,questions,encode,digest
import numpy as np
from tokenizers import Tokenizer
import torch
import train
import budget
import audit
import generate
import infer
from protocol import file_digest


def read(arm,line):
    path=ROOT/f"L{line}/input"
    subprocess.run(["sha256sum","--quiet","-c",str(path/"choices.sha256")],check=True)
    master=questions(line)
    rows=[json.loads(r) for r in (path/f"{arm}.train.jsonl").read_bytes().splitlines()]
    assert len(rows)==len({r["id"] for r in rows})>=90 and arm in ARMS
    for v in rows:
        assert all(v[f]==master[v["id"]][f] for f in ("sygnatura","opis","szablon"))
    tok=Tokenizer.from_file("hf/1.5B/tokenizer.json")
    data=[encode(tok,v,v["odpowiedz"]) for v in rows]
    return data,np.array([(1,n,len(ids)-n) for ids,n in data],dtype=np.int64).T


def plan(line,rep,ev):
    file=ev/f"schedule-{rep}.json"
    seed=100*line+rep
    counts={a:read(a,line)[1] for a in ARMS}
    assert all(np.array_equal(counts[a][1],counts["N"][1]) for a in ARMS)
    target=np.array([round(sum(Fraction(int(counts[a][i].sum())*960,3*counts[a].shape[1]) for a in ARMS))
                     for i in range(3)],dtype=np.int64)
    if file.exists():
        p=json.loads(file.read_bytes())
        assert (p["z"],p["rep"],p["seed"])==(line,rep,seed)
        assert all(v["actual"]==target.tolist() for v in p["groups"].values())
        return file
    groups={}
    order=np.random.default_rng(seed+1000).permutation(120)
    for a in ARMS:
        for extra in (1,2,4,8):
            try:
                entry=budget.allocation(a,counts[a],seed,target,extra=extra)
                break
            except budget.AllocationUnavailable:
                print("constraint retry",a,seed,extra,flush=True)
        else:raise RuntimeError("no exact assignment")
        assert entry["actual"]==target.tolist()
        entry["bound"]=extra
        entry["batches"]=[entry["batches"][j] for j in order]
        groups[a]=entry
    mask=[int(math.ceil(max((counts[v][1]+counts[v][2])[groups[v]["batches"][j]].max()
                            for v in ARMS)/16)*16) for j in range(120)]
    for a in ARMS:groups[a]["pad"]=mask
    generate.atomic(file,dict(z=line,rep=rep,seed=seed,groups=groups))
    return file


def fit(line):
    root=ROOT/f"L{line}"
    ev=root/"evidence"
    train.TOP,train.OUT=root,ev
    torch.set_num_threads(1)
    assert torch.cuda.device_count()==1 and "5090" in torch.cuda.get_device_name(0)
    plans={r:plan(line,r,ev) for r in (1,2,3)}
    model,wrappers=train.load_base()
    for rep,file in plans.items():
        initial=set()
        for arm in map(str,np.random.default_rng(20261217+line*100+rep).permutation(ARMS)):
            tag=f"{arm}r{rep}"
            name=f"{tag}-z{line}"
            report=ev/f"{name}.stat.json"
            if not report.exists():
                train.run(model,wrappers,file,arm,tag,reader=read,comparisons=ARMS)
            stats=json.loads(report.read_bytes())
            assert stats["plan_sha256"]==file_digest(file)
            assert stats["steps"]==120 and stats["seed"]==100*line+rep
            initial.add(stats["initial"])
            saved=root/f"adaptery/data-z{line}/{tag}/adapters.safetensors"
            gg=Path(f"weights/{name}.gguf")
            assert file_digest(gg)==stats["gguf_sha256"] and file_digest(saved)==stats["weights_sha256"]
            audit.check(gg,saved)
        assert len(initial)==1
    print("RP11 trained",line,flush=True)


def exam(line):
    root=ROOT/f"L{line}"
    (root/"raw").mkdir(exist_ok=True)
    os.environ["LLAMA_ARG_N_GPU_LAYERS"]="all"
    origin=Path(f"rp10/L{line}/input")
    subprocess.run(["sha256sum","--quiet","-c",str(origin/"examquestions.sha256")],check=True)
    target=root/"input/test.jsonl"
    if not target.exists():target.write_bytes((origin/"test.jsonl").read_bytes())
    assert file_digest(target)==file_digest(origin/"test.jsonl")
    expected={q["id"]:q["prompt_hash"] for q in map(json.loads,Path("rp10/L11/raw/M0-test.jsonl").read_bytes().splitlines())}
    assert len(expected)==540
    results=[]
    stats=[]
    for rep in (1,2,3):
        for arm in ARMS:
            summary,values=infer.batch(root,line,arm,"test",rep)
            assert {v["id"]:v["prompt_hash"] for v in values}==expected and len(values)==540
            results.extend(values)
            stats.append(summary)
    assert len(results)==4860
    ranking=[json.loads(r) for r in (root/"evidence/choices.jsonl").read_bytes().splitlines()]
    train_hash={a:file_digest(root/f"input/{a}.train.jsonl") for a in ARMS}
    payload=json.dumps(dict(line=line,stats=stats,answers=results,ranking=ranking,train_hash=train_hash),ensure_ascii=False).encode()
    file=Path(f"rp10/L{line}-picked.json.gz")
    with file.open("wb") as stream,gzip.GzipFile(filename="",mode="wb",fileobj=stream,mtime=0) as writer:
        writer.write(payload)
    print("RP11 predictions",line,file_digest(file),flush=True)


def backup(line):
    root=ROOT/f"L{line}"
    ev=root/"evidence"
    target=Path(f"rp10/L{line}-selected.tar")
    paths=[ev/"choices.jsonl",root/"input/choices.sha256"]
    paths+=list(ev.glob("schedule-*.json"))+list(ev.glob("*.stat.json"))+list((root/"raw").glob("*.stat.json"))
    paths+=list((root/"adaptery").glob("*/*/adapters.safetensors"))+list((root/"adaptery").glob("*/*/adapter_config.json"))
    assert len(paths)==41 and len(set(paths))==len(paths)
    with tarfile.open(target,"w",format=tarfile.GNU_FORMAT) as tar:
        for f in sorted(paths):
            assert f.resolve().is_relative_to(root.resolve()) and not f.is_symlink()
            tar.add(f,arcname=f.relative_to(root).as_posix(),recursive=False)
    print(file_digest(target)," "+target.name,flush=True)


if __name__=="__main__":
    line=int(sys.argv[1])
    assert 11<=line<=20
    if sys.argv[2]=="fit":fit(line)
    elif sys.argv[2]=="exam":exam(line)
    elif sys.argv[2]=="backup":backup(line)
    else:raise ValueError("phase")

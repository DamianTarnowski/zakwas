"""RP10. Shared RP03 loop, equal token budgets on paired full-example schedules."""
import argparse
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import time

import numpy as np
from tokenizers import Tokenizer
import torch

import budget
import train
import generate
import audit
from protocol import STUDENTS,ROUNDS,tag,file_digest

PAIR=("U0","U1")
BATCH=8


def reader(arm,line):
    folder=Path(f"rp10/L{line}/input")
    names=["questions","first"]+(["second"] if arm!="G1" else [])
    for name in names:
        subprocess.run(["sha256sum","--quiet","-c",str(folder/(name+".sha256"))],check=True)
    tests=set((folder/"blocked.txt").read_text(encoding="utf-8").splitlines())
    hold=set((folder/"reserved.txt").read_text(encoding="utf-8").splitlines())
    assert len(tests) in (540,720) and len(hold)==9
    path=folder/f"{arm}.train.jsonl"
    rows=[json.loads(line) for line in path.read_bytes().splitlines()]
    assert len(rows)==len({r["id"] for r in rows})
    assert len(rows)>=(16 if line==0 else 90)
    allowed={}
    for part in (["A"] if arm=="G1" else ["A","B"] if arm=="D" else ["B"]):
        for raw in (folder/f"{part}.jsonl").read_bytes().splitlines():
            item=json.loads(raw)
            assert item["id"] not in allowed
            allowed[item["id"]]=(item["skrot"],item["szablon"])
    tok=Tokenizer.from_file("hf/1.5B/tokenizer.json")
    eos=tok.encode(json.loads(Path("hf/1.5B/tokenizer_config.json").read_bytes())["eos_token"],add_special_tokens=False).ids
    assert eos==[151645]
    data=[]
    seen=set()
    for r in rows:
        digest=hashlib.sha256((r["sygnatura"]+"\n"+r["opis"]).encode()).hexdigest()
        assert (digest,r["szablon"])==allowed[r["id"]] and digest not in seen and digest not in tests
        assert r["szablon"] not in hold
        seen.add(digest)
        p=tok.encode(generate.prompt(r["sygnatura"],r["opis"],False),add_special_tokens=False).ids
        a=tok.encode(r["odpowiedz"],add_special_tokens=False).ids+eos
        assert p[0]==151644 and p.count(151645)==2 and len(a)>1 and a.count(151645)==1
        assert len(p)+len(a)<=1024
        data.append((p+a,len(p)))
    assert arm!="W" or len(rows)==len(allowed)
    return data,np.array([(1,n,len(ids)-n) for ids,n in data],dtype=np.int64).T


def allocate(arm,size,seed,samples,target):
    if target is None:
        return budget.allocation(arm,size,seed,None,samples=samples)
    for extra in (1,2,4):
        try:
            item=budget.allocation(arm,size,seed,target,samples=samples,extra=extra)
            item["bound_extra"]=extra
            return item
        except budget.AllocationUnavailable as ex:
            print("retry allocation",arm,seed,extra,str(ex)[:100],flush=True)
    if arm!="D":raise RuntimeError("no exact paired token budget")
    item=budget.allocation(arm,size,seed,None,samples=samples)
    item["fallback"]=True
    return item


def schedule(line,rep,arms,root):
    label="W" if arms==["W"] else str(rep)
    file=root/"evidence"/f"schedule-{label}.json"
    if file.exists():
        p=json.loads(file.read_bytes())
        assert p["z"]==line and p["rep"]==rep and set(p["groups"])==set(arms)
        return file
    seed=line if rep==0 else line*100+rep
    size={a:reader(a,line)[1] for a in arms}
    steps={a:16 if not line else 240 if a=="D" else 120 for a in arms}
    paired=None
    if rep:
        paired=np.array([round(sum(Fraction(int(size[a][j].sum())*960,2*size[a].shape[1]) for a in PAIR))
                         for j in range(3)],dtype=np.int64)
    group={}
    for a in arms:
        target=paired if a in PAIR else 2*paired if a=="D" else None
        plan=allocate(a,size[a],seed,steps[a]*BATCH,target)
        if target is not None:plan["target"]=target.tolist()
        order=np.random.default_rng(seed+1000).permutation(steps[a])
        plan["batches"]=[plan["batches"][j] for j in order]
        group[a]=plan
    for a in arms:
        linked=PAIR if a in PAIR else [a]
        group[a]["pad"]=[math.ceil(max(int((size[v][1]+size[v][2])[group[v]["batches"][j]].max())
                                     for v in linked)/16)*16 for j in range(steps[a])]
        assert group[a]["actual"][0]==BATCH*steps[a]
    if rep:
        assert group["U0"]["actual"]==group["U1"]["actual"]==paired.tolist()
        assert group["U0"]["pad"]==group["U1"]["pad"]
    generate.atomic(file,dict(z=line,rep=rep,steps=steps,groups=group,seed=seed))
    return file


def fit(line,phase):
    assert line==0 or line in range(11,21)
    assert line or phase=="first"
    torch.set_num_threads(1)
    assert torch.cuda.device_count()==1 and "5090" in torch.cuda.get_device_name(0) and torch.cuda.is_bf16_supported()
    root=Path(f"rp10/L{line}")
    out=root/"evidence"
    out.mkdir(exist_ok=True,parents=True)
    train.TOP,train.OUT=root,out
    first=phase=="first"
    roster=[(0,["G1"])] if first else [(0,["W"])]+[(r,list(STUDENTS)) for r in ROUNDS]
    plans=[(rep,groups,schedule(line,rep,groups,root)) for rep,groups in roster]
    model,wrappers=train.load_base()
    for rep,groups,file in plans:
        plan=json.loads(file.read_bytes())
        assert plan["seed"]==(line if not rep else 100*line+rep)
        order=groups if first else list(np.random.default_rng(20261217+plan["seed"]).permutation(groups))
        initial=set()
        if rep:
            p=plan["groups"]
            assert p["U0"]["actual"]==p["U1"]["actual"]==p["U0"]["target"]==p["U1"]["target"]
            assert p["U0"]["pad"]==p["U1"]["pad"]
            assert p["D"]["target"]==[2*v for v in p["U0"]["actual"]]
            assert p["D"].get("fallback") or p["D"]["actual"]==p["D"]["target"]
        for a in map(str,order):
            assert plan["steps"][a]==(16 if not line else 240 if a=="D" else 120)
            _,length=reader(a,line)
            train.validate_batches(plan["groups"][a],length,plan["steps"][a])
            label=tag(a,rep)
            name=f"{label}-z{line}"
            status=out/f"{name}.stat.json"
            if not status.exists():
                train.run(model,wrappers,file,a,label,steps=plan["steps"][a],reader=reader,comparisons=PAIR)
            report=json.loads(status.read_bytes())
            assert report["arm"]==a and report["seed"]==plan["seed"] and report["z"]==line
            assert report["plan_sha256"]==file_digest(file)
            assert report["steps"]==(16 if not line else 240 if a=="D" else 120)
            assert [report["steps"]*8,report["n_prompts"],report["n_labels"]]==plan["groups"][a]["actual"]
            initial.add(report["initial"])
            raw=root/f"adaptery/data-z{line}/{label}/adapters.safetensors"
            gg=Path(f"weights/{name}.gguf")
            assert file_digest(gg)==report["gguf_sha256"] and file_digest(raw)==report["weights_sha256"]
            audit.check(gg,raw)
        assert len(initial)==1
        print("verified training and export",line,rep,flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("line",type=int)
    ap.add_argument("phase",choices=("first","second"))
    opt=ap.parse_args()
    fit(opt.line,opt.phase)

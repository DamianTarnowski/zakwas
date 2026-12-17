"""RP11 foreground transfer controller. One GPU job and at most one R620 evaluation."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import os
import re
import sys
import tarfile
import gzip

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"RP10-niezalezne-linie"))
from controller import Controller
from protocol import file_digest

ARMS=("N","O","L")


def local_check(c,filename,expected):
    archive=c.home/filename
    assert file_digest(archive)==expected
    line=c.z
    stats,plans,hashes,configs,meta={},{},{},set(),{}
    choices=None
    seen=set()
    with tarfile.open(archive,mode="r|") as tf:
        for record in tf:
            f=record.name
            assert record.isfile() and not record.issparse() and f not in seen
            seen.add(f)
            file=tf.extractfile(record)
            match=re.fullmatch(fr"adaptery/data-z{line}/([NOL]r[123])/(adapters.safetensors|adapter_config.json)",f)
            if match:
                key,name=match.groups()
                if name=="adapter_config.json":
                    assert record.size<512
                    cfg=json.loads(file.read())
                    assert cfg["num_layers"]==28 and cfg["lora_parameters"]==dict(rank=8,scale=20.,dropout=0.)
                    configs.add(key)
                    continue
                assert 36_900_000<record.size<37_100_000
                h=hashlib.sha256()
                prefix=file.read(8)
                n=int.from_bytes(prefix,"little")
                assert 0<n<100_000
                blob=file.read(n)
                items=json.loads(blob)
                assert len(items)==392
                pos=0
                for item in sorted(items.values(),key=lambda x:x["data_offsets"][0]):
                    a,b=item["data_offsets"]
                    rows,cols=item["shape"]
                    assert a==pos and b-a==4*rows*cols and 8 in (rows,cols) and item["dtype"]=="F32"
                    pos=b
                assert pos+n+8==record.size
                h.update(prefix);h.update(blob)
                while part:=file.read(1024**2):h.update(part)
                hashes[key]=h.hexdigest()
                continue
            assert 0<record.size<=4*1024**2
            data=file.read()
            if f=="evidence/choices.jsonl":choices=data
            elif f=="input/choices.sha256":manifest=data.decode()
            elif m:=re.fullmatch(r"evidence/schedule-([123])\.json",f):
                plans[int(m[1])]=(json.loads(data),hashlib.sha256(data).hexdigest())
            elif m:=re.fullmatch(fr"evidence/([NOL]r[123])-z{line}\.stat\.json",f):
                stats[m[1]]=json.loads(data)
            elif m:=re.fullmatch(r"raw/([NOL]r[123])-test\.stat\.json",f):
                meta[m[1]]=json.loads(data)
            else:raise ValueError("unexpected archive item")
    keys={f"{a}r{r}" for a in ARMS for r in (1,2,3)}
    assert len(seen)==41 and set(stats)==set(hashes)==set(meta)==configs==keys
    assert choices and hashlib.sha256(choices).hexdigest()+"  rp11/L"+str(line)+"/evidence/choices.jsonl" in manifest.splitlines()
    with gzip.open(c.home/f"L{line}-picked.json.gz","rt",encoding="utf-8") as inp:
        answer=json.load(inp)
    assert answer["ranking"]==list(map(json.loads,choices.splitlines()))
    assert all(v["n"]==540 and v["slots"]==64 for v in meta.values())
    output={}
    for r in (1,2,3):
        plan,sha=plans[r]
        assert plan["seed"]==100*line+r
        groups=plan["groups"]
        assert len({tuple(g["pad"]) for g in groups.values()})==1
        assert len({tuple(g["actual"]) for g in groups.values()})==1
        assert len({stats[f"{a}r{r}"]["initial"] for a in ARMS})==1
        for arm in ARMS:
            key=f"{arm}r{r}"
            s=stats[key]
            assert s["arm"]==arm and s["z"]==line and s["seed"]==plan["seed"] and s["steps"]==120
            assert s["weights_sha256"]==hashes[key] and s["plan_sha256"]==sha and len(s["loss"])==120
            g=groups[arm]
            assert [960,s["n_prompts"],s["n_labels"]]==g["actual"]
            assert s["data_n"]==len(answer["ranking"]) and s["initial"]!=s["trained"]
            output[key]=s|dict(replaced=g["replaced"],frequencies=g["frequencies"],original=g["raw"])
    target=c.home/f"L{line}-training.json"
    target.write_text(json.dumps(dict(archive=expected,models=output),indent=2)+"\n")
    print("verified",line,len(keys),"adapters with matched budgets",flush=True)


def finish(c):
    name,h=c.fetch("gpu","selected.tar")
    local_check(c,name,h)
    c.wait("judge","rp11grade")
    c.record("line-complete",sha256=h)


def run(lines,root):
    previous=None
    for line in lines:
        c=Controller(line,root,8)
        c.gpu("rp11",f"""sha256sum --quiet -c eleven/manifest.sha256
train-env/bin/python -B eleven/students.py {line} fit
train-env/bin/python -B eleven/students.py {line} exam
train-env/bin/python -B eleven/students.py {line} backup""",background=True)
        if previous is not None:finish(previous)
        c.wait("gpu","rp11")
        file,h=c.fetch("gpu","picked.json.gz")
        with gzip.open(c.home/file,"rb") as stream:raw=stream.read(32_000_001)
        assert len(raw)<=32_000_000
        payload=json.loads(raw)
        assert payload["line"]==line and len(payload["answers"])==4860
        assert all(type(v["tekst"]) is str and len(v["tekst"])<65536 for v in payload["answers"])
        assert len({(v["arm"],v["rep"],v["id"]) for v in payload["answers"]})==4860
        c.transfer("judge",file,True,h)
        c.job("judge","rp11grade",f"sha256sum --quiet -c eleven/manifest.sha256\npython3 -B eleven/verify.py {line} {h}",background=True)
        previous=c
    if previous is not None:finish(previous)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("first",type=int)
    ap.add_argument("last",type=int)
    ap.add_argument("--root",type=Path,default=Path("runs/rp11"))
    opt=ap.parse_args()
    assert 11<=opt.first<=opt.last<=20
    run(list(range(opt.first,opt.last+1)),opt.root)

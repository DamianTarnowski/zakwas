"""RP10. Build on GPU, verify as plain bytes on controller. No model or execution of downloaded code."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import tarfile
import time

from protocol import file_digest,runs,tag


def members(line):
    root=Path(f"rp10/L{line}")
    keep={}
    for arm,_,rep in runs(line,"exam"):
        if arm=="M0":continue
        model=tag(arm,rep)
        key=f"{model}-z{line}"
        keep[root/f"evidence/{key}.stat.json"]=("stat",key)
        for f in ("adapters.safetensors","adapter_config.json"):
            keep[root/f"adaptery/data-z{line}/{model}/{f}"]=("weights" if f.endswith("safetensors") else "config",key)
    for r in ([0,"W",1,2,3] if line else [0]):
        keep[root/f"evidence/schedule-{r}.json"]=("data",str(r))
    for phase in (["base","mentor","exam"] if line else ["base","exam"]):
        for arm,part,rep in runs(line,phase):
            keep[root/f"raw/{tag(arm,rep)}-{part}.stat.json"]=("data",phase)
    for step in (["base","first","mentor","second","exam"] if line else ["base","first","exam"]):
        for suffix in ("code","log"):
            keep[Path(f"line{line}-{step}.{suffix}")]=("log",step)
    return keep


def build(line):
    path=Path(f"rp10/L{line}-adapters.tar")
    keep=members(line)
    tmp=path.with_suffix(".partial")
    with tarfile.open(tmp,"w",format=tarfile.GNU_FORMAT) as tar:
        for p in keep:
            assert p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(Path.cwd())
            if p.suffix==".code":assert p.read_text().strip()=="0"
            tar.add(p,arcname=p.as_posix(),recursive=False)
    tmp.replace(path)
    print(file_digest(path)," "+path.name,flush=True)


def check(line,path,expected,dest):
    assert re.fullmatch(r"[a-f0-9]{64}",expected) and file_digest(path)==expected
    keep={p.as_posix():v for p,v in members(line).items()}
    hashed={}
    info={}
    plans={}
    stats={}
    with tarfile.open(path,mode="r|") as tf:
        for f in tf:
            assert f.name in keep and f.isfile() and not f.issparse()
            kind,key=keep.pop(f.name)
            reader=tf.extractfile(f)
            if kind=="weights":
                assert 36_900_000<f.size<37_100_000
                h=hashlib.sha256()
                header=reader.read(8)
                nb=int.from_bytes(header,"little")
                assert 0<nb<100000
                raw=reader.read(nb)
                tensors=json.loads(raw)
                assert len(tensors)==392
                offset=0
                for item in sorted(tensors.values(),key=lambda d:d["data_offsets"][0]):
                    a,b=item["data_offsets"]
                    height,width=item["shape"]
                    assert a==offset and b-a==4*height*width and 8 in (height,width) and item["dtype"]=="F32"
                    offset=b
                assert offset+nb+8==f.size
                h.update(header)
                h.update(raw)
                while part:=reader.read(1024**2):h.update(part)
                hashed[key]=h.hexdigest()
                continue
            assert f.size<2000000
            raw=reader.read()
            if kind=="config":
                assert json.loads(raw)==dict(fine_tune_type="lora",num_layers=28,lora_parameters=dict(rank=8,scale=20.,dropout=0.))
            elif kind=="stat":stats[key]=json.loads(raw)
            elif "schedule-" in f.name:plans[key]=(hashlib.sha256(raw).hexdigest(),json.loads(raw))
            elif f.name.endswith(".code"):assert raw.strip()==b"0"
            else:info[f.name]=hashlib.sha256(raw).hexdigest()
    assert not keep and set(hashed)==set(stats) and len(stats)==(11 if line else 1)
    summary={}
    for arm,_,r in runs(line,"exam"):
        if arm=="M0":continue
        key=f"{tag(arm,r)}-z{line}"
        v=stats[key]
        h,plan=plans["W" if arm=="W" else str(r)]
        sched=plan["groups"][arm]
        assert v["weights_sha256"]==hashed[key] and v["plan_sha256"]==h
        assert v["seed"]==plan["seed"]==(line if r==0 else line*100+r)
        assert v["arm"]==arm and v["steps"]==(16 if not line else 240 if arm=="D" else 120)
        assert [v["steps"]*8,v["n_prompts"],v["n_labels"]]==sched["actual"]
        assert v["trainable"]==9232384 and v["initial"]!=v["trained"]
        summary[key]={k:v[k] for k in ("seed","steps","wall_training","preparation","export","data_n",
                      "n_prompts","n_labels","padded","peak_bytes","weights_sha256","gguf_sha256")}
        summary[key].update(raw=sched["raw"],replaced=sched["replaced"],frequencies=sched["frequencies"],
                            target=sched.get("target"),fallback=sched.get("fallback",False))
    if line:
        for r in (1,2,3):
            g=plans[str(r)][1]["groups"]
            assert g["U0"]["actual"]==g["U1"]["actual"]==g["U0"]["target"]==g["U1"]["target"]
            assert g["U0"]["pad"]==g["U1"]["pad"]
            assert g["D"]["target"]==[2*v for v in g["U0"]["actual"]]
            assert g["D"].get("fallback") or g["D"]["actual"]==g["D"]["target"]
            assert len({stats[f"{a}r{r}-z{line}"]["initial"] for a in ("D","U0","U1")})==1
    dest.mkdir(exist_ok=True,parents=True)
    (dest/f"L{line}-training.json").write_text(json.dumps(dict(line=line,archive=expected,models=summary,logs=info),indent=2)+"\n")
    print("verified",line,len(summary),"adapters, training/token budgets; D approximations",
          sum(v["fallback"] for v in summary.values()))


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("line",type=int)
    ap.add_argument("--verify",type=Path)
    ap.add_argument("--expected")
    ap.add_argument("--dest",type=Path)
    opt=ap.parse_args()
    if opt.verify:check(opt.line,opt.verify,opt.expected,opt.dest)
    else:build(opt.line)

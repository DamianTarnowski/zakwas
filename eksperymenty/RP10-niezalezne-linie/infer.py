"""RP10 generation on a single GPU. No tests, scoring or code execution."""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import gzip
import json
import hashlib
import os
import subprocess
import time

import generate
from protocol import runs,seed,tag,file_digest,SLOTS,read_batch


def answer(line,arm,part,rep,key,j,ids):
    exam=part=="test"
    k=0 if exam else seed(line,part,key,j)
    assert ids[0]==151644 and ids.count(151645)==2 and len(ids)+320<2048
    request=dict(prompt=ids,n_predict=320,temperature=0.0 if exam else 0.8,seed=k,cache_prompt=False,
                 stream=False,samplers=["temperature"],top_p=1.0,top_k=0,min_p=0.0,
                 repeat_penalty=1.0,stop=["<|endoftext|>"])
    r=generate.api("completion",request,timeout=600)
    assert not r["truncated"] and r["stop_type"] in {"limit","eos","word"}
    assert r["tokens_evaluated"]==len(ids) and 0<r["tokens_predicted"]<=320
    return dict(arm=arm,part=part,rep=rep,id=key,proba=j,seed=k,tekst=r["content"],
                tokeny=r["tokens_predicted"],uciete=r["stop_type"]=="limit",input=len(ids),
                prompt_hash=hashlib.sha256(json.dumps(ids).encode()).hexdigest())


def batch(root,line,arm,part,rep):
    label=tag(arm,rep)
    name="M0" if arm=="M0" else f"{label}-z{line}"
    path=root/"raw"/f"{label}-{part}.jsonl"
    meta=path.with_suffix(".stat.json")
    prompts=[json.loads(line) for line in (root/"input"/f"{part}.jsonl").read_bytes().splitlines()]
    assert len(prompts)==len({v["id"] for v in prompts})
    if line:
        assert len(prompts) in ((540,720) if part=="test" else (450,))
    jobs=[(v["id"],j) for j in range(1 if part=="test" else 4) for v in prompts]
    prev={}
    if path.exists():
        for v in map(json.loads,path.read_bytes().splitlines()):
            assert (v["id"],v["proba"]) not in prev
            prev[v["id"],v["proba"]]=v
        assert set(prev)<=set(jobs)
    if meta.exists():
        assert set(prev)==set(jobs)
        saved=json.loads(meta.read_bytes())
        assert saved["answers_sha256"]==file_digest(path)
        assert saved["arm"]==arm and saved["rep"]==rep and saved["part"]==part
        return saved,[prev[key] for key in jobs]
    if arm!="M0":
        stat=json.loads((root/"evidence"/f"{name}.stat.json").read_bytes())
        assert stat["gguf_sha256"]==file_digest(f"weights/{name}.gguf")
        assert stat["seed"]==(line if not rep else 100*line+rep)
    else:
        assert file_digest("weights/1.5B.gguf")=="17b2978e53a9f11abe3a53d3a30fc9ff56cfb8e8cb2f37589c0afaf352cc6c7c"
    print("START",line,name,part,len(jobs),"previous",len(prev),time.strftime("%FT%TZ",time.gmtime()),flush=True)
    t0=time.monotonic()
    with generate.engine(name,SLOTS,4) as (tok,lora):
        assert bool(lora)==(arm!="M0")
        if lora:assert Path(lora[0]["path"]).name==name+".gguf" and lora[0]["scale"]==1.0
        smi=subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.used","--format=csv,noheader,nounits"],text=True)
        assert "RTX 5090" in smi and int(smi.strip().split(",")[-1])>=800
        log=Path(f"evidence/{name}.server.log").read_text(errors="replace")
        assert "offloaded 29/29 layers to GPU" in log
        start=time.monotonic()
        by_key={v["id"]:tok.encode(generate.prompt(v["sygnatura"],v["opis"],False),
                add_special_tokens=False).ids for v in prompts}
        assert all(r["prompt_hash"]==hashlib.sha256(json.dumps(by_key[k]).encode()).hexdigest()
                   for (k,_),r in prev.items())
        current=dict(prev)
        with path.open("a",encoding="utf-8") as dest,ThreadPoolExecutor(SLOTS) as pool:
            submitted=[pool.submit(answer,line,arm,part,rep,k,j,by_key[k]) for k,j in jobs if (k,j) not in prev]
            for f in as_completed(submitted):
                v=f.result()
                pair=v["id"],v["proba"]
                assert pair not in current
                current[pair]=v
                dest.write(json.dumps(v,ensure_ascii=False)+"\n")
                dest.flush()
                if len(current)%256==0:
                    print(name,part,len(current),"/",len(jobs),round(time.monotonic()-start,2),flush=True)
        elapsed=time.monotonic()-start
        assert set(current)==set(jobs)
        values=[current[key] for key in jobs]
        summary=dict(arm=arm,part=part,rep=rep,n=len(values),elapsed=elapsed,load=start-t0,slots=SLOTS,
            resumed=len(prev),tokens=sum(v["tokeny"] for v in values),capped=sum(v["uciete"] for v in values),
            prompt_tokens=sum(v["input"] for v in values),answers_sha256=file_digest(path))
        if part!="test":
            summary["distinct"]=sum(len({current[k,j]["tekst"] for j in range(4)}) for k in by_key)
            assert summary["distinct"]>len(by_key)
        generate.atomic(meta,summary)
    print("DONE",line,name,part,len(values),round(elapsed,3),"s",summary["tokens"],"tokens",flush=True)
    return summary,values


def main(line,phase):
    os.environ["LLAMA_ARG_N_GPU_LAYERS"]="all"
    root=Path(f"rp10/L{line}")
    (root/"raw").mkdir(exist_ok=True,parents=True)
    (root/"evidence").mkdir(exist_ok=True)
    subprocess.run(["sha256sum","--quiet","-c",str(root/"input/questions.sha256")],check=True)
    if line and phase=="exam":
        subprocess.run(["sha256sum","--quiet","-c",str(root/"input/examquestions.sha256")],check=True)
    stats=[]
    data=[]
    for arm,part,rep in runs(line,phase):
        info,values=batch(root,line,arm,part,rep)
        stats.append(info)
        data.extend(values)
    target=Path(f"rp10/L{line}-{phase}.json.gz")
    tmp=target.with_suffix(".creating")
    with tmp.open("wb") as file,gzip.GzipFile(filename="",mode="wb",fileobj=file,mtime=0) as archive:
        archive.write(json.dumps(dict(line=line,phase=phase,stats=stats,answers=data),ensure_ascii=False).encode())
    read_batch(tmp,line,phase)
    tmp.replace(target)
    print(file_digest(target)," "+target.name,flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("line",type=int)
    ap.add_argument("phase",choices=("base","mentor","exam"))
    args=ap.parse_args()
    main(args.line,args.phase)

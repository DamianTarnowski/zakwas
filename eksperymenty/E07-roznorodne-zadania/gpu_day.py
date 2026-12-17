"""Generation for the temporary GPU. Non-executable text out. No judge or test cases here."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import json
import os
import subprocess
import tarfile
import time
from contextlib import contextmanager

from schema_day import (OWNER, IN, OUT, BASE_SHA, GATE_SHA, SLOTS, split, roster, tasks,
                        verify_input, verify_answers, attempts, seed, name, tag, digest, sha, load,
                        rows, dump, store)


def received(filename):
    path = IN/filename
    assert path.is_file() and not path.is_symlink()
    assert sha(path) == Path(str(path)+".sha").read_text().strip()
    return path


def inputs(key):
    return verify_input(key,load(received(key+".json.gz")))


def prior(z):
    import convert
    import audit
    assert 11<=z<=20
    folder = Path("prior")/f"data-z{z}"
    tags = {tag(a,r) for a,r,_ in roster("old"+str(z))}
    assert len(tags)==9
    path = received(f"prior{z}.tar")
    with tarfile.open(path,"r:") as tf:
        allowed = {t+"/"+f for t in tags for f in ("adapters.safetensors","adapter_config.json")}
        assert set(tf.getnames()) == allowed | {"hashes.json"} and len(tf.getnames())==19
        hashes = json.loads(tf.extractfile("hashes.json").read())
        for item in sorted(allowed):
            header = tf.getmember(item)
            assert header.isfile() and header.size<37_100_000
            store(folder/item,tf.extractfile(header).read())
    for t in sorted(tags):
        label = f"{t}-z{z}"
        info = hashes[label]
        f = folder/t
        source = f/"adapters.safetensors"
        assert sha(source) == info["weights_sha256"]
        destination = Path("weights")/(label+".gguf")
        if not destination.exists():
            convert.adapter(f)
        assert sha(destination)==info["gguf_sha256"]
        audit.check(destination,source)
        store(Path("evidence")/(label+".prior.json"),info)
        print("verified RP10 weights",label,flush=True)


def check_model(job,arm,r):
    kind,z = split(job)
    label = name(arm,r,z)
    if arm == "Q14":
        assert (Path("evidence")/"gate-check.txt").read_text().strip()=="weights/14B.gguf: OK"
        assert Path("weights/14B.gguf").stat().st_size==8_988_110_272
        return GATE_SHA
    if arm == "M0":
        return BASE_SHA
    path = Path("evidence")/(label+".prior.json") if kind in ("wide","old") else Path("work")/job/"evidence"/(label+".stat.json")
    if kind == "mentor":
        path = Path("work")/f"test{z}"/"evidence"/(label+".stat.json")
    meta = load(path)
    assert sha(Path("weights")/(label+".gguf")) == meta["gguf_sha256"]
    return meta["gguf_sha256"]


@contextmanager
def engine(label):
    import generate
    with generate.engine(label,SLOTS,4) as (tok,lora):
        assert bool(lora)==(label not in ("M0","Q14"))
        if lora:
            assert len(lora)==1 and Path(lora[0]["path"]).name == label+".gguf" and lora[0]["scale"]==1
        log = Path("evidence",label+".server.log").read_text(errors="replace")
        count = 49 if label=="Q14" else 29
        assert f"offloaded {count}/{count} layers to GPU" in log
        smi = subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.used","--format=csv,noheader,nounits"],text=True)
        assert "RTX 5090" in smi and int(smi.strip().split(",")[-1]) >= (8000 if label=="Q14" else 800)
        print("engine",label,smi.strip(),flush=True)
        yield tok


def encode(tok,part,q,large):
    import generate
    prompt = generate.prompt(q["sygnatura"],q["opis"],part in ("HE","MBPP"))
    ids = tok.encode(prompt,add_special_tokens=False).ids
    if large:
        # The big model's GGUF is authoritative for its own vocabulary.
        native = generate.api("tokenize",dict(content=prompt,add_special=False,parse_special=True))["tokens"]
        assert native[0]==151644 and native.count(151645)==2
        ids = native
    assert ids[0]==151644 and ids.count(151645)==2 and len(ids)+320 < (1280 if large else 2048)
    return ids


def answer(job,a,r,p,k,j,ids):
    import generate
    kind = split(job)[0]
    value = seed(job,p,k,j)
    temp = 0.8 if kind in ("base","mentor","redo") else 0.0
    request = dict(prompt=ids,n_predict=320,temperature=temp,seed=value,cache_prompt=False,
                   stream=False,samplers=["temperature"],top_p=1.0,top_k=0,min_p=0.0,
                   repeat_penalty=1.0,stop=["<|endoftext|>"])
    result = generate.api("completion",request,timeout=600)
    assert not result["truncated"] and result["stop_type"] in ("word","eos","limit")
    assert result["tokens_evaluated"]==len(ids) and 0<result["tokens_predicted"]<=320
    return dict(arm=a,rep=r,part=p,id=k,proba=j,seed=value,tekst=result["content"],
                tokeny=result["tokens_predicted"],input=len(ids),prompt_hash=digest(json.dumps(ids)),
                uciete=result["stop_type"]=="limit")


def batch(job,a,r,parts,groups,tok,load_s,model_hash):
    folder = Path("raw")/job
    folder.mkdir(parents=True,exist_ok=True)
    file = folder/(tag(a,r)+".jsonl")
    info = file.with_suffix(".stat.json")
    start = time.monotonic()
    keys = [(p,q["id"],j) for p in parts for j in attempts(job) for q in groups[p]]
    assert len(keys)==len(set(keys))
    raw = rows(file) if file.exists() else []
    ready = {(v["part"],v["id"],v["proba"]):v for v in raw}
    assert len(ready)==len(raw) and set(ready)<=set(keys)
    if info.exists():
        saved = load(info)
        assert sha(file) == saved["sha256"] and saved["model"]==model_hash and len(ready)==len(keys)
        return saved,[ready[key] for key in keys]
    print("start",job,a,r,len(keys),"previous",len(raw),flush=True)
    byid = {q["id"]:encode(tok,p,q,a=="Q14") for p in parts for q in groups[p]}
    for (_,k,_),row in ready.items():
        assert row["prompt_hash"]==digest(json.dumps(byid[k]))
    with file.open("a",encoding="utf-8") as dest,ThreadPoolExecutor(SLOTS) as pool:
        sent = [pool.submit(answer,job,a,r,p,k,j,byid[k]) for p,k,j in keys if (p,k,j) not in ready]
        for f in as_completed(sent):
            row = f.result()
            key = row["part"],row["id"],row["proba"]
            assert key not in ready
            ready[key] = row
            dest.write(dump(row)+"\n")
            dest.flush()
            if len(ready)%256==0:
                print(job,a,r,len(ready),"/",len(keys),round(time.monotonic()-start,1),flush=True)
    elapsed = time.monotonic()-start
    assert len(ready)==len(keys)
    ordered = [ready[key] for key in keys]
    if split(job)[0] in ("base","mentor"):
        assert len({(v["id"],v["tekst"]) for v in ordered}) > len(ordered)//4
    stats = dict(arm=a,rep=r,n=len(ordered),load_s=load_s,seconds=elapsed,slots=SLOTS,resumed=len(raw),
                 tokens=sum(v["tokeny"] for v in ordered),prompt_tokens=sum(v["input"] for v in ordered),
                 capped=sum(v["uciete"] for v in ordered),sha256=sha(file),model=model_hash)
    store(info,stats)
    print("end",job,a,r,len(ordered),round(elapsed,2),stats["tokens"],flush=True)
    return stats,ordered


def run(job,public,frozen):
    kind,z = split(job)
    selected = inputs(job) if kind in ("redo","level") else None
    groups = tasks(job,public,frozen,selected)
    target = OUT / (job+".json.gz")
    if target.exists():
        verify_answers(job,load(target),groups)
        print("reusing",job,sha(target),flush=True)
        return
    dst = dict(job=job,stats=[],answers=[])
    for a,r,parts in roster(job):
        start = time.monotonic()
        model_hash = check_model(job,a,r)
        label = name(a,r,z)
        if not any(groups[p] for p in parts):
            assert kind=="redo"
            stats = dict(arm=a,rep=r,n=0,load_s=0,seconds=0,slots=SLOTS,resumed=0,
                         tokens=0,prompt_tokens=0,capped=0,sha256=digest(""),model=model_hash)
            output = []
        else:
            with engine(label) as tok:
                stats,output = batch(job,a,r,parts,groups,tok,time.monotonic()-start,model_hash)
        dst["stats"].append(stats)
        dst["answers"].extend(output)
    verify_answers(job,dst,groups)
    store(target,dst)
    print("complete",job,sha(target),len(dst["answers"]),flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("jobs",nargs="+")
    opt = parser.parse_args()
    assert Path(".rp-owner").read_text().strip()==OWNER
    if all(job.startswith("prior") for job in opt.jobs):
        for job in opt.jobs:
            prior(int(job[5:]))
        return
    assert sha("weights/1.5B.gguf")==BASE_SHA
    if any(split(job)[0] in ("gate","redo") for job in opt.jobs):
        assert sha("weights/14B.gguf")==GATE_SHA
    os.environ["LLAMA_ARG_N_GPU_LAYERS"]="all"
    public = inputs("public")
    for job in opt.jobs:
        kind,z = split(job)
        frozen = inputs("frozen") if kind not in ("gate","redo","level","old","mix") else None
        run(job,public,frozen)


if __name__=="__main__":
    main()

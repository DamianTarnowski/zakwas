"""RP06. Same isolated compilation and same verdict rule as RP01. Only run on R620."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor,as_completed
import gzip
import hashlib
import json
from pathlib import Path
import time
from exam_data import ALL
import local_judge
import score


def main(mode,workers):
    assert 1<=workers<=6 and Path(".rp-owner").is_file()
    root=Path("rp06")
    qs=root/"mbpp-questions.json"
    ck=root/"mbpp-checks.json"
    assert hashlib.sha256(qs.read_bytes()).hexdigest()=="f09e36ff396a45751bca135c49e92b96c7781b2332538e465c29f4c4fb575005"
    assert hashlib.sha256(ck.read_bytes()).hexdigest()=="d98102f1c761f0cfe7a53077711dde2500e7de078cddd4f957c9312dc797a7aa"
    samples=json.loads(qs.read_bytes())
    checks={v["id"]:v for v in json.loads(ck.read_bytes())}
    questions={q["id"]:q for q in samples}
    assert len(questions)==len(checks)==len(samples)==386 and set(questions)==set(checks)
    if mode=="preflight":
        local_judge.validate(samples,checks,workers)
        return
    assert Path("mpre.code").read_text().strip()=="0"
    with gzip.open("mbpp.jsonl.gz","rt",encoding="utf-8") as file:
        data=[json.loads(line) for line in file]
    assert len(data)==7720 and set((v["id"],v["arm"]) for v in data)=={(k,arm) for k in questions for arm in ALL}
    keymap={}
    needed={}
    cache=root/"checked.jsonl"
    prev={}
    if cache.exists():
        for line in cache.read_bytes().splitlines():
            item=json.loads(line)
            assert item["key"] not in prev
            prev[item["key"]]=item["outcome"]
    for row in data:
        k=row["id"]
        key=score.key("mbpp",k,row["text"])
        keymap[row["arm"],k]=key
        if key not in prev:needed.setdefault(key,(questions[k],checks[k],row["text"]))
    start=time.monotonic()
    print(len(data),"replies",len(needed),"unique remaining",flush=True)
    with cache.open("a") as out,ThreadPoolExecutor(max_workers=workers) as pool:
        future={pool.submit(score.one,*values):key for key,values in needed.items()}
        for count,f in enumerate(as_completed(future),1):
            key=future[f]
            result=f.result()
            assert result["id"]==needed[key][0]["id"]
            prev[key]=result
            out.write(json.dumps(dict(key=key,outcome=result))+"\n")
            out.flush()
            if count%100==0:print(count,"/",len(needed),round(time.monotonic()-start,1),"sec",flush=True)
    final=[prev[key]|dict(arm=arm) for (arm,k),key in keymap.items()]
    counts=Counter(r["verdict"] for r in final)
    assert len(final)==len(data)
    target=Path("evidence/mbpp-scores.jsonl")
    target.write_text("".join(json.dumps(r)+"\n" for r in final))
    print("completed",len(final),"runtime errors",counts["runtime"],"timeouts",counts["timeout"],flush=True)
    print(hashlib.sha256(target.read_bytes()).hexdigest()+"  "+str(target),flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("mode",choices=("preflight","run"))
    ap.add_argument("workers",type=int)
    args=ap.parse_args()
    main(args.mode,args.workers)

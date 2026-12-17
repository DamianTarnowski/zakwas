"""Replay RP08 on the same captured replies. Separate results and cache, no edits to historical scores."""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import time

import local_judge
import score
import structural
from exam_data import ALL,CORE,lines
from extra_data import arms


def preflight(mode,workers):
    structural.activate()
    q,check=structural.files(mode)
    invalid=set(json.loads(Path("rp06/invalid.json").read_text())) if mode=="mbpp" else set()
    def signature(k):
        return local_judge.evaluate(check[k],q[k]["signature"]+" { throw new System.NotSupportedException(); }",dry=True)
    keys=sorted(set(check)-invalid)
    with ThreadPoolExecutor(workers) as pool:
        outcomes=list(pool.map(signature,keys))
    failed={k:v for k,v in zip(keys,outcomes) if v[0]!="compiled"}
    assert not failed,failed
    print("RP08",mode,len(keys),"tasks passed preflight, excluded",sorted(invalid&set(check)),flush=True)


def inputs(series):
    if series=="rp01":
        assert Path("exam2.code").read_text().strip()=="0"
        for mode,folder in [("named","named"),("solve","solve"),("named","detail")]:
            for arm in (CORE if folder=="detail" else ALL):
                root=Path(folder)/"evidence"
                data=lines(root/f"exam.{arm}.jsonl")
                scores=lines(root/f"judge.{arm}.jsonl")
                assert set(scores)==set(data) and len(data)==158
                for k,v in data.items():
                    yield mode,folder,arm,k,v["text"],scores[k]
        return
    if series=="rp06":
        mode="mbpp"
        source=Path("mbpp.jsonl.gz")
        original=Path("evidence/mbpp-scores.jsonl")
        names=ALL
        size=386
    else:
        mode="named"
        source=Path(f"external-{series}.jsonl.gz")
        original=Path(f"evidence/transfer-{series}.jsonl")
        names=arms(series)
        size=158
    scores={(r["arm"],r["id"]):r for r in map(json.loads,original.read_bytes().splitlines())}
    assert len(scores)==size*len(names)
    with gzip.open(source,"rt",encoding="utf-8") as file:
        for record in file:
            item=json.loads(record)
            k,a=item["id"],item["arm"]
            yield mode,mode,a,k,item["text"],scores.pop((a,k))
    assert not scores


def main(series,workers):
    assert Path("sprobe.code").read_text().strip()=="0"
    assert Path("smbpp.code" if series=="rp06" else "scheck.code").read_text().strip()=="0"
    structural.activate()
    modes=["mbpp"] if series=="rp06" else ["named","solve"]
    tasks={m:structural.files(m) for m in modes}
    invalid=set(json.loads(Path("rp06/invalid.json").read_bytes())) if series=="rp06" else set()
    cache=Path("evidence/collections.jsonl")
    prefix=hashlib.sha256(structural.HELPER.encode()).hexdigest()
    prior={}
    if cache.exists():
        for record in cache.read_bytes().splitlines():
            val=json.loads(record)
            assert val["key"] not in prior
            prior[val["key"]]=val["outcome"]
    requested={}
    jobs=[]
    errors=Counter()
    for mode,folder,arm,k,text,original in inputs(series):
        q,checks=tasks[mode]
        assert k==original["id"] and k in q
        if original["verdict"]=="invalid_task":
            assert k in invalid
            continue
        if k not in checks:continue
        fingerprint=hashlib.sha256(json.dumps(checks[k],sort_keys=True).encode()).hexdigest()
        key=score.key("rp08/"+mode+"/"+prefix+"/"+fingerprint,k,text)
        if key not in prior:requested.setdefault(key,(q[k],checks[k],text))
        jobs.append((key,folder,arm,k,original))
    assert len({(f,a,k) for _,f,a,k,_ in jobs})==len(jobs)
    expected={"rp01":45*50,"rp03":45*39,"rp05":45*48,"rp06":(95-len(invalid&set(tasks[modes[0]][1])))*20}
    assert len(jobs)==expected[series],(series,len(jobs),expected)
    print(series,len(jobs),"affected replies,",len(requested),"new unique tests",flush=True)
    start=time.monotonic()
    with cache.open("a") as out,ThreadPoolExecutor(max_workers=workers) as pool:
        future={pool.submit(score.one,*args):k for k,args in requested.items()}
        for count,f in enumerate(as_completed(future),1):
            k=future[f]
            result=f.result()
            assert result["id"]==requested[k][0]["id"]
            prior[k]=result
            out.write(json.dumps(dict(key=k,outcome=result))+"\n")
            out.flush()
            if count%100==0:print(count,"/",len(requested),round(time.monotonic()-start,1),flush=True)
    target=Path(f"evidence/replay-{series}.jsonl")
    with target.open("w") as out:
        for key,folder,arm,k,original in jobs:
            before=original["verdict"]
            after=prior[key]
            assert k==after["id"]
            errors[before,after["verdict"]]+=1
            out.write(json.dumps(after|dict(folder=folder,arm=arm,before=before,before_rename=original.get("rename")))+"\n")
    print("replayed",len(jobs),errors,flush=True)
    print(hashlib.sha256(target.read_bytes()).hexdigest()+"  "+target.name,flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("series",choices=("probes","he","mbcheck","rp01","rp03","rp05","rp06"))
    ap.add_argument("--workers",type=int,default=6)
    opt=ap.parse_args()
    assert 1<=opt.workers<=6
    if opt.series=="probes":
        structural.probes()
    elif opt.series=="he":
        preflight("named",opt.workers)
        preflight("solve",opt.workers)
    elif opt.series=="mbcheck":
        preflight("mbpp",opt.workers)
    else:
        main(opt.series,opt.workers)

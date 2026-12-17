"""RP09. Single removable class only. Never change a method or choose the better outcome."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import time

import local_judge as judge
import structural
from structural_judge import inputs


HEADER=re.compile(r"(?:(?:public|static|internal|sealed|abstract|partial)\s+)*class\s+[A-Za-z_][A-Za-z_0-9]*\s*\{(.*)\}",re.S)
REGULAR=re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'',re.S)


def remove(text):
    using,body=judge.extract(text)
    m=HEADER.fullmatch(body)
    if not m:return None
    inner=m[1]
    if any(v in inner for v in ('@"','"""',r"\u",r"\U")):return None
    residual=REGULAR.sub("",inner)
    if any(s in residual for s in ("/*","*/","'",'"')):return None
    if re.search(r"\b(?:class|struct|interface|enum|record|namespace)\b",residual):return None
    if judge.DENIED.search(judge.COMMENTS.sub("",using+"\n"+body)):return None
    # The outer closing brace cannot be consumed by a trailing // comment.
    if "//" in inner.split("\n")[-1]:return None
    count=0
    for ch in residual:
        if ch=="{":count+=1
        if ch=="}":count-=1
        if count<0:return None
    if count!=0 or not inner.strip():return None
    assert body.endswith("{"+inner+"}")
    return using,inner


def main(series,workers):
    assert Path(".rp-owner").is_file() and 1<=workers<=6
    structural.activate()
    levels=["mbpp"] if series=="rp06" else ["named","solve"]
    checks={}
    for mode in levels:
        src=Path("rp06/mbpp-checks.json") if mode=="mbpp" else Path(mode)/"checks.json"
        original={q["id"]:q for q in json.loads(src.read_bytes())}
        _,revised=structural.files(mode)
        checks[mode]=original|revised
    rows=[json.loads(line) for line in Path(f"evidence/replay-{series}.jsonl").read_bytes().splitlines()]
    revised={(v["folder"],v["arm"],v["id"]):v for v in rows}
    jobs={}
    selected=[]
    for mode,folder,arm,k,text,first in inputs(series):
        old=revised.get((folder,arm,k),first)
        if old["verdict"]=="invalid_task":continue
        parsed=remove(text)
        if parsed is None:continue
        key=(mode,k,text)
        jobs[key]=(checks[mode][k],parsed[1],parsed[0])
        selected.append((folder,arm,k,old["verdict"],key))
    print("RP09",series,"eligible",len(selected),"unique",len(jobs),flush=True)
    start=time.monotonic()
    with ThreadPoolExecutor(workers) as pool:
        results=dict(zip(jobs,pool.map(lambda args:judge.evaluate(*args),jobs.values()),strict=True))
    output=[]
    summary=Counter()
    for folder,arm,k,before,key in selected:
        after,detail=results[key]
        summary[before,after]+=1
        output.append(dict(folder=folder,arm=arm,id=k,before=before,verdict=after,detail=detail))
    dest=Path(f"evidence/wrapper-{series}.jsonl")
    assert not dest.exists()
    dest.write_text("".join(json.dumps(v)+"\n" for v in output))
    print(series,summary,round(time.monotonic()-start,1),flush=True)
    print(hashlib.sha256(dest.read_bytes()).hexdigest()+"  "+dest.name)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("series",choices=("rp01","rp06"))
    ap.add_argument("--workers",type=int,default=6)
    args=ap.parse_args()
    main(args.series,args.workers)

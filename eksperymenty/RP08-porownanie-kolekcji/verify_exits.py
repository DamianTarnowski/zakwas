"""Repeat only abnormal programme terminations with the original standalone compiler."""
from pathlib import Path
import json
import hashlib
from collections import Counter
import time
from concurrent.futures import ThreadPoolExecutor
from structural_judge import inputs
import structural
import score
import sys

def repeat(series):
    assert Path(".rp-owner").is_file()
    structural.activate()
    jobs={}
    linked={}
    for s in series:
        corrected={(r["folder"],r["arm"],r["id"]):r for r in map(json.loads,Path(f"evidence/replay-{s}.jsonl").read_bytes().splitlines())}
        for mode,folder,arm,k,text,original in inputs(s):
            for value,flag in ((original,False),(corrected.get((folder,arm,k)),True)):
                if not value or value["verdict"] not in ("timeout","runtime"):continue
                key=score.key(mode+str(flag),k,text)
                jobs.setdefault(key,(mode,k,text,flag))
                linked.setdefault(key,[]).append((s,folder,arm,k,value["verdict"],value["detail"]))
    packs={}
    for mode in ("mbpp","named","solve"):
        src=Path("rp06/mbpp-checks.json") if mode=="mbpp" else Path(mode)/"checks.json"
        q,changes=structural.files(mode)
        packs[mode]=(q,{x["id"]:x for x in json.loads(src.read_bytes())},changes)
    def one(item):
        key,(mode,k,text,updated)=item
        q,original,corrected=packs[mode]
        status=score.one(q[k],(corrected if updated else original)[k],text)
        return dict(key=key,kind=mode,corrected=updated,old=linked[key],current=status)
    print("repeat",len(jobs),"unique items and",sum(map(len,linked.values())),"verdict references",flush=True)
    file=Path("evidence/exit-checks.jsonl")
    start=time.monotonic()
    with file.open("w") as out,ThreadPoolExecutor(6) as pool:
        for i,row in enumerate(pool.map(one,jobs.items()),1):
            out.write(json.dumps(row)+"\n")
            out.flush()
            if i%20==0:print("done",i,round(time.monotonic()-start,1),flush=True)
    rows=[json.loads(line) for line in file.read_bytes().splitlines()]
    stats=Counter((k[-2],row["current"]["verdict"]) for row in rows for k in row["old"])
    print("checked",len(rows),stats,flush=True)
    assert all(r["current"]["verdict"]!="pass" for r in rows),"check unstable grade"


if __name__=="__main__":
    repeat(sys.argv[1:])

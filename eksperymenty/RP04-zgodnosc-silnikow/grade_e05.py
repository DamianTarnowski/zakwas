"""Run only on the R620. Reuse E05 code and its unprivileged bubblewrap workers."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time

from internal import OLD,TYPES,new

BASE=Path("/mnt/ssd/zakwas")
sys.path.insert(0,str(BASE/"kod"))
assert hashlib.sha256((BASE/"kod/sprawdz.py").read_bytes()).hexdigest()=="1cf79b60907718fafad7bb2eef1b4092510d19b86094660e08e7964e23f1d392"
import sprawdz

SUMS={s[66:]:s[:64] for s in Path("sumy.txt").read_text().splitlines() if s[64:66]=="  "}


def read(rel):
    data=(BASE/rel).read_bytes()
    assert hashlib.sha256(data).hexdigest()==SUMS[rel],rel
    seq=[json.loads(line) for line in data.splitlines()]
    result={r["id"]:r for r in seq}
    assert len(result)==len(seq)
    return result


def historical(part):
    records=[]
    for arm in OLD:
        if arm=="M0":name="m0"
        elif arm.startswith("UG-"):name="ug"+arm[-1]
        else:
            branch,z=arm.split("-")
            name=f"{z}/{branch}"
        prefix=f"wyniki/E05/{name}/test-{part}"
        past=read(prefix+".oceny.jsonl")
        replies=read(prefix+".jsonl")
        assert set(past)==set(replies) and len(past)==TYPES[part]
        for k,r in replies.items():
            records.append(dict(arm=arm,id=k,part=part,tekst=r["tekst"],tokeny=r["tokeny"],
                historical=past[k]["dobrze"],old_category=past[k]["kategoria"]))
    return records


def process(mode,workers):
    assert Path(".rp-owner").is_file() and 1<=workers<=6
    assert "--unshare-all" in sprawdz.BWRAP and "--clearenv" in sprawdz.BWRAP
    call=sprawdz.uruchom
    def bounded(jobs,**kwargs):
        print(len(jobs),"unique codes for same task",flush=True)
        return call(jobs,robotnikow=workers,**kwargs)
    sprawdz.uruchom=bounded
    dest=Path("evidence")/f"internal-{mode}.jsonl"
    assert not dest.exists()
    rows=[]
    if mode!="mac":
        with gzip.open(f"answers-{mode}.jsonl.gz","rt",encoding="utf-8") as file:
            rows=[json.loads(line) for line in file]
    start=time.monotonic()
    with dest.with_suffix(".partial").open("w") as out:
        for part,n in TYPES.items():
            tasks=read(f"dane/e05/test-{part}.wzorce.jsonl")
            assert len(tasks)==n
            data=historical(part) if mode=="mac" else [row for row in rows if row["part"]==part]
            expected=list(OLD) if mode in ("mac","0") else new(int(mode[-1]),mode.startswith("c"))
            if mode=="0":expected+=["again-M0"]+(["again-U1-z4"] if part=="nowe" else [])
            assert {(v["id"],v["arm"]) for v in data}=={(k,a) for k in tasks for a in expected}
            assert len(data)==len(tasks)*len(expected)
            verdicts=sprawdz.ocen_odpowiedzi(tasks,data)
            if mode=="mac":
                assert all(x["dobrze"]==x["historical"] for x in verdicts),"different historical decision"
            categories=Counter(v["kategoria"] for v in verdicts)
            if categories["awaria"]:
                import confirm
                confirm.check(sprawdz,tasks,verdicts,Path(f"evidence/internal-{mode}-worker-review.jsonl"))
            for v in verdicts:
                q=tasks[v["id"]]
                row=dict(id=v["id"],arm=v["arm"],part=part,template=q["szablon"],
                         ok=v["dobrze"],category=v["kategoria"],n=v["tokeny"],
                         text_sha256=hashlib.sha256(v["tekst"].strip().encode()).hexdigest())
                if v["kategoria"]=="awaria":row["confirmed_exit"]=True
                out.write(json.dumps(row)+"\n")
            out.flush()
            print(mode,part,len(data),"scored. timeouts",categories["czas"],
                  "seconds",round(time.monotonic()-start,1),flush=True)
    dest.with_suffix(".partial").replace(dest)
    print(hashlib.sha256(dest.read_bytes()).hexdigest()+"  "+str(dest),flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("mode",choices=("mac","0","1","2","3","c1","c2","c3"))
    ap.add_argument("--workers",type=int,default=5)
    opt=ap.parse_args()
    process(opt.mode,opt.workers)

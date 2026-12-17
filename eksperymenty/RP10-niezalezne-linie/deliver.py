"""RP10. Export the recorded results once the number of lines has been committed."""
from pathlib import Path
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import time

from corpus import DATA,RESULT,WORK,rows,store,digest,frozen
from protocol import runs


def render(end):
    assert 16<=end<=20
    frozen()
    assert (RESULT/"target.txt").read_text().strip()==str(end)
    samples=[r|dict(part=part) for part in ["znane","nowe"] for r in rows(DATA/f"test-{part}.zadania.jsonl")]
    lookup={r["id"]:r for r in samples}
    assert len(lookup)==len(samples)
    out=io.StringIO()
    table=csv.writer(out,lineterminator="\n")
    table.writerow(["linia","wariant","powtorzenie","czesc","szablon","id","zaliczone"])
    report={}
    total=0
    for line in range(11,end+1):
        home=RESULT/f"L{line}"
        stamps={stage:json.loads((home/f"{stage}.complete.json").read_bytes()) for stage in ("base","mentor","exam")}
        expected={(v,r,k) for v,_,r in runs(line,"exam") for k in lookup}
        scores=rows(home/"exam-scores.jsonl")
        assert len(scores)==len(expected) and {(v["arm"],v["rep"],v["id"]) for v in scores}==expected
        for v in sorted(scores,key=lambda a:(a["arm"],a["rep"],a["id"])):
            assert v["dobrze"]==(v["kategoria"]=="dobrze") and v["kategoria"]!="awaria"
            k=v["id"]
            q=lookup[k]
            table.writerow([0 if v["arm"]=="M0" else line,v["arm"],v["rep"],q["part"],q["szablon"],k,int(v["dobrze"])])
        total+=len(scores)
        meta={}
        for phase in stamps:
            info=json.loads((home/f"{phase}-timing.json").read_bytes())
            assert info["sha256"]==stamps[phase]["artifact"]
            meta[phase]=dict(grading_seconds=stamps[phase]["seconds"],stats=info["stats"])
        for t in ("M0-A","M0-B","G1-B"):
            judged=rows(home/(t+".scores.jsonl"))
            assert len(judged)==1800
            meta[t]=dict(statuses=dict(Counter(v["kategoria"] for v in judged)),
                         total_accepted=sum(v["dobrze"] for v in judged),
                         solved=len({v["id"] for v in judged if v["dobrze"]}))
        meta["exam_categories"]=dict(Counter(v["kategoria"] for v in scores))
        report[line]=meta
    assert total==len(lookup)*(11*(end-10)+1)
    store(RESULT/"werdykty.csv",out.getvalue())
    store(RESULT/"stages.json",report)
    for folder in (DATA,RESULT):
        files=sorted(p for p in folder.rglob("*") if p.is_file() and p!=folder/"sumy.txt" and not p.name.startswith("."))
        assert all(not f.is_symlink() and f.resolve().is_relative_to(folder) for f in files)
        text="".join(f"{digest(p)}  {p.relative_to(folder).as_posix()}\n" for p in files)
        store(folder/"sumy.txt",text)
        print(folder.name,len(files),"files",digest(folder/"sumy.txt"),flush=True)
    print("verified",total,"rows",digest(RESULT/"werdykty.csv"))


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("end",type=int)
    opt=ap.parse_args()
    render(opt.end)

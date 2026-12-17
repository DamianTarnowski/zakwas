"""RP09. Attribute changes to the wrapper alone, starting from the collection-aware grades."""
from collections import Counter
import json
from pathlib import Path
import argparse

def read(path):
    return [json.loads(v) for v in path.read_bytes().splitlines()]


def main(series,path,changes,out):
    inputs=read(changes)
    selected={(r["folder"],r["arm"],r["id"]):r for r in inputs}
    assert len(selected)==len(inputs)
    rows=[]
    if series=="rp01":
        for f in path.glob("*/evidence/judge.*.jsonl"):
            rows.extend(r|dict(arm=f.name.split(".")[1],folder=f.parent.parent.name) for r in read(f))
        assert len(rows)==7900
    else:
        rows=[r|dict(folder="mbpp") for r in read(path)]
        assert len(rows)==7720
    summary={}
    for v in rows:
        a=v["arm"]
        k=(v["folder"],a,v["id"])
        stats=summary.setdefault(f"{k[0]}.{a}",Counter())
        if v["verdict"]=="invalid_task":
            stats["invalid"]+=1
            continue
        stats["n"]+=1
        passed=v["verdict"]=="pass"
        stats["passed_before"]+=passed
        if k not in selected:continue
        row=selected.pop(k)
        assert v["verdict"]==row["before"]
        stats["wrapped"]+=1
        stats["won"]+=not passed and row["verdict"]=="pass"
        stats["lost"]+=passed and row["verdict"]!="pass"
    assert not selected
    for name,r in summary.items():
        r["net"]=r["won"]-r["lost"]
        r["passed_after"]=r["passed_before"]+r["net"]
        r["delta"]=100*r["net"]/r["n"]
        if r["wrapped"] or name.endswith(".3B"):print(name,dict(r))
    if series=="rp01":
        print("at least 16 net 3B gains",summary["named.3B"]["net"]>=16)
    out.write_text(json.dumps(summary,indent=2)+"\n")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("series",choices=("rp01","rp06"))
    for name in ("source","changes","out"):ap.add_argument(name,type=Path)
    opt=ap.parse_args()
    main(opt.series,opt.source,opt.changes,opt.out)

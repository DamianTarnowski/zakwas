"""Overlay only verified replacement rows onto a new copy. Preserve the initial grade and all response bytes."""
from collections import Counter
import json
from pathlib import Path
import argparse


def read(path):
    return [json.loads(v) for v in path.read_bytes().splitlines()]


def originals(series,source):
    if series=="rp01":
        parts=sorted(source.glob("*/evidence/judge.*.jsonl"))
        assert len(parts)==50
        for path in parts:
            folder,arm=path.parent.parent.name,path.name.split(".")[1]
            yield path.relative_to(source),folder,arm,read(path)
    else:
        folder="mbpp" if series=="rp06" else "named"
        yield Path(source.name),folder,None,read(source)


def apply(series,source,replay,dest):
    rows=read(replay)
    updates={(r["folder"],r["arm"],r["id"]):r for r in rows}
    assert len(rows)==len(updates)>0
    assert not dest.exists()
    changes=Counter()
    log=[]
    total=0
    expected={"rp01":7900,"rp06":7720,"rp03":6162,"rp05":7584}
    for path,folder,model,origin in originals(series,source):
        output=[]
        for r in origin:
            arm=model or r["arm"]
            k=(folder,arm,r["id"])
            if k in updates:
                v=updates.pop(k)
                assert v["before"]==r["verdict"] and v["id"]==r["id"]
                assert v["verdict"] in {"pass","compile","wrong","timeout","runtime","exception","excluded","empty"}
                changes[r["verdict"],v["verdict"]]+=1
                if "pass" in (r["verdict"],v["verdict"]) and r["verdict"]!=v["verdict"]:
                    log.append([*k,r["verdict"],v["verdict"]])
                r=r|{f:v[f] for f in ("verdict","detail","rename")}
            output.append(r)
        total+=len(output)
        target=dest/path
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_text("".join(json.dumps(r)+"\n" for r in output))
    assert not updates and total==expected[series]
    report=dict(total=total,adjusted=len(rows),recovered=sum(v[-1]=="pass" for v in log),
        lost=sum(v[-2]=="pass" for v in log),differences=log,
        counts=[[a,b,num] for (a,b),num in changes.items()])
    (dest/"replay-summary.json").write_text(json.dumps(report,indent=2)+"\n")
    print(series,total,"replayed",len(rows),"new passes",report["recovered"],"lost",report["lost"])
    assert report["lost"]==0,"investigate every reversal before interpretation"


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("series",choices=("rp01","rp03","rp05","rp06"))
    for name in ("source","replay","dest"):ap.add_argument(name,type=Path)
    opt=ap.parse_args()
    apply(opt.series,opt.source,opt.replay,opt.dest)

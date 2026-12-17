"""RP10. Timings and token counts only, with no access to student grades."""
from pathlib import Path
import argparse
import datetime as dt
import json
from statistics import median,mean
import gzip

from protocol import file_digest,runs,read_batch,tag


def measure(root,line):
    name=f"L{line}"
    traces=[json.loads(s) for s in (root/f"{name}-timeline.jsonl").read_bytes().splitlines()]
    assert traces[-1]["event"]=="line-complete" and all(row["line"]==line for row in traces)
    start=dt.datetime.fromisoformat(traces[0]["utc"])
    end=dt.datetime.fromisoformat(traces[-1]["utc"])
    seconds=(end-start).total_seconds()
    train=json.loads((root/f"{name}-training.json").read_bytes())
    assert train["archive"]==traces[-1]["sha256"]
    entries=train["models"]
    assert len(entries)==11
    results={"line":line,"started_utc":traces[0]["utc"],"ended_utc":traces[-1]["utc"],
             "wall_seconds":seconds,"starts":sum(v["event"]=="controller-start" for v in traces)}
    for phase in ("base","mentor","exam"):
        path=root/f"{name}-{phase}.json.gz"
        saved=[r for r in traces if r["event"]=="received" and r["file"]==path.name]
        assert saved and file_digest(path)==saved[-1]["sha256"]
        _,meta=read_batch(path,line,phase)
        results[phase]=dict(sec=sum(v["elapsed"] for v in meta),load=sum(v["load"] for v in meta),
            n=sum(v["n"] for v in meta),out=sum(v["tokens"] for v in meta),prompt=sum(v["prompt_tokens"] for v in meta),
            capped=sum(v["capped"] for v in meta),resumed=sum(v["resumed"] for v in meta))
    assert results["base"]["n"]==3600 and results["mentor"]["n"]==1800
    n=results["exam"]["n"]
    assert n in (540*len(runs(line,"exam")),720*len(runs(line,"exam")))
    timings=[v["wall_training"] for v in entries.values()]
    results["training_seconds"]=sum(timings)
    results["training_steps"]=sum(v["steps"] for v in entries.values())
    assert results["training_steps"]==14*120
    results["generating_seconds"]=sum(results[k]["sec"] for k in ("base","mentor","exam"))
    results["transfer_seconds"]=sum(v["seconds"] for v in traces if v["event"] in ("sent","received"))
    results["budgets"]=[]
    for rep in range(1,4):
        g1,u0,u1,d=[entries[f"{n}-z{line}"] for n in ("G1",f"U0r{rep}",f"U1r{rep}",f"Dr{rep}")]
        pair={}
        for metric in ("n_prompts","n_labels"):
            assert u0[metric]==u1[metric]
            assert d["fallback"] or d[metric]==2*u1[metric]
            pair[metric]=dict(u0=u0[metric],u1=u1[metric],g1=g1[metric],d=d[metric],
                             ratio_whole=(u1[metric]+g1[metric])/d[metric],d_minus_target=d[metric]-2*u1[metric])
        pair["fallback"]=d["fallback"]
        results["budgets"].append(pair)
    return results


def main(root,last,output):
    assert last in range(11,21)
    values=[measure(root,line) for line in range(11,last+1)]
    total=sum(v["wall_seconds"] for v in values)
    observed=mean(v["wall_seconds"] for v in values)
    remaining=observed*(20-last)
    print("line, wall, training, generation, transfer, extra D schedules")
    for v in values:
        print(v["line"],*(round(v[key],2) for key in ("wall_seconds","training_seconds","generating_seconds","transfer_seconds")),
              sum(w["fallback"] for w in v["budgets"]))
    print("sum measured wall",round(total,1),"sec. Forecast for remaining lines",round(remaining,1),"sec")
    # Controllers for a group start together. Never sum their overlapping wall clocks as spend.
    windows=[]
    for v in values:
        begin,finish=(dt.datetime.fromisoformat(v[k]) for k in ("started_utc","ended_utc"))
        if windows and begin<=windows[-1][1]:
            windows[-1]=(windows[-1][0],max(windows[-1][1],finish))
        else:windows.append((begin,finish))
    active=sum((finish-begin).total_seconds() for begin,finish in windows)
    report=dict(lines=values,active_seconds=active,sum_intervals=total,projected_remaining_seconds=remaining)
    print("Elapsed without double-counting concurrent lines",round(active,1),"sec")
    if output.exists():assert report==json.loads(output.read_bytes())
    else:output.write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=Path)
    ap.add_argument("last",type=int)
    ap.add_argument("output",type=Path)
    opt=ap.parse_args()
    main(opt.root,opt.last,opt.output)

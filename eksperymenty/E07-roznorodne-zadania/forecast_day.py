"""Projection from controller clocks only. Never opens an exam score, answer, or test case."""
import argparse
import datetime as dt
from pathlib import Path
import math
from schema_day import load,rows,store

def at(r):
    return dt.datetime.fromisoformat(r["utc"])


def estimate(home,pod,earlier,asof=None):
    info = load(home/f"contract-{pod}.json")
    assert info["disk"]==60 and info["cloud"]=="COMMUNITY" and info["cost"]<=0.75
    # Extra margin on temporary disk vs prior bill, and a separate reserve at end.
    hourly = info["cost"]+0.01
    start = dt.datetime.fromisoformat(info["createdAt"])
    when = dt.datetime.now(dt.timezone.utc) if asof is None else dt.datetime.fromisoformat(asof)
    events = rows(home/"timeline.jsonl")
    clock = [e for e in events if at(e)>=start]
    first = next(at(e) for e in clock if e["event"]=="first-start")
    last = next(at(e) for e in clock if e["event"]=="first-finished")
    elapsed = (when-start).total_seconds()
    t = {(v["event"],v.get("label")):at(v) for v in clock
         if v.get("host")=="gpu" and v["event"] in ("job","exit") and v.get("state")!="prior"}
    def duration(label):
        return (t["exit",label]-t["job",label]).total_seconds()
    def wall(job):
        beg = t["job","run-"+job]
        end = next(at(e) for e in clock if e["event"]=="exit" and e.get("label")=="save-"+job)
        return (end-beg).total_seconds()
    fixed = {k:wall(k) for k in ("old11","wide11","zero0")}
    base = duration("run-base21")+duration("run-mentor21")
    train = duration("train-test21-first")+duration("train-test21-second")
    exam = duration("run-test21")
    single = (last-first).total_seconds()-sum(fixed.values())
    overhead = max(single-base-train-exam,0)
    # The first line also pays any waiting for teacher checks not hidden by fixed exams.
    # For groups the same wait can overlap with adjacent lines. Keep half the observed
    # excess with a 40 second floor for scheduling/transfers and a separate upper scenario.
    line = base+train+exam+max(40,0.5*overhead)
    fixed_left = 9*(fixed["old11"]+fixed["wide11"]+6)
    exam_unit = (exam+fixed["old11"]+fixed["wide11"])/(14438+4662+3000)
    step = train/1680
    mix = 720*step+6348*exam_unit+36
    four = 480*step+1018*exam_unit+30
    eight = 3600*step+3054*exam_unit+36
    variants = []
    for n,x4,x8 in [(10,True,True),(10,True,False),(10,False,False),
                    (8,True,True),(8,True,False),(8,False,False)]:
        remaining = fixed_left+(n-1)*line+mix*n+four*n*x4+eight*x8
        cost = earlier+(elapsed+remaining)*hourly/3600
        high = cost+hourly*((n-1)*max(single-line,0)+0.06*remaining)/3600
        end = when+dt.timedelta(seconds=remaining)
        variants.append(dict(n=n,x4=x4,x8=x8,remaining_hours=remaining/3600,
                             total_usd=cost,slower_usd=high,forecast_end=end.isoformat(timespec="seconds")))
    return dict(pod=pod,utc=when.isoformat(),elapsed=elapsed,earlier=earlier,hourly=hourly,
                first_start=first.isoformat(),first_end=last.isoformat(),fixed=fixed,base=base,
                train=train,exam=exam,wall_no_fixed=single,overhead=overhead,
                forecast_line=line,forecast_fixed_left=fixed_left,forecast_mix=mix,
                forecast_four=four,forecast_eight=eight,options=variants)

if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder",type=Path)
    ap.add_argument("pod")
    ap.add_argument("earlier",type=float)
    a = ap.parse_args()
    file = a.folder/"forecast.json"
    rec = estimate(a.folder,a.pod,a.earlier,load(file)["utc"] if file.exists() else None)
    store(file,rec)
    print(rec)

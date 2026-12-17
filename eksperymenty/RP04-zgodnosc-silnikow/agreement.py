"""Assess transfer of the exact 19 model variants and diagnose decoding drift."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
from statistics import mean,stdev
from internal import OLD


def load(path):
    runs=defaultdict(dict)
    for line in path.read_bytes().splitlines():
        r=json.loads(line)
        key=(r["part"],r["id"])
        assert key not in runs[r["arm"]]
        runs[r["arm"]][key]=r
    return runs


def changes(a,b):
    assert set(a)==set(b)
    wins=losses=same=0
    for k in a:
        assert a[k]["template"]==b[k]["template"]
        if a[k]["text_sha256"]==b[k]["text_sha256"]:
            same+=1
            assert a[k]["ok"]==b[k]["ok"]
        wins+=a[k]["ok"] and not b[k]["ok"]
        losses+=b[k]["ok"] and not a[k]["ok"]
    return dict(n=len(a),win=wins,loss=losses,equal_text=same,equal_score=len(a)-wins-losses,
                delta=100*(wins-losses)/len(a),first=sum(r["ok"] for r in a.values()),
                second=sum(r["ok"] for r in b.values()))


def compare(runs,a,b):
    return [changes(runs[f"{a}-z{z}"],runs[f"{b}-z{z}"])["delta"] for z in range(4,7)]


def main(mac,gpu,clock,out):
    old=load(mac)
    current=load(gpu)
    assert set(old)==set(OLD) and set(current)==set(OLD)|{"again-M0","again-U1-z4"}
    times={}
    byarm={}
    for arm in OLD:
        seconds=0
        for part in ["znane","nowe"]:
            meta=json.loads((clock/f"{part}.{arm}.stat.json").read_bytes())
            assert not meta["resumed"]
            seconds+=meta["elapsed"]
        times[arm]=round(seconds,3)
        byarm[arm]=changes(current[arm],old[arm])
        assert byarm[arm]["n"]==540
    totals={k:sum(v[k] for v in byarm.values()) for k in ("equal_text","equal_score","n","win","loss")}
    repeat={}
    for arm in ("M0","U1-z4"):
        second=current["again-"+arm]
        original={k:v for k,v in current[arm].items() if k in second}
        repeat[arm]=changes(second,original)
        assert len(original)==(540 if arm=="M0" else 180)
    diffs={}
    for a,b in [("U1","U0"),("U1","D"),("U1","G1")]:
        d1,d0=compare(current,a,b),compare(old,a,b)
        deltas=[x-y for x,y in zip(d1,d0)]
        diffs[a+"-"+b]=dict(gpu=d1,mac=d0,shift=deltas,mean_gpu=mean(d1),mean_mac=mean(d0),
                              mean_shift=mean(deltas),sd_gpu=stdev(d1))
    main=diffs["U1-U0"]
    useful=(min(main["gpu"])>0 and main["mean_gpu"]>=3 and main["mean_gpu"]>main["sd_gpu"] and
            abs(main["mean_shift"])<1.5 and max(map(abs,main["shift"]))<=3)
    result=dict(useful=useful,by_arm=byarm,totals=totals,repeat=repeat,differences=diffs,times=times)
    out.write_text(json.dumps(result,indent=2)+"\n")
    print("RP04 rule",useful,"aggregate",totals,"sec",round(sum(times.values()),3))
    print("repeats",repeat)
    for key,v in diffs.items():print(key,v)
    for name,row in byarm.items():
        print(name,row["first"],row["second"],row["equal_text"],row["win"],row["loss"],times[name])


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    for arg in ("mac","gpu","clock","out"):ap.add_argument(arg,type=Path)
    opt=ap.parse_args()
    main(opt.mac,opt.gpu,opt.clock,opt.out)

"""RP03 and RP05. Pool-paired estimates with stratified resampling of whole templates."""
import argparse
from collections import defaultdict, Counter
import json
from pathlib import Path
import random
from statistics import mean,stdev

LAYOUT={"znane":(360,27,2/3),"nowe":(180,9,1/3)}
Z=(4,5,6)


def read(files):
    data=defaultdict(dict)
    meta={}
    errors=defaultdict(Counter)
    for path in files:
        for line in path.read_bytes().splitlines():
            row=json.loads(line)
            arm=row["arm"]
            if arm.startswith("again-"):continue
            k=(row["part"],row["id"])
            assert k not in data[arm] and row["template"]==meta.setdefault(k,row["template"])
            assert row["category"]!="awaria" or row.get("confirmed_exit") is True
            assert type(row["ok"]) is bool and row["ok"]==(row["category"]=="dobrze")
            data[arm][k]=int(row["ok"])
            errors[arm][row["category"]]+=1
    assert len(meta)==540
    for part,(n,nt,_) in LAYOUT.items():
        subset=[k for k in meta if k[0]==part]
        assert len(subset)==n and len({meta[k] for k in subset})==nt
    assert all(set(values)==set(meta) for values in data.values())
    return data,meta,errors


def cluster(diff,meta):
    strata=[]
    for part,(_,nt,weight) in LAYOUT.items():
        groups=defaultdict(list)
        for k,name in meta.items():
            if k[0]==part:groups[name].append(diff[k])
        assert len(groups)==nt
        summary=[(sum(groups[n]),len(groups[n])) for n in sorted(groups)]
        strata.append((summary,nt,weight))
    rng=random.Random(20261217)
    samples=[]
    for _ in range(10000):
        val=0.
        for pool,n,wt in strata:
            draw=rng.choices(pool,k=n)
            val+=wt*sum(t for t,_ in draw)/sum(s for _,s in draw)
        samples.append(100*val)
    samples.sort()
    return [samples[250],samples[9749]]


def pct(values):
    return {p:100*mean(v for k,v in values.items() if p=="all" or k[0]==p) for p in ("all",*LAYOUT)}


def named(data,stem,z,rep):
    return data[f"{stem}r{rep}-z{z}"]


def evaluate(data,meta,errors,baseline,arms,reference,pairs,reps):
    assert set(data)=={f"{a}r{r}-z{z}" for a in arms for r in range(1,reps+1) for z in Z}|{f"{reference}r1-z{z}" for z in Z}
    keys=sorted(meta)
    assert set(baseline)==set(keys)
    pools={}
    rows={}
    for arm in [*arms,reference]:
        rr=[1] if arm==reference else list(range(1,reps+1))
        pools[arm]={}
        for z in Z:
            aa=[named(data,arm,z,r) for r in rr]
            pools[arm][z]={k:mean(v[k] for v in aa) for k in keys}
        by_seed={z:pct(pools[arm][z]) for z in Z}
        training=[[sum(named(data,arm,z,r).values()) for r in rr] for z in Z]
        rows[arm]=dict(per_pool=by_seed,pass_counts=training,overall={p:mean(v[p] for v in by_seed.values())
                       for p in ("all",*LAYOUT)},pool_sd=stdev(v["all"] for v in by_seed.values()),
                       training_sd=[100*stdev(row)/540 for row in training] if len(rr)>1 else None)
    comparison={}
    for left,right in pairs:
        vectors=[{k:pools[left][z][k]-pools[right][z][k] for k in keys} for z in Z]
        pp=[pct(vec)["all"] for vec in vectors]
        diff={k:mean(vec[k] for vec in vectors) for k in keys}
        interval=cluster(diff,meta)
        avg=mean(pp)
        sd=stdev(pp)
        assert abs(avg-pct(diff)["all"])<1e-10
        result="unresolved"
        if all(v>0 for v in pp) and avg>=3 and avg>sd and interval[0]>0:result="positive"
        if all(v<0 for v in pp) and avg<=-3 and -avg>sd and interval[1]<0:result="negative"
        trials=[[100*(sum(named(data,left,z,r).values())-sum(named(data,right,z,r).values()))/540
                 for r in range(1,reps+1)] for z in Z]
        comparison[f"{left}-{right}"]=dict(per_pool=pp,per_training=trials,delta=pct(diff),sd=sd,interval=interval,rule=result)
    out=dict(arms=rows,comparisons=comparison,M0=pct(baseline),categories=dict(errors),blocks=reps)
    if "S2-S4" in comparison:
        shorter=comparison["S2-S4"]
        out["within_two_points"]=min(shorter["per_pool"])>-2 and shorter["interval"][0]>-2
    if "C2-C1" in comparison:
        out["change_in_gain"]=comparison["C2-C1"]["delta"]["all"]-comparison["C1-C0"]["delta"]["all"]
        by_pool=[{k:pools["C2"][z][k]-2*pools["C1"][z][k]+pools["C0"][z][k] for k in keys} for z in Z]
        out["change_by_pool"]=[pct(x)["all"] for x in by_pool]
        out["change_ci"]=cluster({k:mean(v[k] for v in by_pool) for k in keys},meta)
        assert abs(mean(out["change_by_pool"])-out["change_in_gain"])<1e-10
    return out


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("study",choices=("RP03","RP05"))
    ap.add_argument("baseline",type=Path)
    ap.add_argument("out",type=Path)
    ap.add_argument("files",type=Path,nargs="+")
    args=ap.parse_args()
    assert 1<=len(args.files)<=3  # cards allow only complete blocks when time-limited
    base,meta0,_=read([args.baseline])
    data,meta,errors=read(args.files)
    assert meta==meta0
    if args.study=="RP03":
        arms=["B2","S2","B4","S4"]
        ref="W"
        pairs=[("S2","B2"),("S2","S4"),("S2","B4"),("S4","B4"),("B2","B4")]
    else:
        arms=["C0","C1","C2","CD","CB"]
        ref="CW"
        pairs=[("C2","C1"),("C2","CD"),("C1","C0"),("C2","CB"),("CD","C0")]
    result=evaluate(data,meta,errors,base["M0"],arms,ref,pairs,len(args.files))
    args.out.write_text(json.dumps(result,indent=2)+"\n")
    print("M0",result["M0"])
    for arm,row in result["arms"].items():
        print(arm,row["pass_counts"],{k:round(v,3) for k,v in row["overall"].items()},"sd",round(row["pool_sd"],3))
    for k,r in result["comparisons"].items():
        print(k,r["rule"],[round(x,3) for x in r["per_pool"]],"delta",round(r["delta"]["all"],3),
              "sd",round(r["sd"],3),"CI",[round(x,3) for x in r["interval"]])
    for key in ("within_two_points","change_in_gain"):
        if key in result:print(key,result[key])

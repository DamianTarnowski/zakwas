"""RP10. Read a complete signed-off cohort. No model selection or data-dependent stopping."""
from collections import Counter,defaultdict
import argparse
import csv
import json
from pathlib import Path
import math
import random
from statistics import mean,stdev,variance

from scipy.stats import t

from protocol import runs


def decision(ds):
    n=len(ds)
    assert 6<=n<=10
    avg,sd=mean(ds),stdev(ds)
    radius=float(t.ppf(.975,n-1))*sd/math.sqrt(n)
    lo,hi=avg-radius,avg+radius
    if avg>=3 and avg>sd and lo>0:
        outcome="przewaga pierwszego wariantu"
    elif avg<=-3 and -avg>sd and hi<0:
        outcome="przewaga drugiego wariantu"
    elif lo>-3 and hi<3:
        outcome="efekt co najmniej 3 punktów wykluczony w tym układzie"
    else:
        outcome="nie rozstrzygnięto"
    note="mały dodatni efekt, poniżej progu" if lo>0 and avg<3 else ""
    return dict(mean=avg,sd=sd,interval=[lo,hi],ruling=outcome,note=note,
                positive=sum(x>1e-12 for x in ds),negative=sum(x< -1e-12 for x in ds),
                tied=sum(abs(x)<=1e-12 for x in ds),values=ds)


def analyze(path,end):
    lines=list(range(11,end+1))
    assert 6<=len(lines)<=10
    data=defaultdict(dict)
    meta={}
    with path.open(encoding="utf-8",newline="") as file:
        for v in csv.DictReader(file):
            key=(int(v["linia"]),v["wariant"],int(v["powtorzenie"]))
            ident=v["id"]
            assert ident not in data[key] and v["zaliczone"] in ("0","1")
            data[key][ident]=int(v["zaliczone"])
            attr=v["czesc"],v["szablon"]
            assert meta.setdefault(ident,attr)==attr
    expect={(0 if a=="M0" else line,a,r) for line in lines for a,_,r in runs(line,"exam")}
    assert set(data)==expect and all(set(values)==set(meta) for values in data.values())
    seen=[k for k in meta if meta[k][0]=="znane"]
    reserved=[k for k in meta if meta[k][0]=="nowe"]
    assert len(seen)==360 and len(reserved) in (180,360) and len(seen)+len(reserved)==len(meta)
    templates=sorted({meta[k][1] for k in reserved})
    assert len(templates)==9 and len({meta[k][1] for k in seen})==27
    assert len({meta[k][1] for k in meta})==36
    def pct(d):
        known=100*mean(d[k] for k in seen)
        novel=100*mean(d[k] for k in reserved)
        return dict(all=(2*known+novel)/3,znane=known,nowe=novel)
    def repetitions(line,a):
        return [data[line if a!="M0" else 0,a,j] for j in ([1,2,3] if a in ("U1","U0","D") else [0])]
    def averaged(line,a):
        group=repetitions(line,a)
        return {k:sum(d[k] for d in group)/len(group) for k in meta}
    arms=["M0","G1","U0","U1","D","W"]
    result={line:{a:pct(averaged(line,a)) for a in arms} for line in lines}
    report={"lines":result,"task_counts":[len(seen),len(reserved)],"comparisons":{},"levels":{}}
    for arm in arms:
        by_domain={}
        for part in ("all","znane","nowe"):
            values=[result[line][arm][part] for line in lines]
            item=dict(avg=mean(values),between=stdev(values))
            if arm in ("U0","U1","D"):
                reps=[[pct(v)[part] for v in repetitions(line,arm)] for line in lines]
                w=mean(variance(v) for v in reps)
                item.update(within=math.sqrt(w),between_adjusted=math.sqrt(max(0,variance(values)-w/3)),per_training=reps)
            by_domain[part]=item
        report["levels"][arm]=by_domain
    for a,b in (("U1","U0"),("U1","D"),("G1","M0"),("W","U1"),("D","U0")):
        primary=a=="U1"
        compare={}
        for part in ("all","znane","nowe"):
            diffs=[result[line][a][part]-result[line][b][part] for line in lines]
            details=decision(diffs) if primary else dict(mean=mean(diffs),sd=stdev(diffs),values=diffs)
            if primary and part!="all":details["scope"]="drugorzędne, dwie części testu"
            if a in ("U1","D") and b in ("U0","D"):
                reps=[[pct(x)[part]-pct(y)[part] for x,y in zip(repetitions(line,a),repetitions(line,b),strict=True)] for line in lines]
                details["within_paired"]=math.sqrt(mean(variance(d) for d in reps))
            if part=="nowe" and primary:
                grouped=defaultdict(list)
                for k in reserved:
                    val=mean(mean(v[k] for v in repetitions(line,a))-mean(v[k] for v in repetitions(line,b)) for line in lines)
                    grouped[meta[k][1]].append(val)
                assert abs(100*mean(x for vals in grouped.values() for x in vals)-mean(diffs))<1e-8
                rng=random.Random(20261217)
                stats=[(sum(grouped[t]),len(grouped[t])) for t in templates]
                draws=[]
                for _ in range(10000):
                    sample=rng.choices(stats,k=9)
                    draws.append(100*sum(v for v,n in sample)/sum(n for v,n in sample))
                draws.sort()
                details["templates_interval"]=[draws[250],draws[9749]]
                details["by_template"]={t:100*mean(grouped[t]) for t in templates}
            compare[part]=details
        report["comparisons"][f"{a}-{b}"]=compare
    return report


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("csv",type=Path)
    ap.add_argument("last",type=int)
    ap.add_argument("out",type=Path)
    args=ap.parse_args()
    res=analyze(args.csv,args.last)
    args.out.write_text(json.dumps(res,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for pair,domains in res["comparisons"].items():
        for domain,v in domains.items():
            print(pair,domain,round(v["mean"],4),round(v["sd"],4),
                  [round(x,4) for x in v.get("interval",[])],v.get("ruling","opis"),v.get("note",""),v.get("scope",""))

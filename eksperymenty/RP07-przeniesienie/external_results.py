"""External named exams. Equal weight per pool, then bootstrap whole tasks after averaging repetitions."""
from collections import Counter
import json
from pathlib import Path
import random
from statistics import mean,stdev
import argparse

def read(path):
    return [json.loads(row) for row in path.read_bytes().splitlines()]


def aggregate(mode,source,baseline):
    # The published AZ01 binary helper casts outcomes to int, so for repeated students
    # keep the per-task fractional average until after pooling here.
    if mode=="rp06":
        n=386
        groups={a:[[f"{a}-z{z}"] for z in range(4,7)] for a in ("U0","U1","D","U1w","G1")}
        groups["UG"]=[[f"UG-z{z}"] for z in range(1,4)]
        groups["3B"]=[["3B"]]
        pairs=[("U1","U0"),("U1","M0"),("U0","M0"),("U1","G1"),("U1","D"),("U1","U1w"),("U1","3B")]
    else:
        n=158
        if mode=="rp03":
            pupils,reference=["B2","S2","B4","S4"],"W"
            pairs=[("S2","B2"),("S2","S4"),("S4","B4")]
        else:
            pupils,reference=["C0","C1","C2","CD","CB"],"CW"
            pairs=[("C2","C1"),("C1","C0"),("C2","CD")]
        groups={a:[[f"{a}r{r}-z{z}" for r in range(1,4)] for z in range(4,7)] for a in pupils}
        groups[reference]=[[f"{reference}r1-z{z}"] for z in range(4,7)]
    groups["M0"]=[["M0"]]
    all_names={a for values in groups.values() for trials in values for a in trials}
    rows=read(source)
    if mode!="rp06":
        assert baseline is not None
        rows+=[v|{"arm":"M0"} for v in read(baseline)]
    assert len(rows)==len(all_names)*n
    keys=[v["id"] for v in rows if v["arm"]=="M0"]
    assert len(keys)==len(set(keys))==n
    if mode=="rp06":
        keys=[q["id"] for q in json.loads((source.parent/"questions.json").read_bytes())]
    assert set((v["id"],v["arm"]) for v in rows)=={(k,a) for k in keys for a in all_names}
    outcomes={a:{} for a in all_names}
    for v in rows:outcomes[v["arm"]][v["id"]]=int(v["verdict"]=="pass")
    aggregated={}
    summary={}
    for group,arms in groups.items():
        scores=[{k:mean(outcomes[a][k] for a in block) for k in keys} for block in arms]
        aggregated[group]=scores
        values=[100*mean(s.values()) for s in scores]
        counts=[[sum(outcomes[a].values()) for a in block] for block in arms]
        inner={a for block in arms for a in block}
        categories=Counter(v["verdict"] for v in rows if v["arm"] in inner)
        summary[group]=dict(counts=counts,mean=mean(values),sd=stdev(values) if len(values)>1 else None,
                            by_pool=values,categories=dict(categories))
    contrasts={}
    for left,right in pairs:
        right_side=aggregated[right]
        if len(right_side)==1:right_side=right_side*3
        assert len(aggregated[left])==len(right_side)==3
        diff=[[p[k]-q[k] for k in keys] for p,q in zip(aggregated[left],right_side)]
        delta=[100*mean(row) for row in diff]
        combined=[sum(x) for x in zip(*diff)]
        rng=random.Random(20261216)
        sample=sorted(100*sum(rng.choices(combined,k=n))/(3*n) for _ in range(10000))
        lo,hi=sample[250],sample[9749]
        avg,sd=mean(delta),stdev(delta)
        result="unresolved"
        if min(delta)>0 and avg>=3 and avg>sd and lo>0:result="positive"
        if max(delta)<0 and avg<=-3 and -avg>sd and hi<0:result="negative"
        contrasts[left+"-"+right]=dict(by_pool=delta,mean=avg,sd=sd,interval=[lo,hi],rule=result,
                    more_often=[[sum(x>0 for x in v),sum(x<0 for x in v)] for v in diff])
    return dict(n=n,groups=summary,contrasts=contrasts)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("mode",choices=("rp03","rp05","rp06"))
    ap.add_argument("source",type=Path)
    ap.add_argument("out",type=Path)
    ap.add_argument("--baseline",type=Path)
    a=ap.parse_args()
    res=aggregate(a.mode,a.source,a.baseline)
    a.out.write_text(json.dumps(res,indent=2)+"\n")
    for group,v in res["groups"].items():
        print(group,round(v["mean"],3),v["counts"],v["categories"])
    for name,v in res["contrasts"].items():
        print(name,v["rule"],round(v["mean"],3),round(v["sd"],3),[round(x,3) for x in v["interval"]])

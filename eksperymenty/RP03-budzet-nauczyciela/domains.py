"""Supplementary breakdown requested after the first E06 update. Do not change the main decision."""
from collections import defaultdict
import argparse
import itertools
import json
from pathlib import Path
from statistics import mean,stdev
from math import sqrt

from paired import read,LAYOUT,Z


def analyze(data,meta,left,right,reps=3):
    domains={}
    by_template={}
    for part in ["all",*LAYOUT]:
        ids=[k for k in meta if part=="all" or k[0]==part]
        def score(a,z,r):
            row=data[f"{a}r{r}-z{z}"]
            return 100*sum(row[k] for k in ids)/len(ids)
        def matrix(stem):
            return [[score(stem,z,r) for r in range(1,reps+1)] for z in Z]
        a,b=matrix(left),matrix(right)
        paired=[[x-y for x,y in zip(xs,ys)] for xs,ys in zip(a,b)]
        def within(rows):return sqrt(mean(stdev(row)**2 for row in rows))
        pool=[mean(vals) for vals in paired]
        combos=list(itertools.product(*paired))
        # Descriptive sensitivity to selecting one pre-paired run per pool, not independent samples.
        domains[part]=dict(n=len(ids),mean=mean(pool),pool_sd=stdev(pool),by_pool=pool,
            by_repeat=[mean(x) for x in zip(*paired)],matrix=paired,
            within_pool_sd={left:within(a),right:within(b),"paired":within(paired)},
            choices=len(combos),all_above=sum(min(v)>0 for v in combos),
            all_below=sum(max(v)<0 for v in combos),
            mean_range=[min(map(mean,combos)),max(map(mean,combos))])
        for name in sorted({meta[k] for k in ids}):
            if part=="all":continue
            tasks=[k for k in ids if meta[k]==name]
            assert name not in by_template
            gap=[100*mean([data[f"{left}r{r}-z{z}"][k]-data[f"{right}r{r}-z{z}"][k]
                          for r in range(1,reps+1) for k in tasks]) for z in Z]
            by_template[name]=dict(part=part,n=len(tasks),mean=mean(gap),by_pool=gap)
    assert len(by_template)==36
    assert abs(domains["all"]["mean"]-sum(domains[p]["mean"]*info[2] for p,info in LAYOUT.items()))<1e-8
    return dict(domains=domains,templates=by_template)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("study",choices=("RP03","RP05"))
    ap.add_argument("out",type=Path)
    ap.add_argument("files",type=Path,nargs=3)
    args=ap.parse_args()
    pairs=[("S4","B4"),("S2","B2"),("S2","S4"),("S2","B4")] if args.study=="RP03" else [
        ("C2","C1"),("C2","CD"),("C1","C0"),("C2","CB"),("CD","C0")]
    data,meta,_=read(args.files)
    reports={f"{a}-{b}":analyze(data,meta,a,b) for a,b in pairs}
    args.out.write_text(json.dumps(reports,indent=2)+"\n")
    for pair,report in reports.items():
        for label,v in report["domains"].items():
            print(pair,label,round(v["mean"],3),"pool",[round(x,2) for x in v["by_pool"]],
                  "repeat",[round(x,2) for x in v["by_repeat"]],"paired SD",round(v["within_pool_sd"]["paired"],2),
                  "choices",v["all_above"],v["all_below"])

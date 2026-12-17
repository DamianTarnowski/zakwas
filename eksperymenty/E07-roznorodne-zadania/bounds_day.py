"""Post-result sensitivity to execution limits. No change to a recorded verdict or to a card."""
import argparse
import csv
from collections import Counter
import itertools
from pathlib import Path
import math
import statistics as st
from scipy.stats import t
from analysis_day import boot
from schema_day import store, load

UNCERTAIN = {"awaria","czas","runtime","timeout"}


def limits(folder,part,left,right,paired):
    count = Counter()
    ok = Counter()
    maybe = Counter()
    tasks = set()
    lines = {left:set(),right:set()}
    with (folder/"werdykty.csv").open("r",encoding="utf-8") as src:
        for v in csv.DictReader(src):
            p = v["egzamin"]
            if part!=("external" if p in ("HE","MBPP") else p):
                continue
            a = v["wariant"]
            if a not in lines:
                continue
            i,z = v["id"],int(v["linia"])
            lines[a].add(z)
            tasks.add(i)
            k = a,i,z
            count[k]+=1
            ok[k]+=int(v["zaliczone"])
            maybe[k]+=int(v["kategoria"] in UNCERTAIN)
    assert len(lines[left])==len(lines[right])==10
    assert len(tasks)==dict(external=518,R=500,known=360,new=180)[part]
    rep = {name:(1 if name=="X4" else 3) for name in lines}
    assert all(value==rep[a] for (a,_,_),value in count.items()) and len(count)==20*len(tasks)
    base = {a:[] for a in lines}
    upper = {a:[] for a in lines}
    for a in lines:
        for z in sorted(lines[a]):
            n = sum(ok[a,i,z] for i in tasks)
            m = sum(maybe[a,i,z] for i in tasks)
            base[a].append(100*n/(rep[a]*len(tasks)))
            upper[a].append(100*(n+m)/(rep[a]*len(tasks)))
    mu = st.mean(base[left])-st.mean(base[right])
    assert abs(mu-load(folder/"analysis.json")["comparisons"][f"{left}-{right}/{part}"]["mean"])<1e-10
    mean_low = st.mean(base[left])-st.mean(upper[right])
    mean_high = st.mean(upper[left])-st.mean(base[right])
    def max_var(lo,hi):
        # The maximum of a convex quadratic over a box is attained at a corner.
        return max(st.variance(v) for v in itertools.product(*zip(lo,hi)))
    if paired:
        assert lines[left]==lines[right]
        lo = [a-b for a,b in zip(base[left],upper[right])]
        hi = [a-b for a,b in zip(upper[left],base[right])]
        var = max_var(lo,hi)
    else:
        var = sum(max_var(base[a],upper[a]) for a in lines)
    # Conservative common bound, Welch df >= 9 for two arms of 10 lines.
    width = float(t.ppf(.975,9))*math.sqrt(var/10)
    def extreme(benefit):
        arr = []
        for i in sorted(tasks):
            def score(a):
                return sum(ok[a,i,z]+(maybe[a,i,z] if a==benefit else 0) for z in lines[a])
            arr.append(100*(score(left)*(3//rep[left])-score(right)*(3//rep[right]))/30)
        return boot(arr)
    # Monotonicity of each resampled mean for a fixed set of indices.
    return dict(flagged={a:sum(maybe[a,i,z] for i in tasks for z in lines[a]) for a in lines},
                mean=[mean_low,mean_high],t_outer=[mean_low-width,mean_high+width],
                bootstrap_outer=[extreme(right)[0],extreme(left)[1]])


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("study",type=int,choices=(7,8,9))
    args=p.parse_args()
    checks={7:[("external","U0","U0-w",False),("R","U1","U0",True),("R","U1","D",True)],
            9:[("new","M","K",True),("known","M","U1",True),("external","M","K",True)]}
    checks[8]=[("external","X4","U0",True),("R","X4","U0",True)]
    result = {f"{a}-{b}/{part}":limits(args.folder,part,a,b,match)
              for part,a,b,match in checks[args.study]}
    store(args.folder/"execution-limits.json",result)
    print(result)

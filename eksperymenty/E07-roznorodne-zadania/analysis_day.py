"""Frozen decision rules for E07/E09/E08. Read complete, SHA-checked verdict tables only."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import math
from pathlib import Path
import statistics as st
import numpy as np
from scipy.stats import t
from schema_day import sha,load,store,SIZES,HOLDOUT,REP

EXT = ("HE","MBPP")
RP = ("known","new")


def boot(per_task):
    rng = np.random.default_rng(20261217)
    m = len(per_task)
    a = np.array(per_task,dtype=float)
    means = np.concatenate([a[rng.integers(0,m,(250,m))].mean(axis=1) for _ in range(40)])
    assert len(means)==10_000
    return np.percentile(means,[2.5,97.5]).tolist()


def verdict(values,sd,interval,sampled,dose=False):
    avg = st.mean(values)
    lo,hi = interval
    low,high = sampled
    n = len(values)
    pos = sum(d>1e-10 for d in values)
    neg = sum(d< -1e-10 for d in values)
    if dose:
        threshold = {10:8,8:7}.get(n)
        if threshold and avg+1e-10>=3 and pos>=threshold:
            return "zysk rośnie z dawką"
        if threshold and avg-1e-10<=-3 and neg>=threshold:
            return "dawka szkodzi"
        inside = low> -3 and high<3
    else:
        if avg+1e-10>=3 and avg>sd and min(lo,low)>0:
            return "przewaga pierwszego wariantu"
        if avg-1e-10<=-3 and -avg>sd and max(hi,high)<0:
            return "przewaga drugiego wariantu"
        inside = min(lo,low)> -3 and max(hi,high)<3
    if inside:
        return "efekt co najmniej 3 punktów wykluczony"
    return "nie rozstrzygnięto"


def compare(a,b,paired=True,dose=False):
    # Each row represents one complete line, each column the same exam question.
    x,y = np.array(a),np.array(b)
    assert x.shape[1]==y.shape[1] and x.shape[1]>0 and len(x)>=6 and len(y)>=6
    mx,my = x.mean(axis=1).tolist(),y.mean(axis=1).tolist()
    if paired:
        assert x.shape==y.shape
        ds = (x-y).mean(axis=1).tolist()
        sd = st.stdev(ds)
        se = sd / math.sqrt(len(ds))
        df = len(ds)-1
    else:
        # Only the mean is taken across the unpaired contrast. Do not invent pairings.
        ds = [st.mean(mx)-st.mean(my)]
        vx,vy = st.variance(mx),st.variance(my)
        sd = math.sqrt(vx+vy)
        cx,cy = vx/len(mx),vy/len(my)
        se = math.sqrt(cx+cy)
        df = (cx+cy)**2/(cx**2/(len(mx)-1)+cy**2/(len(my)-1)) if se else min(len(mx),len(my))-1
    mu = st.mean(ds)
    radius = float(t.ppf(.975,df))*se
    interval = [mu-radius,mu+radius]
    effect = x.mean(axis=0)-y.mean(axis=0)
    assert abs(float(effect.mean())-mu)<1e-9
    sampled = boot(effect)
    ruling = verdict(ds,sd,interval,sampled,dose)
    signal = ""
    if not dose and abs(mu)<3 and (min(interval[0],sampled[0])>0 or max(interval[1],sampled[1])<0):
        signal = "mały dodatni efekt" if mu>0 else "mały ujemny efekt"
    info = dict(mean=mu,sd=sd,interval=interval,df=df,bootstrap=sampled,ruling=ruling,signal=signal,
                questions=x.shape[1],paired=paired,x=mx,y=my)
    if paired:
        info.update(deltas=ds,pos=sum(v>1e-10 for v in ds),neg=sum(v< -1e-10 for v in ds))
    return info


def analyze(folder,study):
    folder = folder.resolve()
    data = defaultdict(dict)
    counts = defaultdict(Counter)
    labels = defaultdict(set)
    keys = defaultdict(set)
    digest = {s[66:]:s[:64] for s in (folder/"sumy.txt").read_text().splitlines()}
    for f in ("werdykty.csv","templates.json","stages.json"):
        assert sha(folder/f)==digest[f]
    templates = load(folder/"templates.json")
    with (folder/"werdykty.csv").open("r",encoding="utf-8",newline="") as src:
        for v in csv.DictReader(src):
            z,a,r,p,k = int(v["linia"]),v["wariant"],int(v["powtorzenie"]),v["egzamin"],v["id"]
            assert v["zaliczone"] in ("0","1") and p in HOLDOUT
            d = int(v["zaliczone"])
            assert (d==1)==(v["kategoria"] in ("pass","dobrze"))
            assert k not in data[z,a,r,p]
            data[z,a,r,p][k] = d
            keys[p].add(k)
            labels[a].add(z)
            counts[a,p][v["kategoria"]]+=1
    assert all(len(group)==SIZES[p] for p,group in keys.items())
    assert len(set.union(*keys.values()))==sum(len(v) for v in keys.values())
    n = len(labels["M" if study==9 else "U0"])
    assert 6<=n<=10
    expected = set()
    def register(arm,lines,reps,sections):
        for z in lines:
            for r in reps:
                for p in sections:
                    expected.add((z,arm,r,p))
    main = range(21,21+n)
    long_test = EXT+("R",)
    if study==7:
        register("M0",[0],[0],long_test+RP)
        for arm in ("G1","W"):
            register(arm,main,[0],long_test)
        for arm in ("U0","U1","D"):
            register(arm,main,REP,long_test+(RP if arm!="D" else ()))
        for arm in ("U0-w","D-w"):
            register(arm,range(11,21),REP,long_test)
    elif study==9:
        for arm in ("M","K","U1"):
            register(arm,range(11,11+n),REP,EXT+RP)
    else:
        register("M0",[0],[0],long_test)
        for arm in ("U0","D"):
            register(arm,main,REP,long_test)
        if "X4" in labels:
            register("X4",main,[4],long_test)
        if "X8" in labels:
            register("X8",[0],REP,long_test)
    assert set(data)==expected
    for (z,a,r,p),vals in data.items():
        assert set(vals)==keys[p]
    parts = {p:((p,),None) for p in keys}
    parts["external"] = (EXT,None)
    if "new" in keys:
        parts["without_sort"] = (("new",),{k for k in keys["new"] if templates[k]!="tablice-3-drugi"})
        parts["second"] = (("new",),keys["new"]-parts["without_sort"][1])
        parts["rp10"] = (RP,None)
        assert len(parts["second"][1])==20
    if study==7:
        assert sha(folder/"groups.json")==digest["groups.json"]
        groups = load(folder/"groups.json")
        assert set(groups)==keys["HE"]|keys["MBPP"]
        for label,field,flag in (("old_types","old_types",True),("other_types","old_types",False),
                                 ("least_similar","least_similar",True)):
            parts[label] = (EXT,{i for i,v in groups.items() if v[field]==flag})
    def matrix(a,part):
        names,subset = parts[part]
        indexed = sorted((i,p) for p in names for i in keys[p] if subset is None or i in subset)
        lines = []
        for z in sorted(labels[a]):
            reps = sorted({r for line,arm,r,p in expected if (line,arm,p)==(z,a,names[0])})
            assert reps
            lines.append([100*sum(data[z,a,r,p][i] for r in reps)/len(reps) for i,p in indexed])
        return np.array(lines)
    results = dict(n=n,study=study,levels={},comparisons={},categories={f"{a}/{p}":dict(v) for (a,p),v in counts.items()})
    for a in sorted(labels):
        for part,(ps,subset) in parts.items():
            if not all(any(arm==a and p==piece for z,arm,r,p in expected) for piece in ps):
                continue
            x = matrix(a,part)
            means = x.mean(axis=1).tolist()
            results["levels"][a+"/"+part] = dict(mean=st.mean(means),sd=st.stdev(means) if len(means)>1 else None,
                            lines=means,ids=sorted(labels[a]),questions=x.shape[1])
    def pair(a,b,part,paired=True,dose=False):
        if paired:
            assert labels[a]==labels[b]
        info = compare(matrix(a,part),matrix(b,part),paired=paired,dose=dose)
        results["comparisons"][f"{a}-{b}/{part}"] = info
        return info
    if study==7:
        for section in ("external","HE","MBPP","R","old_types","other_types","least_similar"):
            pair("U0","U0-w",section,False)
        control = pair("U0","D-w","external",False)
        for part in ("R","external"):
            pair("U1","U0",part)
            pair("U1","D",part)
            pair("W","U0",part)
        for part in ("new","known","rp10"):
            pair("U1","U0",part)
        old = folder.parent.parents[2]/"zakwas-runpod/runs/rp10"
        totals = {}
        for arm,ls in [("U0",main),("D-w",range(11,21))]:
            if arm=="U0":
                meta = [load(folder.parent/f"test{z}-training.json")["models"][f"U0r{r}-z{z}"] for z in ls for r in REP]
            else:
                meta = [load(old/f"L{z}-training.json")["models"][f"Dr{r}-z{z}"] for z in ls for r in REP]
            totals[arm] = {k:st.mean([m[k] for m in meta]) for k in ("n_prompts","n_labels")}
            totals[arm]["total"] = totals[arm]["n_prompts"]+totals[arm]["n_labels"]
        results["material_control"] = dict(tokens=totals,at_least_as_many=totals["D-w"]["total"]>=totals["U0"]["total"],
                                      above_zero=min(control["interval"][0],control["bootstrap"][0])>0)
    if study==9:
        for part in ("new","without_sort","second","known","rp10","external","HE","MBPP"):
            pair("M","K",part)
            pair("M","U1",part)
            pair("K","U1",part)
        assert sha(folder/"sorting.json")==digest["sorting.json"]
        flags = defaultdict(dict)
        for z,a,r,p,k,val in load(folder/"sorting.json"):
            assert p=="new" and k in parts["second"][1] and val in (0,1)
            assert k not in flags[z,a,r]
            flags[z,a,r][k] = val
        assert set(flags)=={(z,a,r) for a in ("M","K","U1") for z in labels[a] for r in REP}
        assert all(set(v)==parts["second"][1] for v in flags.values())
        rates = {a:[100*sum(sum(flags[z,a,r].values()) for r in REP)/60 for z in sorted(labels[a])]
                 for a in ("M","K","U1")}
        deltas = [m-k for m,k in zip(rates["M"],rates["K"],strict=True)]
        pos = sum(x>1e-10 for x in deltas)
        price = results["comparisons"]["M-U1/known"]
        results["mechanism"] = dict(rates=rates,deltas=deltas,mean=st.mean(deltas),positive=pos,
            supported=n in (8,10) and pos>={8:7,10:8}[n] and st.mean(deltas)+1e-10>=15,
            cheap=min(price["interval"][0],price["bootstrap"][0])> -3)
    if study==8:
        if "X4" in labels:
            for part in ("external","R"):
                pair("X4","U0",part,dose=True)
        if "X8" in labels:
            results["x8_seeds"] = {p:[100*st.mean(val for part in parts[p][0] for val in data[0,"X8",r,part].values())
                                        for r in REP] for p in ("external","R","HE","MBPP")}
    return results


if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder",type=Path)
    ap.add_argument("study",type=int,choices=(7,8,9))
    opt = ap.parse_args()
    result = analyze(opt.folder,opt.study)
    store(opt.folder/"analysis.json",result)
    for k,v in result["comparisons"].items():
        print(k,round(v["mean"],3),[round(x,3) for x in v["interval"]],
              [round(x,3) for x in v["bootstrap"]],v["ruling"],v["signal"])

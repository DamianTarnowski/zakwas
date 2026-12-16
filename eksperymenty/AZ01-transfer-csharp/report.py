"""Read the completed evidence. Never re-run or select the best student."""
import argparse
from collections import Counter
import json
from pathlib import Path
import random
from statistics import mean, stdev


def rows(path):
    data = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    index = {x["id"]:x for x in data}
    assert len(index) == len(data), path
    return index


def timing(root):
    mac = cloud = mi = ci = mo = co = same = n = 0
    for part in ["znane","nowe"]:
        meta=json.loads((root/"e05"/f"test-{part}.jsonl.stat.json").read_text())
        stats=json.loads((root/"evidence"/f"{part}.M0.stat.json").read_text())
        baseline=rows(root/"e05"/f"test-{part}.jsonl")
        observed=rows(root/"evidence"/f"{part}.M0.jsonl")
        assert set(baseline)==set(observed) and not stats["resumed"]
        mac+=meta["czas_s"]
        cloud+=stats["elapsed"]
        mi+=meta["tokeny_promptu"]
        mo+=meta["tokeny_wygenerowane"]
        ci+=stats["n_input"]
        co+=stats["n_generated"]
        same+=sum(observed[k]["text"].strip()==v["tekst"].strip() for k,v in baseline.items())
        n+=len(baseline)
    result=dict(n=n,mac_seconds=mac,azure_seconds=cloud,azure_duration_vs_mac=cloud/mac,
                mac_input=mi,azure_input=ci,mac_generated=mo,azure_generated=co,
                mac_per_second=n/mac,azure_per_second=n/cloud,identical_trimmed=same)
    adapter_stats=root/"evidence/nowe.U1-z4.stat.json"
    if adapter_stats.exists():
        adapter=rows(root/"evidence/nowe.U1-z4.jsonl")
        ref=rows(root/"e05/U1-z4.test-nowe.jsonl")
        obs=rows(root/"evidence/nowe.M0.jsonl")
        meta=json.loads(adapter_stats.read_text())
        assert len(adapter)==180 and set(adapter)==set(ref)==set(obs)
        assert meta["adapters"] and meta["arm"]=="U1-z4"
        assert all(adapter[k]["prompt_hash"]==obs[k]["prompt_hash"] for k in adapter)
        result["adapter"]=dict(arm=meta["arm"],n=len(adapter),seconds=meta["elapsed"],
                   identical_mac=sum(adapter[k]["text"].strip()==ref[k]["tekst"].strip() for k in ref),
                   different_from_base=sum(adapter[k]["text"].strip()!=obs[k]["text"].strip() for k in ref))
    return result


def compare(a,b,keys):
    assert len(a)==len(b)==3
    diff = [[int(x[k])-int(y[k]) for k in keys] for x,y in zip(a,b)]
    win = [r.count(1) for r in diff]
    lose = [r.count(-1) for r in diff]
    nn=len(keys)
    changes=[100*sum(r)/nn for r in diff]
    raw=[sum(row) for row in zip(*diff)]
    rng=random.Random(20261216)
    dist=sorted(100*sum(rng.choices(raw,k=nn))/(3*nn) for _ in range(10000))
    lo,hi=dist[250],dist[9749]
    avg=mean(changes)
    sd=stdev(changes)
    formal="unresolved"
    if all(x>0 for x in changes) and avg>=3 and avg>sd and lo>0:
        formal="positive"
    if all(x<0 for x in changes) and avg<=-3 and -avg>sd and hi<0:
        formal="negative"
    return dict(positive=win,negative=lose,net=[x-y for x,y in zip(win,lose)],
                per_seed=changes,avg=avg,sd=sd,interval=[lo,hi]),formal


def exam(root):
    keys=[v["id"] for v in json.loads((root/"questions.json").read_text())]
    assert len(keys)==len(set(keys))==158
    rv={}
    success={}
    prompt_sha={}
    for path in sorted((root/"evidence").glob("judge.*.jsonl")):
        name=path.name.split(".")[1]
        scores=rows(path)
        answers=rows(path.with_name(f"exam.{name}.jsonl"))
        assert set(scores)==set(answers)==set(keys),name
        for key,row in answers.items():
            assert row["prompt_hash"]==prompt_sha.setdefault(key,row["prompt_hash"]), (name,key)
        count=Counter(x["verdict"] for x in scores.values())
        success[name]={k:v["verdict"]=="pass" for k,v in scores.items()}
        meta=json.loads(path.with_name(f"exam.{name}.stat.json").read_text())
        rv[name]=dict(n=len(keys),passed=count["pass"],pct=100*count["pass"]/len(keys),
                      categories=dict(count),rename_only=sum(x["rename"]=="pass" for x in scores.values()),
                      capped=meta["capped"],seconds=meta["elapsed"],generated=meta["n_generated"])
    groups={}
    for group in ["M0","U0","U1","D","G1","UG","3B"]:
        names=[group] if group in ("M0","3B") else [f"{group}-z{z}" for z in ([1,2,3] if group=="UG" else [4,5,6])]
        if all(n in rv for n in names):
            vals=[rv[n]["pct"] for n in names]
            groups[group]=dict(arms=names,passes=[rv[n]["passed"] for n in names],avg=mean(vals),
                               sd=stdev(vals) if len(vals)>1 else None)
    pairs={}
    result="incomplete"
    for a,b in [("U1","U0"),("U1","M0"),("U0","M0"),("U1","G1"),("U1","D"),("U1","3B")]:
        if a not in groups or b not in groups:
            continue
        def data(g):
            arr=[success[key] for key in groups[g]["arms"]]
            return arr*3 if len(arr)==1 else arr
        pairs[f"{a}-{b}"],decision=compare(data(a),data(b),keys)
        if (a,b)==("U1","U0") and all(x in groups for x in ["M0","U0","U1","UG"]):
            result=decision
    return dict(decision=result,groups=groups,pairs=pairs,variants=rv)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=["timing","exam"])
    parser.add_argument("root",type=Path,nargs="?",default=Path("."))
    args=parser.parse_args()
    res=timing(args.root) if args.mode=="timing" else exam(args.root)
    print(json.dumps(res,indent=2))

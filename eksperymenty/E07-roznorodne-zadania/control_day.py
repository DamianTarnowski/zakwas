"""Independent arithmetic and provenance checks on safe copies. No exam code is run here."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import argparse
import csv
import json
import math
import random
import re
import statistics as st
import sys
import tarfile

from schema_day import sha,load,store,rows,signature,SORT

FENCE = chr(96)*3
CODE = re.compile(FENCE+"[^\n"+chr(96)+"]*\n(.*?)(?:"+FENCE+r"|\Z)",re.S)


def snippet(text):
    m = CODE.search(text)
    return (m.group(1) if m else text).strip()


def check_material(home,limit):
    pool = load(home/"frozen.json.gz")
    report = load(home/"gate-report.json")
    hold = set(pool["blocked"])
    assert sha(home/"frozen.json.gz")==report["frozen_sha"]
    assert len(hold)==1558 and len(set(pool["R"]))==500
    public = load(home/"public.json.gz")
    lookup = {v["id"]:v for v in public["all"]}
    ext = {q["skrot"] for k,ls in public.items() if k!="all" for q in ls}
    assert ext | {lookup[k]["skrot"] for k in pool["R"]} == hold
    eligible = set(lookup)-set(pool["R"])
    difficulty = [set(load(home/f"in-level{i}.json.gz")) for i in range(1,len(report["level_hits"])+1)]
    assert sum(map(len,difficulty))==len(set.union(*difficulty))
    assert len(eligible)==4470
    references = {}
    seen = set()
    for i in range(1,11):
        first = {v["id"]:v["tekst"] for v in load(home/f"gate{i}.json.gz")["answers"]}
        failures = set(load(home/f"in-redo{i}.json.gz"))
        retry = {v["id"]:v["tekst"] for v in load(home/f"redo{i}.json.gz")["answers"]} if failures else {}
        assert failures==set(retry) and failures<=set(first) and not seen.intersection(first)
        seen.update(first)
        references.update(first)
        references.update(retry)
    assert seen==set(lookup)
    used = {}
    result = {}
    for z in range(21,limit+1):
        a,b = (pool["pools"][str(z)][p] for p in ("A","B"))
        assert len(set(a+b))==2*report["pool"] and set(a+b)<=eligible
        used[z] = set(a+b)
        examples = load(home/f"in-second{z}.json.gz") | load(home/f"in-first{z}.json.gz")
        assert examples["D"]==examples["G1"]+examples["U0"]
        assert [x["id"] for x in examples["W"]]==b
        choices = defaultdict(set)
        for part in ("base","mentor"):
            for r in load(home/f"{part}{z}.json.gz")["answers"]:
                choices[part,r["id"]].add(snippet(r["tekst"]))
        for arm,ls in examples.items():
            allow = set(a if arm=="G1" else a+b if arm=="D" else b)
            assert len({q["id"] for q in ls})==len(ls)
            for q in ls:
                i = q["id"]
                assert i in allow and q["skrot"]==signature(q)==lookup[i]["skrot"] and q["skrot"] not in hold
                prefix = FENCE+"csharp\n"
                assert q["odpowiedz"].startswith(prefix) and q["odpowiedz"].endswith("\n"+FENCE)
                text = q["odpowiedz"][len(prefix):-4]
                if arm=="W":
                    assert text==snippet(references[i])
                else:
                    assert text in choices["mentor" if arm=="U1" else "base",i]
        result[z] = {k:len(v) for k,v in examples.items()}
    for x,y,n,both_b in report["overlaps"]:
        if max(x,y)<=limit:
            assert len(used[x]&used[y])==n
            assert len(set(pool["pools"][str(x)]["B"]) & set(pool["pools"][str(y)]["B"]))==both_b
    print("verified source of examples and all 14B references",limit-20,"lines")
    return dict(counts=result,overlap_level=len(set(pool["R"])&set.union(*difficulty)))


def dose(home,limit):
    pool = load(home/"frozen.json.gz")
    lines = list(range(21,limit+1))
    packs = {z:load(home/f"in-second{z}.json.gz") for z in lines}
    denom = sum(len(packs[z]["U0"]) for z in lines)
    report = {}
    for key in [f"four{z}" for z in lines]+["eight0"]:
        f = home/f"in-{key}.json.gz"
        if not f.exists():
            continue
        if key=="eight0":
            arm,ls,cap = "X8",lines,1200
        else:
            z = int(key[4:])
            arm,ls,cap = "X4",[z,lines[(lines.index(z)+1)%len(lines)]],480
        attempts = defaultdict(list)
        for z in ls:
            for part in ("A","B"):
                for k in pool["pools"][str(z)][part]:
                    attempts[k].append(z)
        selected = {i:min(zs) for i,zs in attempts.items()}
        expected = [v for z in sorted(ls) for v in packs[z]["D"] if selected[v["id"]]==z]
        group = load(f)[arm]
        assert group==expected and len({v["id"] for v in group})==len(group)
        steps = min(cap,round(Fraction(120*len(group)*len(lines),denom)))
        training = load(home/f"{key}-training.json")["models"]
        assert len(training)==(3 if key=="eight0" else 1)
        for m in training.values():
            assert m["steps"]==steps and m["data_n"]==len(group)
        accepted_any = len({v["id"] for z in ls for v in packs[z]["D"]})
        report[key] = dict(unique=len(attempts),accepted=len(group),steps=steps,
                           later_only=accepted_any-len(group),exposures=steps*8/len(group))
    return report


def mechanism(home,limit):
    labels = load(home/"e09/templates.json")
    chosen = {k for k,v in labels.items() if v=="tablice-3-drugi"}
    assert len(chosen)==20
    flags = {(z,a,r,k):flag for z,a,r,p,k,flag in load(home/"e09/sorting.json") if p=="new"}
    old = home.parents[2]/"zakwas-runpod/runs/rp10"
    freq = defaultdict(Counter)
    draws = defaultdict(Counter)
    core_sources = {}
    for z in range(11,limit-9):
        pair = load(home/f"in-mix{z}.json.gz")
        assert pair["M"]==load(home/f"in-second{z+10}.json.gz")["U0"]
        core_sources[z] = {}
        with tarfile.open(home/f"mix{z}.tar","r:") as tf:
            for r in range(1,4):
                plan = json.load(tf.extractfile(f"work/mix{z}/evidence/schedule-{r}.json"))
                assert plan["seed"]==100*z+r
                g = plan["groups"]
                for arm in ("M","K"):
                    chosen_rows = g[arm]["selected"]
                    data = pair["core"] + [pair[arm][i] for i in chosen_rows]
                    batches = g[arm]["batches"]
                    assert len(batches)==120
                    n = len(pair["core"])
                    counts = Counter(j for row in batches for j in row)
                    assert max(counts[i] for i in range(n))-min(counts[i] for i in range(n))<=1
                    seen = Counter()
                    for row in batches:
                        assert len({data[j]["id"] for j in row})==8
                        assert max(row[:6])<n<=min(row[6:])
                        for j in row[6:]:
                            q = data[j]
                            seen[q["id"]]+=1
                            draws[arm]["n"]+=1
                            if SORT.search(snippet(q["odpowiedz"])):
                                draws[arm]["sort"]+=1
                                if "[]" in q["sygnatura"].split("(",1)[1]:
                                    draws[arm]["sort_array"]+=1
                    nums = [seen[q["id"]] for q in pair[arm]]
                    assert sum(nums)==240 and max(nums)-min(nums)<=1
                assert [b[:6] for b in g["K"]["batches"]]==[b[:6] for b in g["M"]["batches"]]
                core_sources[z][r] = g["K"]["core_n"]
        for file in (home/f"mix{z}.json.gz",old/f"L{z}-exam.json.gz"):
            for v in load(file)["answers"]:
                arm,i,r = v["arm"],v["id"],v["rep"]
                if arm not in ("M","K","U1") or i not in chosen:
                    continue
                text = snippet(v["tekst"])
                sorted_ = bool(SORT.search(text))
                assert flags.pop((z,arm,r,i))==int(sorted_)
                freq[arm]["n"]+=1
                freq[arm]["sort"]+=int(sorted_)
                if re.search(r"\bDistinct\s*\(",text):
                    freq[arm]["distinct"]+=1
                    freq[arm]["distinct_and_sort"]+=int(sorted_)
    assert not flags and sum(v["n"] for v in freq.values())==180*(limit-20)
    return dict(rates=freq,draws=draws,core=core_sources)


def replay(home,id_):
    dest = home / f"e0{id_}"
    report = load(dest/"analysis.json")
    groups = load(dest/"groups.json") if id_==7 else {}
    second = {k for k,v in load(dest/"templates.json").items() if v=="tablice-3-drugi"}
    used = set.union(*(set(load(file)) for file in home.glob("in-level*.json.gz")))
    tallies = defaultdict(Counter)
    count = 0
    with (dest/"werdykty.csv").open("r",encoding="utf-8") as file:
        for v in csv.DictReader(file):
            count+=1
            q,p,z = v["id"],v["egzamin"],int(v["linia"])
            include = [p]
            if p in ("HE","MBPP"):
                include.append("external")
                if groups:
                    include.append("old_types" if groups[q]["old_types"] else "other_types")
                    if groups[q]["least_similar"]:
                        include.append("least_similar")
            if p in ("known","new"):
                include.append("rp10")
                if p=="new":
                    include.append("second" if q in second else "without_sort")
            if p=="R" and q not in used:
                include.append("without_screen")
            for part in include:
                t = tallies[v["wariant"]+"/"+part,z]
                t["n"]+=1
                t["hits"]+=int(v["zaliczone"])
    agg = defaultdict(dict)
    for (name,z),t in tallies.items():
        agg[name][z] = Fraction(100*t["hits"],t["n"])
    for name,stats in report["levels"].items():
        values = [agg[name][z] for z in stats["ids"]]
        assert abs(float(st.mean(values))-stats["mean"])<1e-10
        assert all(abs(float(a)-b)<1e-10 for a,b in zip(values,stats["lines"],strict=True))
    for key,stats in report["comparisons"].items():
        pair,part = key.split("/")
        left,right = pair.split("-",1)
        a,b = agg[left+"/"+part],agg[right+"/"+part]
        d = st.mean(a.values())-st.mean(b.values())
        if stats["paired"]:
            assert a.keys()==b.keys()
            ds = [x-b[z] for z,x in a.items()]
            sd = st.stdev(ds)
            assert sum(v>0 for v in ds)==stats["pos"]
        else:
            sd = math.hypot(st.stdev(a.values()),st.stdev(b.values()))
        assert abs(float(d)-stats["mean"])<1e-10 and abs(sd-stats["sd"])<1e-10
    return dict(count=count,checks=len(report["levels"])+len(report["comparisons"]),
                no_difficulty_overlap={name.split("/")[0]:float(st.mean(g.values())) for name,g in agg.items()
                                       if name.endswith("/without_screen")})


if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder",type=Path)
    ap.add_argument("action",choices=("material","final"))
    ap.add_argument("--last",type=int,default=30)
    opt = ap.parse_args()
    base = opt.folder.resolve()
    result = check_material(base,opt.last)
    if opt.action=="final":
        result.update(dose=dose(base,opt.last),sort=mechanism(base,opt.last),
                      checks={s:replay(base,s) for s in (7,9,8)})
        store(base/"independent.json",result)
    print(json.dumps(result,ensure_ascii=False))

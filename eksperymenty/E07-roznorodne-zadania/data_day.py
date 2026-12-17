"""R620 stages for E07, E09, E08. No hidden examples in outgoing bundles."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import random
import shutil
import time

from schema_day import (OWNER, IN, OUT, DATA, CANDIDATES, REP, SIZES, load, rows, sha, dump, store,
                        save_rows, tasks, split, verify_answers, verify_input, verify_public, signature)
from bench_day import (PR, RP, SEVEN, EIGHT, NINE, initial, locked, judge, plain, rp_rows, sprawdz)


def saved(job):
    kind,z = split(job)
    home = NINE if kind == "mix" else EIGHT if kind in ("four","eight") else SEVEN
    return home / job


def out(key,data):
    verify_input(key,data)
    path = OUT/(key+".json.gz")
    store(path,data)
    print("issued",key,sha(path),flush=True)


def inputs(key):
    return verify_input(key,load(OUT/(key+".json.gz")))


def expected(job):
    kind,z = split(job)
    public = inputs("public")
    extra = inputs(job) if kind in ("redo","level") else None
    frozen = inputs("frozen") if kind not in ("gate","redo","level","old","mix") else None
    return tasks(job,public,frozen,extra)


def ingest(job,checksum):
    home = saved(job)
    src = IN/(job+".json.gz")
    assert sha(src) == checksum
    obj = load(src)
    verify_answers(job,obj,expected(job))
    dest = home / "answers.json.gz"
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        part = dest.with_suffix(".transfer")
        shutil.copyfile(src,part)
        assert sha(part)==checksum
        part.replace(dest)
    assert sha(dest) == checksum
    store(home/"generated.json",dict(stats=obj["stats"],sha256=checksum))
    print("checked",job,len(obj["answers"]),checksum,flush=True)


def examine(job,lane):
    with locked(lane):
        home = saved(job)
        digest = load(home/"generated.json")["sha256"]
        assert sha(home/"answers.json.gz") == digest
        stamp = home/(lane+".done.json")
        if stamp.exists():
            info = load(stamp)
            assert info["input"] == digest and sha(home/(lane+".jsonl")) == info["verdicts"]
            return
        start = time.monotonic()
        relevant = [v for v in load(home/"answers.json.gz")["answers"]
                    if (v["part"] in ("HE","MBPP")) == (lane == "ext")]
        assert relevant
        outcomes,n = judge(relevant,lane,4 if lane=="ext" else 8)
        result = []
        for v,(ok,kind) in zip(relevant,outcomes,strict=True):
            assert ok == (kind in ("pass","dobrze"))
            item = {k:v[k] for k in ("arm","rep","part","id","proba","tokeny","uciete")}
            result.append(item | dict(dobrze=ok,kategoria=kind))
        dest = home/(lane+".jsonl")
        save_rows(dest,result)
        store(stamp,dict(input=digest,verdicts=sha(dest),n=len(relevant),unique_new=n,seconds=time.monotonic()-start))
        print("checked",job,lane,len(relevant),n,round(time.monotonic()-start,1),flush=True)


def scores(job,lane="int"):
    home = saved(job)
    info = load(home/(lane+".done.json"))
    path = home/(lane+".jsonl")
    assert sha(path) == info["verdicts"]
    items = rows(path)
    assert len(items) == info["n"]
    return items


def accepted(job):
    home = saved(job)
    assert split(job)[0] in ("gate","redo","base","mentor")
    raw = load(home/"answers.json.gz")
    key = lambda q:(q["part"],q["id"],q["proba"])
    answers = {key(v):v for v in raw["answers"]}
    marked = scores(job)
    assert len(answers) == len(marked) == len(raw["answers"])
    first = {}
    for r in sorted(marked,key=key):
        v = answers.pop(key(r))
        if r["dobrze"]:
            code = sprawdz.wytnij_kod(v["tekst"])
            assert code.strip()
            first.setdefault(v["id"],(v["proba"],code))
    assert not answers
    return first


def retry(z):
    job = f"gate{z}"
    passed = accepted(job)
    left = [v["id"] for v in expected(job)["gate"] if v["id"] not in passed]
    out(f"redo{z}",left)
    print("gate",z,"accepted",len(passed),"need second",len(left))


def qualified():
    keep = {}
    for z in range(1,11):
        first = accepted(f"gate{z}")
        missing = inputs(f"redo{z}")
        second = accepted(f"redo{z}") if missing else {}
        assert set(second) <= set(missing)
        assert not first.keys() & second.keys() and not (first.keys() | second.keys()) & keep.keys()
        keep.update(first)
        keep.update(second)
    return keep


def level(which,keys,exclude):
    sample = random.Random(207001+which).sample(sorted(set(keys)-set(exclude)),200)
    out(f"level{which}",sample)


def qualify():
    keep = qualified()
    accepted_ids = {k:keep[k][0] for k in sorted(keep)}
    store(DATA/"bramka14.json",accepted_ids)
    print("confirmed",len(keep),"by round",dict(Counter(accepted_ids.values())))
    if len(keep)<2100:
        raise RuntimeError("STOP: fewer than 2100 qualified candidates")
    level(1,keep,[])


def difficulty(round_id):
    values = scores(f"level{round_id}")
    select = inputs(f"level{round_id}")
    assert len(select)==len(values)==200 and set(select)=={v["id"] for v in values}
    return sum(int(v["dobrze"]) for v in values)


def freeze(which):
    choices = load(DATA/"bramka14.json")
    assert len(choices)>=2100
    data = {q["id"]:q for q in rows(DATA/"kandydaci.jsonl") if q["id"] in choices}
    assert data.keys()==choices.keys()
    hits = [difficulty(1)]
    removed = []
    if hits[0]>160:
        removed = sorted(data,key=lambda k:(-data[k]["latwosc"],k))[:round(Fraction(3*len(data),10))]
        for k in removed:
            del data[k]
        print("trimmed",len(removed),"remaining",len(data))
        if len(data)<2100:
            raise RuntimeError("STOP: fewer than 2100 after trimming")
        if which == 1:
            level(2,data,inputs("level1"))
            print("REPEAT",hits[0],"of 200")
            return
        assert which == 2 and not set(inputs("level1")) & set(inputs("level2"))
        hits.append(difficulty(2))
    else:
        assert which == 1
    print("level",hits,"of 200",flush=True)
    if min(hits)<50 or len(data)<2100:
        raise RuntimeError("STOP: failed difficulty gate, consult lead")
    count = 450 if len(data)>=2900 else 350
    test = random.Random(207001).sample(sorted(data),500)
    public = inputs("public")
    base = verify_public(public)
    exam = test + [v["id"] for part in ("HE","MBPP","known","new") for v in public[part]]
    blocked = sorted({base[k]["skrot"] for k in exam})
    assert len(blocked)==len(exam)==1558
    # Freeze before sampling A or B. Only R620 holds the cases.
    save_rows(DATA/"test-R.jsonl",[data[i] for i in test])
    store(DATA/"test.skroty.txt","".join(h+"\n" for h in blocked))
    store(DATA/"test.sha256",sha(DATA/"test-R.jsonl")+"  test-R.jsonl\n"+sha(DATA/"test.skroty.txt")+"  test.skroty.txt\n")
    rest = sorted(data.keys()-set(test))
    pools = {}
    indices = {}
    for z in range(21,31):
        seq = random.Random(z).sample(rest,2*count)
        assert len(set(seq)) == 2*count and not {base[i]["skrot"] for i in seq}.intersection(blocked)
        pools[str(z)] = {"A":seq[:count],"B":seq[count:]}
        indices[z] = set(seq)
        store(DATA/f"L{z}.json",pools[str(z)])
    overlaps = [[i,j,len(indices[i]&indices[j]),len(set(pools[str(i)]["B"]) & set(pools[str(j)]["B"]))]
                for i,j in combinations(indices,2)]
    out("frozen",dict(R=test,pools=pools,blocked=blocked))
    meta = dict(qualified=len(choices),level_hits=hits,excluded=removed,kept=len(data),
                pool=count,overlaps=overlaps,test_sha=sha(DATA/"test-R.jsonl"),
                frozen_sha=sha(OUT/"frozen.json.gz"),candidate_sha=CANDIDATES)
    store(DATA/"frozen.json",meta)
    store(OUT/"gate-report.json",{k:v for k,v in meta.items() if k!="excluded"})
    print("FROZEN",len(choices),hits,len(data),count,meta["test_sha"])


def frozen():
    info = load(DATA/"frozen.json")
    assert info["test_sha"] == sha(DATA/"test-R.jsonl")
    assert info["frozen_sha"] == sha(OUT/"frozen.json.gz")
    value = inputs("frozen")
    assert value["blocked"] == (DATA/"test.skroty.txt").read_text().splitlines()
    return value


def check_examples(examples,allowed,blocked):
    assert len(examples) == len({v["id"] for v in examples}) == len({signature(v) for v in examples})
    for q in examples:
        assert q["id"] in allowed and q["skrot"]==signature(q) and q["skrot"] not in blocked


def examples(lookup,seq,selected):
    fence = chr(96)*3
    return [plain(lookup[i])|dict(odpowiedz=fence+"csharp\n"+selected[i][1]+"\n"+fence)
            for i in seq if i in selected]


def teacher(job):
    kind,z = split(job)
    assert kind in ("base","mentor")
    info = frozen()
    lookup = verify_public(inputs("public"))
    table = info["pools"][str(z)]
    approved = accepted(job)
    a,b = table["A"],table["B"]
    assert set(approved)<=set(b if kind=="mentor" else a+b)
    if kind=="base":
        values = {"G1":examples(lookup,a,approved),"U0":examples(lookup,b,approved)}
        values["D"] = values["G1"] + values["U0"]
    else:
        originals = load(saved(f"base{z}")/"answers.json.gz")["answers"]
        prompts = {(r["id"],r["proba"]):(r["prompt_hash"],r["seed"]) for r in originals if r["part"]=="B"}
        second = load(saved(job)/"answers.json.gz")["answers"]
        assert prompts == {(r["id"],r["proba"]):(r["prompt_hash"],r["seed"]) for r in second}
        values = {"U1":examples(lookup,b,approved),"W":examples(lookup,b,qualified())}
        assert len(values["W"])==len(b)
    for arm,seq in values.items():
        check_examples(seq,set(a if arm=="G1" else a+b if arm=="D" else b),set(info["blocked"]))
        assert len(seq)>=8, (job,arm,len(seq),"too few distinct items for one batch")
        save_rows(SEVEN/f"L{z}"/f"{arm}.train.jsonl",seq)
    if kind=="base":
        out(f"first{z}",dict(G1=values["G1"]))
    else:
        for arm in ("U0","D"):
            values[arm] = rows(SEVEN/f"L{z}"/f"{arm}.train.jsonl")
        out(f"second{z}",values)
    print(job,{a:len(v) for a,v in values.items()},flush=True)


def target():
    last = int((SEVEN/"target.txt").read_text())
    assert last in (28,30)
    return list(range(21,last+1))


def confirm_target(last):
    assert last in (28,30)
    assert (saved("test21")/"generated.json").is_file()
    store(SEVEN/"target.txt",str(last)+"\n")
    print("target",target())


def mix(z):
    assert z+10 in target()
    info = frozen()
    assert len(set(info["blocked"]))==1558
    types = {v["szablon"] for v in rows(PR/"test-nowe.zadania.jsonl")}
    assert len(types)==9
    allowed = {q["id"]:plain(q) for q in rows(PR/f"L{z}-B.zadania.jsonl")}
    values = {}
    for dest,arm in [("core","U1"),("K","U0")]:
        prior = rp_rows(z,arm+".train")
        assert not {q["szablon"] for q in prior}.intersection(types)
        assert all(allowed[q["id"]]==plain(q) for q in prior)
        values[dest] = [plain(q)|{"odpowiedz":q["odpowiedz"]} for q in prior]
        check_examples(values[dest],allowed,set(info["blocked"]))
    values["M"] = rows(SEVEN/f"L{z+10}"/"U0.train.jsonl")
    check_examples(values["M"],info["pools"][str(z+10)]["B"],set(info["blocked"]))
    out(f"mix{z}",values)
    for k,v in values.items():
        save_rows(NINE/f"L{z}"/f"{k}.train.jsonl",v)


def dose(job):
    kind,z = split(job)
    lines = target()
    assert kind in ("four","eight")
    pool = lines if kind=="eight" else [z,lines[(lines.index(z)+1)%len(lines)]]
    info = frozen()
    seen = set()
    examples = []
    raw = 0
    kept = {}
    skipped_later = 0
    for line in sorted(pool):
        membership = info["pools"][str(line)]
        ids = membership["A"]+membership["B"]
        raw += len(ids)
        good = rows(SEVEN/f"L{line}"/"D.train.jsonl")
        assert {v["id"] for v in good} <= set(ids)
        add = [q for q in good if q["id"] not in seen]
        kept[line] = len(add)
        skipped_later += len({q["id"] for q in good if q["id"] in seen}-{q["id"] for q in examples})
        examples += add
        seen.update(ids)
    check_examples(examples,seen,set(info["blocked"]))
    denom = sum(len(rows(SEVEN/f"L{i}"/"U0.train.jsonl")) for i in lines)
    count = len(examples)
    assert count>0 and denom>0 and len(seen)<=raw
    uncapped = round(Fraction(120*count*len(lines),denom))
    steps = min(1200 if kind=="eight" else 480,uncapped)
    assert steps*8>=count
    arm = "X8" if kind=="eight" else "X4"
    out(job,{arm:examples})
    save_rows(EIGHT/job/(arm+".train.jsonl"),examples)
    info = dict(lines=pool,raw=raw,unique=len(seen),accepted=count,by_line=kept,
                U0_total=denom,U0_lines=len(lines),before_cap=uncapped,steps=steps,
                later_successes_skipped=skipped_later)
    store(EIGHT/job/"dose.json",info)
    print("steps",steps,"unique",len(seen),"accepted",count,flush=True)


def run(action,key,h):
    initial()
    if action=="ingest":
        ingest(key,h)
    elif action=="score":
        examine(key,h)
    elif action=="prepare":
        if key=="qualify":
            qualify()
        elif key.startswith("freeze"):
            freeze(int(key[-1]))
        elif key.startswith("mix"):
            mix(split(key)[1])
        elif key.startswith(("four","eight")):
            dose(key)
        elif key.startswith("target"):
            confirm_target(int(key[6:]))
        else:
            raise ValueError(key)
    elif action=="teach":
        kind,z = split(key)
        assert kind in ("gate","redo","base","mentor","level")
        examine(key,"int")
        if kind=="gate":
            retry(z)
        elif kind in ("base","mentor"):
            teacher(key)
    else:
        raise ValueError(action)


if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("action",choices=("ingest","score","prepare","teach"))
    ap.add_argument("key")
    ap.add_argument("arg",nargs="?")
    opt = ap.parse_args()
    run(opt.action,opt.key,opt.arg)

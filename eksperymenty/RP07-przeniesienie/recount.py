"""Independent, read-only checks of named C# exam totals and exact replay/cache identities."""
from pathlib import Path
import collections
import hashlib
import gzip
import json
import random
import statistics
import argparse


def read(path):
    return [json.loads(v) for v in path.read_bytes().splitlines()]


def key(mode,item):
    return hashlib.sha256(json.dumps([mode,item["id"],item["text"]],ensure_ascii=True).encode()).hexdigest()


def inspect(root,series):
    mb=series=="rp06"
    src=root/series
    cache_dir=root/"rp01/r620-final"
    parts=([cache_dir/"rp06/checked.jsonl"] if mb else
           [cache_dir/"evidence/compiled.jsonl",cache_dir/"evidence/compiled-rp07.jsonl"])
    cache={r["key"]:r["outcome"] for p in parts for r in read(p)}
    with gzip.open(src/("mbpp.jsonl.gz" if mb else f"external-{series}.jsonl.gz"),"rt",encoding="utf-8") as f:
        responses=list(map(json.loads,f))
    assert len(responses)=={"rp03":6162,"rp05":7584,"rp06":7720}[series]
    filename="mbpp-scores.jsonl" if mb else f"transfer-{series}.jsonl"
    original={(r["arm"],r["id"]):r for r in read(src/filename)}
    final={(r["arm"],r["id"]):r for r in read(src/"structural"/filename)}
    assert len(original)==len(final)==len(responses)
    changes={(r["arm"],r["id"]):r for r in read(root/f"rp01/replay-{series}.jsonl")}
    bad=set(json.loads((src/"invalid.json").read_bytes())) if mb else set()
    seen=set()
    for r in responses:
        k=(r["arm"],r["id"])
        assert k not in seen
        seen.add(k)
        if r["id"] in bad:
            assert original[k]["verdict"]=="invalid_task" and original[k]==final[k]
            continue
        cached=cache[key("mbpp" if mb else "named",r)]
        assert cached|{"arm":r["arm"]}==original[k]
        if k not in changes:
            assert final[k]==original[k]
            continue
        v=changes[k]
        assert original[k]["verdict"]==v["before"]
        assert final[k]=={f:v[f] for f in ("id","arm","verdict","detail","rename")}
    assert seen==set(original)==set(final)
    print("verified exact task, text, score and replay",series,len(responses))
    return final


def exploratory(root,series,table):
    # Descriptive only, after reading the primary outcomes. Repeated students share the same 158 tasks.
    base={r["id"]:int(r["verdict"]=="pass") for r in read(root/"rp01/value-scores/named/evidence/judge.M0.jsonl")}
    groups=["B2","S2","B4","S4","W"] if series=="rp03" else ["C0","C1","C2","CD","CB","CW"]
    keys=list(base)  # Match the order of the pinned 158 questions during resampling.
    assert len(keys)==158
    student={}
    for group in groups:
        names=sorted({name for name,k in table if name.startswith(group+"r")})
        assert len(names)==(3 if group in ("W","CW") else 9)
        outcomes=[[int(table[a,k]["verdict"]=="pass") for k in keys] for a in names]
        student[group]=[sum(v)/len(v) for v in zip(*outcomes)]
    student["M0"]=[base[k] for k in keys]
    pairs=([("S2","B2"),("S4","B4"),("S2","M0"),("S4","M0")] if series=="rp03" else
           [("C2","C1"),("C2","CB"),("C2","CD"),("C2","C0"),("C2","M0"),("C0","M0")])
    report={}
    for a,b in pairs:
        diff=[x-y for x,y in zip(student[a],student[b])]
        rng=random.Random(20261216)
        samples=sorted(100*sum(rng.choices(diff,k=158))/158 for _ in range(10000))
        report[a+"-"+b]=dict(pp=100*statistics.mean(diff),n_better=sum(v>0 for v in diff),
            n_worse=sum(v<0 for v in diff),ci=[samples[250],samples[9749]])
    return report


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=Path)
    opt=ap.parse_args()
    for series in ("rp06","rp03","rp05"):
        scores=inspect(opt.root,series)
        if series=="rp06":continue
        report=exploratory(opt.root,series,scores)
        print(series,report)
        (opt.root/series/"transfer-exploratory.json").write_text(json.dumps(report,indent=2)+"\n")

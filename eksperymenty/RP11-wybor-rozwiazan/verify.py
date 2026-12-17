"""RP11. Keep the exam blind, use the same verified RP10 inputs, judge and program policy."""
from pathlib import Path
import collections
import hashlib
import csv
import gzip
import json
import random
import math
import io
import sys
import time

from prepare import *
import confirm
from protocol import tag


def check_picks(line,payload):
    names=f"L{line}"
    items=rows(DATA11/f"{names}-options.jsonl")
    assert len(items)==len(payload["ranking"])>=90
    pool={q["id"]:q for q in rows(DATA/f"{names}-B.zadania.jsonl")}
    data={arm:[] for arm in GROUPS}
    rng=random.Random(line)
    for record,rank in zip(items,payload["ranking"],strict=True):
        assert record["id"]==rank["id"] and rank["line"]==line
        q=pool[record["id"]]
        src={v["j"]:v["code"] for v in record["options"]}
        options=rank["options"]
        assert [v["j"] for v in options]==sorted(src)
        for v in options:
            assert v["sha256"]==hashlib.sha256(src[v["j"]].encode()).hexdigest()
            assert math.isfinite(v["nll"]) and v["nll"]>=0 and 1<v["length"]<=1024
        expected={"N":min(options,key=lambda e:(e["nll"],e["j"]))["j"],
                  "O":min(options,key=lambda e:(-e["nll"],e["j"]))["j"],
                  "L":rng.choice(sorted(src))}
        assert expected==rank["picks"]
        for a,j in expected.items():
            body=chr(96)*3+"csharp\n"+src[j]+"\n"+chr(96)*3
            data[a].append({k:q[k] for k in ("id","szablon","sygnatura","opis")}|dict(odpowiedz=body))
    for a,items in data.items():
        dane_kod.kontrola_przecieku(items,DATA/"test.skroty.txt",DATA/"test.szablony-nowe.txt")
        file=DATA11/f"{names}-{a}.train.jsonl"
        store(file,lines_as_text(items))
        assert digest(file)==payload["train_hash"][a]
    store(RESULT11/names/"choices.jsonl",lines_as_text(payload["ranking"]))


def evaluate(line,sha):
    owner()
    corpus.frozen()
    root=RESULT11/f"L{line}"
    root.mkdir(exist_ok=True,mode=0o700)
    assert root.resolve()==root
    path=WORK/f"rp10/L{line}-picked.json.gz"
    assert digest(path)==sha
    with gzip.open(path,"rb") as file:
        raw=file.read(32_000_001)
    assert len(raw)<=32_000_000
    payload=json.loads(raw)
    assert payload["line"]==line
    check_picks(line,payload)
    tasks={q["id"]:q for part in ("znane","nowe") for q in rows(DATA/f"test-{part}.wzorce.jsonl")}
    prompts={v["id"]:v["prompt_hash"] for v in rows(RESULT/"L11/M0-test.answers.jsonl")}
    assert len(tasks)==540 and set(tasks)==set(prompts)
    data=payload["answers"]
    ids={(a,r,k) for k in tasks for a in GROUPS for r in (1,2,3)}
    assert len(data)==len(ids)==4860 and {(v["arm"],v["rep"],v["id"]) for v in data}==ids
    assert all(v["part"]=="test" and v["proba"]==v["seed"]==0 and
               v["prompt_hash"]==prompts[v["id"]] and isinstance(v["tekst"],str)
               and len(v["tekst"])<=65536 and 0<v["tokeny"]<=320 for v in data)
    assert len(payload["stats"])==9
    for a in GROUPS:
        for r in (1,2,3):
            subset=[v for v in data if v["arm"]==a and v["rep"]==r]
            info,=[v for v in payload["stats"] if v["arm"]==a and v["rep"]==r]
            assert info["n"]==540 and info["slots"]==64 and info["tokens"]==sum(v["tokeny"] for v in subset)
            store(root/f"{tag(a,r)}-test.answers.jsonl",lines_as_text(subset))
    store(root/"generation.json",payload["stats"])
    if (root/"receipt.json").exists():
        assert json.loads((root/"receipt.json").read_bytes())["input"]==sha
        return
    start=time.monotonic()
    scores=sprawdz.ocen_odpowiedzi(tasks,data)
    assert len(scores)==len(ids) and {(v["arm"],v["rep"],v["id"]) for v in scores}==ids
    confirm.check(sprawdz,tasks,scores,root/"worker-review.jsonl")
    fields=("arm","rep","id","proba","tokeny","uciete","dobrze","kategoria")
    store(root/"exam-scores.jsonl",lines_as_text([{k:v[k] for k in fields} for v in scores]))
    store(root/"receipt.json",dict(input=sha,seconds=time.monotonic()-start,count=len(scores)))
    print("verified row count",len(scores),flush=True)


def deliver(last):
    owner()
    corpus.frozen()
    assert 16<=last<=20 and (RESULT11/"target.txt").read_text().strip()==str(last)
    cases={q["id"]:(part,q["szablon"]) for part in ("znane","nowe") for q in rows(DATA/f"test-{part}.zadania.jsonl")}
    table=io.StringIO()
    writer=csv.writer(table,lineterminator="\n")
    writer.writerow(["linia","wariant","powtorzenie","czesc","szablon","id","zaliczone"])
    times={}
    for line in range(11,last+1):
        home=RESULT11/f"L{line}"
        review=rows(home/"exam-scores.jsonl")
        assert len(review)==4860 and {(v["arm"],v["rep"],v["id"]) for v in review}=={
               (a,r,k) for k in cases for a in GROUPS for r in (1,2,3)}
        for v in sorted(review,key=lambda x:(x["arm"],x["rep"],x["id"])):
            assert v["dobrze"]==(v["kategoria"]=="dobrze")
            part,shape=cases[v["id"]]
            writer.writerow([line,v["arm"],v["rep"],part,shape,v["id"],int(v["dobrze"])])
        times[line]=dict(grading=json.loads((home/"receipt.json").read_bytes()),
                         generation=json.loads((home/"generation.json").read_bytes()))
    store(RESULT11/"werdykty.csv",table.getvalue())
    store(RESULT11/"stages.json",times)
    for folder in (DATA11,RESULT11):
        entries=sorted(p for p in folder.rglob("*") if p.is_file() and p!=folder/"sumy.txt" and not p.name.startswith("."))
        assert all(not p.is_symlink() and p.resolve().is_relative_to(folder) for p in entries)
        store(folder/"sumy.txt","".join(f"{digest(p)}  {p.relative_to(folder).as_posix()}\n" for p in entries))
        print(len(entries),digest(folder/"sumy.txt"))
    print("verified",4860*(last-10),"rows",digest(RESULT11/"werdykty.csv"))


if __name__=="__main__":
    corpus.initialize(8)
    if sys.argv[1]=="deliver":deliver(int(sys.argv[2]))
    else:
        z=int(sys.argv[1])
        assert z in LINES
        evaluate(z,sys.argv[2])

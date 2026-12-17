"""RP10 on R620. Only stripped questions and approved training examples leave the judge."""
from pathlib import Path
import argparse
import csv
import gzip
import io
import hashlib
import json
import tarfile
import time
from collections import Counter

import corpus
from corpus import DATA,RESULT,WORK,BASE,store,rows,digest,sprawdz,dane_kod
from protocol import runs,tag,read_batch,verify_bundle


def out(line):
    root=RESULT/f"L{line}" if line else WORK/"rp10/technical"
    root.mkdir(exist_ok=True,mode=0o700)
    assert root.resolve()==root
    return root


def source(line,part):
    if not line:
        if part=="A":
            ref=BASE/"dane/e03/dym.wzorce.jsonl"
            seq=rows(ref)
            assert len(seq)==90
            return seq
        assert part=="test"
        return [v|{"part":"znane"} for v in rows(BASE/"dane/e05/test-znane.wzorce.jsonl")[:16]]
    corpus.frozen()
    if part=="test":
        return [v|{"part":p} for p in ("znane","nowe") for v in rows(DATA/f"test-{p}.wzorce.jsonl")]
    assert part in ("A","B")
    f=DATA/f"L{line}-{part}.wzorce.jsonl"
    assert digest(f)==json.loads((DATA/f"L{line}.json").read_bytes())[f.name]
    return rows(f)


def to_json(items):
    return "".join(json.dumps(v,ensure_ascii=False)+"\n" for v in items)


def bundle(line,name,values):
    root=f"rp10/L{line}/input/"
    fields={root+k:v.encode() for k,v in values.items()}
    manifest="".join(hashlib.sha256(raw).hexdigest()+"  "+k+"\n" for k,raw in fields.items())
    fields[root+name+".sha256"]=manifest.encode()
    path=WORK/"rp10"/f"L{line}-{name}.tgz"
    if not path.exists():
        tmp=path.with_suffix(".creating")
        with tarfile.open(tmp,"w:gz") as tar:
            for k,raw in fields.items():
                entry=tarfile.TarInfo(k)
                entry.mode=0o600
                entry.size=len(raw)
                tar.addfile(entry,io.BytesIO(raw))
        tmp.replace(path)
    assert verify_bundle(path,line,name)=={s[66:]:s[:64] for s in manifest.splitlines()}
    print(digest(path)," "+path.name,flush=True)


def prepare(line):
    test=source(line,"test")
    corpus.hx(test)
    controls=DATA if line else BASE/"dane/e05"
    values={"blocked.txt":(controls/"test.skroty.txt").read_text(),
            "reserved.txt":(controls/"test.szablony-nowe.txt").read_text()}
    hashes=set(values["blocked.txt"].splitlines())
    assert corpus.hx(test)<=hashes
    for part in (["A","B","test"] if line else ["A","test"]):
        tasks=source(line,part)
        public=[{k:v[k] for k in ("id","sygnatura","opis","szablon","skrot")} for v in tasks]
        if part=="test":
            for q,v in zip(public,tasks):q["part"]=v["part"]
        else:
            assert not corpus.hx(public)&hashes
            assert not {v["szablon"] for v in tasks}&set(values["reserved.txt"].splitlines())
        values[part+".jsonl"]=to_json(public)
    if line:bundle(line,"examquestions",{"test.jsonl":values.pop("test.jsonl")})
    bundle(line,"questions",values)


def checked(line,phase,sha):
    path=WORK/"rp10"/f"L{line}-{phase}.json.gz"
    assert digest(path)==sha
    index,stats=read_batch(path,line,phase)
    dest=out(line)
    count=1 if phase=="exam" else 4
    prompt={}
    if phase=="mentor":
        prompt={(v["id"],v["proba"]):v["prompt_hash"] for v in rows(dest/"M0-B.answers.jsonl")}
    elif phase=="exam" and line>11:
        prompt={(v["id"],v["proba"]):v["prompt_hash"] for v in rows(out(11)/"M0-test.answers.jsonl")}
    for arm,part,r in runs(line,phase):
        tasks=source(line,part)
        expected={(v["id"],i) for v in tasks for i in range(count)}
        answers=index[arm,part,r]
        assert set(answers)==expected
        for key,v in answers.items():
            assert v["prompt_hash"]==prompt.setdefault(key,v["prompt_hash"])
        if phase=="mentor" or (phase=="exam" and line>11):assert set(prompt)==expected
        store(dest/f"{tag(arm,r)}-{part}.answers.jsonl",to_json(answers[k] for k in sorted(answers)))
    store(dest/f"{phase}-timing.json",dict(stats=stats,sha256=sha))
    return index


def evaluate(tasks,items):
    index={v["id"]:v for v in tasks}
    assert len(index)==len(tasks)
    scores=sprawdz.ocen_odpowiedzi(index,items)
    assert len(scores)==len(items)
    assert all(v["dobrze"]==(v["kategoria"]=="dobrze") for v in scores)
    import confirm
    confirm.check(sprawdz,index,scores,WORK/"rp10/worker-review.jsonl")
    return scores


def score_rows(scores):
    return [{k:v[k] for k in ("arm","part","rep","id","proba","tokeny","uciete","dobrze","kategoria")} for v in scores]


def make_training(tasks,selections):
    assert len(selections)<=len(tasks)
    items=[]
    for q in tasks:
        if q["id"] in selections:
            code=selections[q["id"]]
            assert code.strip()
            row={k:q[k] for k in ("id","szablon","sygnatura","opis")}
            row["odpowiedz"]=chr(96)*3+"csharp\n"+code+"\n"+chr(96)*3
            items.append(row)
    assert len(items)==len(selections)
    return items


def verify_train(line,examples):
    root=DATA if line else BASE/"dane/e05"
    assert len({v["id"] for v in examples})==len(examples)
    assert len(examples)>= (90 if line else 16)
    assert len({dane_kod.skrot_zadania(v["sygnatura"],v["opis"]) for v in examples})==len(examples)
    dane_kod.kontrola_przecieku(examples,root/"test.skroty.txt",root/"test.szablony-nowe.txt")


def teachers(line,phase,sha):
    dest=out(line)
    answer_map=checked(line,phase,sha)
    pack={}
    for arm,part,r in runs(line,phase):
        prefix=dest/f"{arm}-{part}.scores.jsonl"
        tasks=source(line,part)
        inputs=answer_map[arm,part,r]
        if not prefix.exists():
            scores=evaluate(tasks,[inputs[k] for k in sorted(inputs)])
            store(prefix,to_json(score_rows(scores)))
        scores=rows(prefix)
        assert {(r["id"],r["proba"]) for r in scores}==set(inputs)
        selected={}
        for v in sorted(scores,key=lambda a:a["proba"]):
            if v["dobrze"]:
                t=inputs[v["id"],v["proba"]]["tekst"]
                selected.setdefault(v["id"],sprawdz.wytnij_kod(t))
        label="G1" if part=="A" else "U0" if arm=="M0" else "U1"
        pack[label]=make_training(tasks,selected)
        if part=="B" and arm=="G1":
            pack["W"]=make_training(tasks,{q["id"]:q["wzorzec_kod"] for q in tasks})
    if phase=="base" and line:
        pack["D"]=pack["G1"]+pack["U0"]
    for k,v in pack.items():
        verify_train(line,v)
        store(dest/f"{k}.train.jsonl",to_json(v))
    names=["G1"] if phase=="base" else ["U0","U1","D","W"]
    bundle(line,"first" if phase=="base" else "second",
           {f"{k}.train.jsonl":(dest/f"{k}.train.jsonl").read_text() for k in names})


def students(line,sha):
    dest=out(line)
    parts=checked(line,"exam",sha)
    tasks=source(line,"test")
    seq=[a for key in runs(line,"exam") for a in parts[key].values()]
    scores=evaluate(tasks,seq)
    assert len(scores)==len(tasks)*len(parts)
    assert {(v["arm"],v["rep"],v["id"]) for v in scores}=={
        (arm,rep,q["id"]) for arm,_,rep in runs(line,"exam") for q in tasks}
    store(dest/"exam-scores.jsonl",to_json(score_rows(scores)))
    # Never print scores before committing the final number of completed lines.
    print("verified row count",len(scores),flush=True)


def run(line,phase,sha):
    assert line==0 or line in corpus.LINES
    dest=out(line)
    start=time.monotonic()
    if phase=="questions":return prepare(line)
    flag=dest/f"{phase}.complete.json"
    if flag.exists():
        assert json.loads(flag.read_bytes())["artifact"]==sha
        if phase!="exam":
            k="first" if phase=="base" else "second"
            name=f"L{line}-{k}.tgz"
            print(digest(WORK/"rp10"/name)," "+name)
        print("checked prior completion",phase,line)
        return
    if phase=="exam":students(line,sha)
    else:teachers(line,phase,sha)
    store(flag,dict(seconds=time.monotonic()-start,artifact=sha))
    print("completed",phase,line,"sec",round(time.monotonic()-start,2),flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("line",type=int)
    ap.add_argument("phase",choices=("questions","base","mentor","exam"))
    ap.add_argument("sha",nargs="?")
    ap.add_argument("--workers",type=int,required=True)
    opt=ap.parse_args()
    corpus.initialize(opt.workers)
    run(opt.line,opt.phase,opt.sha)

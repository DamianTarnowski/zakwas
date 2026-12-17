"""RP10. Shared, fixed identities for sampling, grading and archives."""
import hashlib
import json
from pathlib import Path
import re
import tarfile
import gzip

TEACHERS={"base":[("M0","A"),("M0","B")],"mentor":[("G1","B")]}
ROUNDS=(1,2,3)
STUDENTS=("U0","U1","D")
SLOTS=64


def seed(line,part,key,attempt):
    content=f"zakwas-RP10/{line}/{part}/{key}/{attempt}".encode()
    return int.from_bytes(hashlib.sha256(content).digest()[:4],"little")%2147483647


def runs(line,phase):
    assert line==0 or line in range(11,21)
    assert not (phase=="mentor" and line==0)
    if phase=="base" and line==0:return [("M0","A",0)]
    if phase in TEACHERS:return [(a,p,0) for a,p in TEACHERS[phase]]
    assert phase=="exam"
    models=([("M0","test",0)] if line in (0,11) else [])+[("G1","test",0)]
    if line:
        models.append(("W","test",0))
        models+=[(v,"test",rep) for rep in ROUNDS for v in STUDENTS]
    return models


def tag(arm,rep):
    return arm+(f"r{rep}" if rep else "")


def file_digest(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()


def read_batch(path,line,phase):
    path=Path(path)
    assert path.is_file() and 0<path.stat().st_size<48_000_000
    with gzip.open(path,"rb") as file:
        raw=file.read(64_000_001)
    assert len(raw)<64_000_001
    payload=json.loads(raw)
    assert set(payload)=={"line","phase","stats","answers"}
    assert payload["line"]==line and payload["phase"]==phase
    expected=set(runs(line,phase))
    stats=payload["stats"]
    assert {(s["arm"],s["part"],s["rep"]) for s in stats}==expected and len(stats)==len(expected)
    index={}
    for v in payload["answers"]:
        assert set(v)=={"arm","part","rep","id","proba","seed","tekst","tokeny","uciete","input","prompt_hash"}
        key=(v["arm"],v["part"],v["rep"])
        assert key in expected and type(v["id"]) is str and len(v["id"])<=180
        assert type(v["tekst"]) is str and len(v["tekst"])<65536
        assert re.fullmatch(r"[a-f0-9]{64}",v["prompt_hash"])
        assert type(v["uciete"]) is bool and type(v["tokeny"]) is int and 0<v["tokeny"]<=320
        assert 1<v["input"]<1728
        j=v["proba"]
        assert type(j) is int and 0<=j<(1 if phase=="exam" else 4)
        assert v["seed"]==(0 if phase=="exam" else seed(line,v["part"],v["id"],j))
        part=index.setdefault(key,{})
        assert (v["id"],j) not in part
        part[v["id"],j]=v
    for s in stats:
        part=index[s["arm"],s["part"],s["rep"]]
        assert s["n"]==len(part) and s["slots"]==SLOTS and s["elapsed"]>0
        assert s["tokens"]==sum(v["tokeny"] for v in part.values())
        assert s["prompt_tokens"]==sum(v["input"] for v in part.values())
    return index,stats


def verify_bundle(path,line,name):
    allowed={"questions":{"A.jsonl","B.jsonl","test.jsonl","blocked.txt","reserved.txt"},
             "first":{"G1.train.jsonl"},
             "second":{"U0.train.jsonl","U1.train.jsonl","W.train.jsonl","D.train.jsonl"},
             "examquestions":{"test.jsonl"}}[name].copy()
    if line==0:
        if name=="questions":allowed.remove("B.jsonl")
    elif name=="questions":allowed.remove("test.jsonl")
    manifest=name+".sha256"
    root=f"rp10/L{line}/input/"
    seen={}
    listed=None
    with tarfile.open(path,"r:gz") as tar:
        for member in tar:
            assert member.isfile() and not member.issparse() and 0<=member.size<=8_000_000
            f=member.name
            assert f.startswith(root) and f[len(root):] in allowed|{manifest}
            raw=tar.extractfile(member).read()
            assert len(raw)==member.size
            if f==root+manifest:
                assert listed is None
                entries=raw.decode().splitlines()
                assert all(re.fullmatch(r"[a-f0-9]{64}  [A-Za-z0-9./_-]+",v) for v in entries)
                listed={v[66:]:v[:64] for v in entries}
                assert len(listed)==len(entries)
                continue
            assert f not in seen
            seen[f]=hashlib.sha256(raw).hexdigest()
            if f.endswith(".jsonl"):
                for row in map(json.loads,raw.splitlines()):
                    fields={"id","sygnatura","opis","szablon"}
                    if name in ("questions","examquestions"):fields.add("skrot")
                    else:fields.add("odpowiedz")
                    if f.endswith("/test.jsonl"):fields.add("part")
                    assert set(row)==fields
    assert listed==seen and set(seen)=={root+k for k in allowed}
    return seen

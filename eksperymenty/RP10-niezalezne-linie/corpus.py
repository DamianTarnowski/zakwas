"""RP10 on R620. Freeze the evaluation before making any of the new pools."""
import argparse
from collections import Counter
import csv
from contextlib import redirect_stdout
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace

BASE=Path("/mnt/ssd/zakwas")
DATA=BASE/"dane/rp10"
RESULT=BASE/"wyniki/RP10"
WORK=Path.cwd()
CODE=BASE/"kod"
sys.path.insert(0,str(CODE))
OWNER="codex-rp-20261217-17a4"
LINES=range(11,21)
SMALL=set("liczby-1-cyfry liczby-2-budowa liczby-3-pary-cyfr napisy-2-slowa-licz tablice-1-suma tablice-1-licz tablice-2-pary tablice-3-rekordy".split())


def digest(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()


assert digest(CODE/"zadania_kod.py")=="8fe5373756ef4c9a78d15c448c6bd60a0109e8240009e362bc937b3450b92070"
assert digest(CODE/"sprawdz.py")=="1cf79b60907718fafad7bb2eef1b4092510d19b86094660e08e7964e23f1d392"
assert digest(CODE/"dane_kod.py")=="a58cee318f7f8fe5fa8b8ff4b62cfa77ae58d0b80214ee4ef5fc253291caabb9"
import dane_kod
import sprawdz
import zadania_kod as generator


def initialize(workers):
    assert (WORK/".rp-owner").read_text().strip()==OWNER
    assert 1<=workers<=8 and "--unshare-all" in sprawdz.BWRAP and "--clearenv" in sprawdz.BWRAP
    call=getattr(sprawdz.uruchom,"original",sprawdz.uruchom)
    def bounded(jobs,robotnikow=None,limit=sprawdz.LIMIT_S):
        return call(jobs,robotnikow=workers,limit=limit)
    bounded.original=call
    sprawdz.uruchom=bounded
    for where in (DATA,RESULT,WORK/"rp10"):
        assert not where.is_symlink() and where.resolve()==where
        if not where.exists():
            where.mkdir(mode=0o700)
            (where/".owner").write_text(OWNER+"\n")
        assert (where/".owner").read_text().strip()==OWNER


def store(path,value):
    raw=(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,sort_keys=True,indent=1)+"\n").encode()
    if path.exists():
        assert path.read_bytes()==raw, str(path)
        return
    with path.with_suffix(path.suffix+".partial").open("xb") as file:file.write(raw)
    path.with_suffix(path.suffix+".partial").replace(path)


def rows(path):
    return [json.loads(v) for v in path.read_bytes().splitlines()]


def hx(seq):
    h={generator.skrot_zadania(v["sygnatura"],v["opis"]) for v in seq}
    assert h=={v["skrot"] for v in seq} and len(h)==len(seq)
    return h


def previous():
    tests=set()
    pools=set()
    large=set()
    files={}
    for f in sorted((BASE/"dane").glob("**/*.wzorce.jsonl")):
        if DATA in f.parents:continue
        parent=f.parent
        if parent.name not in ("e02","e03","e03a","e04","e05","dane"):continue
        if parent.name in ("e03","e03a","e04","e05"):
            expected={s.split("  ",1)[1]:s[:64] for s in (parent/"sumy.txt").read_text().splitlines() if s[64:66]=="  "}
            assert digest(f)==expected[f.name]
        files[f.relative_to(BASE).as_posix()]=digest(f)
        for v in rows(f):
            k=v["skrot"]
            if "sygnatura" in v:assert k==generator.skrot_zadania(v["sygnatura"],v["opis"])
            if "test-" in f.name or "ocena" in f.name or "kal2-nowe" in f.name:
                tests.add(k)
            else:
                pools.add(k)
                if v.get("szablon") not in SMALL:large.add(k)
    assert len(tests)>=1080 and len(pools)>=4050
    return tests,pools,large,files


def validate(seq,n,names):
    ids,h={v["id"] for v in seq},hx(seq)
    assert len(ids)==len(seq)==9*n
    freq=Counter((v["rodzina"],v["poziom"]) for v in seq)
    assert len(freq)==9 and set(freq.values())=={n}
    assert len({v["szablon"] for v in seq})==names
    assert all(len(v["wejscia"])==len(v["oczekiwane"])==12 for v in seq)
    return h


def choose(prefix,seed,part,n,excluded):
    expected=9 if part=="test-nowe" else 27
    dest=DATA/f"{prefix}.wzorce.jsonl"
    public=DATA/f"{prefix}.zadania.jsonl"
    if dest.exists():
        selected=rows(dest)
        if len(selected)!=9*n or hx(selected)&excluded:raise LookupError(prefix)
        hh=validate(selected,n,expected)
        assert hx(rows(public))==hh
        return selected
    tmp=WORK/"rp10"
    for count in (2*n, n+n//2,n,3*n,4*n):
        try:
            draft=generator.generuj(seed,count,part,excluded)
        except RuntimeError as err:
            if "za mało różnych" not in str(err):raise
            print("exhausted candidates",prefix,count,flush=True)
            continue
        path=tmp/f"{prefix}.source.jsonl"
        full=tmp/f"{prefix}.verified.jsonl"
        simple=tmp/f"{prefix}.clean.jsonl"
        sprawdz.zapisz(draft,path)
        try:
            sprawdz.wzorce(SimpleNamespace(zadania=path,na_komorke=n,out=full,dla_maca=simple))
        except SystemExit as err:
            if "za mało dobrych zadań" not in str(err):raise
            print("too few valid references",prefix,count,flush=True)
            continue
        finally:
            path.unlink(missing_ok=True)
        seq=rows(full)
        assert not validate(seq,n,expected)&excluded and hx(rows(simple))==hx(seq)
        store(public,simple.read_text())
        store(dest,full.read_text())
        full.unlink()
        simple.unlink()
        return seq
    raise LookupError(prefix)


def freeze():
    if (DATA/"frozen.json").is_file():return frozen()
    assert not list(DATA.glob("L*.zadania.jsonl"))
    tests,pools,large,files=previous()
    meta={"prior":files}
    selected=[]
    for part,seed in [("test-znane",107001),("test-nowe",107002)]:
        done=False
        for n in ([40] if part=="test-znane" else [40,20]):
            for relaxed in (False,True):
                forbidden=tests|(large if relaxed else pools)|hx(selected)
                try:seq=choose(part,seed,part,n,forbidden)
                except LookupError:continue
                shared=[r for r in seq if r["skrot"] in pools]
                assert all(r["szablon"] in SMALL for r in shared)
                assert not hx(seq)&tests
                meta[part]=dict(n=len(seq),seed=seed,shared=len(shared),relaxed=relaxed,
                        shared_by_template=dict(Counter(r["szablon"] for r in shared)))
                selected+=seq
                done=True
                break
            if done:break
        assert done,part
    assert not hx(selected)&tests
    store(DATA/"test.skroty.txt","".join(k+"\n" for k in sorted(hx(selected))))
    reserved=sorted({v["szablon"] for v in rows(DATA/"test-nowe.zadania.jsonl")})
    assert len(reserved)==9
    store(DATA/"test.szablony-nowe.txt","".join(k+"\n" for k in reserved))
    meta["sha256"]={f.name:digest(f) for f in sorted(DATA.glob("test*"))}
    assert len(meta["sha256"])==6
    store(DATA/"frozen.json",meta)
    print("test frozen",meta["test-znane"],meta["test-nowe"],flush=True)
    return frozen()


def frozen():
    meta=json.loads((DATA/"frozen.json").read_bytes())
    for name,value in meta["sha256"].items():assert digest(DATA/name)==value
    test=set((DATA/"test.skroty.txt").read_text().splitlines())
    assert len(test)==meta["test-znane"]["n"]+meta["test-nowe"]["n"]
    return test


def pool(line):
    assert line in LINES
    start=time.monotonic()
    test=frozen()
    h=set(test)
    known={}
    for letter,first in zip("ABC","789"):
        name=f"L{line}-{letter}"
        seq=choose(name,int(f"{first}{line}01"),"trening",50,h)
        hashes=hx(seq)
        assert not hashes&h
        h.update(hashes)
        dane_kod.kontrola_przecieku(seq,DATA/"test.skroty.txt",DATA/"test.szablony-nowe.txt")
        for f in (DATA/f"{name}.wzorce.jsonl",DATA/f"{name}.zadania.jsonl"):known[f.name]=digest(f)
    assert len(h)==len(test)+1350
    store(DATA/f"L{line}.json",known)
    print("prepared",line,"A B C, sec",round(time.monotonic()-start,2),flush=True)


def overlaps():
    test=frozen()
    allsets={}
    for line in LINES:
        info=json.loads((DATA/f"L{line}.json").read_bytes())
        assert all(digest(DATA/k)==v for k,v in info.items())
        sets=[hx(rows(DATA/f"L{line}-{x}.zadania.jsonl")) for x in "ABC"]
        assert len(set.union(*sets))==1350 and not set.union(*sets)&test
        assert len({v["id"] for x in "ABC" for v in rows(DATA/f"L{line}-{x}.zadania.jsonl")})==1350
        allsets[line]=(set.union(*sets[:2]),set.union(*sets))
    report=["left,right,shared_AB,pct_AB,shared_ABC,pct_ABC"]
    for a,b in combinations(LINES,2):
        n,m=[len(x&y) for x,y in zip(allsets[a],allsets[b])]
        report.append(f"{a},{b},{n},{100*n/900:.6f},{m},{100*m/1350:.6f}")
    assert len(report)==46
    store(DATA/"overlap.csv","\n".join(report)+"\n")
    print("verified overlaps",len(report)-1,flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("action",choices=("freeze","pool","overlap"))
    ap.add_argument("lines",nargs="*",type=int)
    ap.add_argument("--workers",type=int,required=True)
    opt=ap.parse_args()
    initialize(opt.workers)
    if opt.action=="freeze":freeze()
    if opt.action=="pool":
        for z in opt.lines:pool(z)
    if opt.action=="overlap":overlaps()

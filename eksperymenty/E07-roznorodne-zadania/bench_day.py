"""R620 only. Pin the four task sources. Never run model output outside project sandboxes."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import sys
import time

from schema_day import (OWNER, TMP, DATA, ROOT, CANDIDATES, PUBLIC, load, rows,
                        signature, digest, sha, verify_public, dump, store, OUT)

CODE = ROOT / "kod"
RP = ROOT / "wyniki/RP10"
PR = ROOT / "dane/rp10"
SEVEN = ROOT / "wyniki/E07"
NINE = ROOT / "wyniki/E09"
EIGHT = ROOT / "wyniki/E08"
assert Path.cwd() == TMP and Path(".rp-owner").read_text().strip() == OWNER
assert os.geteuid() and os.nice(0) >= 15
assert sha(CODE/"sprawdz.py") == "1cf79b60907718fafad7bb2eef1b4092510d19b86094660e08e7964e23f1d392"
assert sha(CODE/"e07_sedzia.py") == "6035a5c344f89297b29a94518faa8f3f46020ec2250dfd80b3325660f20acfc4"
assert sha(DATA/"kandydaci.jsonl") == CANDIDATES
os.environ["E07_BIN"] = str(CODE / "sprawdzacz-bin-e07")
os.environ["E07_KOD"] = str(CODE)
sys.path.insert(0,str(CODE))
import sprawdz
OLD = sprawdz.BIN
import e07_sedzia as ace
NEW = sprawdz.BIN
import confirm
assert NEW == os.environ["E07_BIN"] and NEW != OLD
assert sha(Path(NEW)/"Sprawdzacz.dll")=="c04332f052d4df08ae47d1d28b0765e128d78eeca5f6d21573c9c8a79983ed27"
assert sha(Path(OLD)/"Sprawdzacz.dll")=="b7d8a482eac95df4353e143093385a1756e9f0e478d009b7db337fb97cb15fe3"
assert sha(RP/"sumy.txt")=="8f0495ebe5b81a8607f2737946cb42f0a1f025275e0619583b6404dfe5a052b0"
assert sha(PR/"test-nowe.wzorce.jsonl")=="19ab44ca682487d981048f03b77d8f23ae1515883ecfa1705892b039e7a845a9"
assert sha(PR/"test-znane.wzorce.jsonl")=="3dc7fcefb90970308560229e6df0c98bef69bad8866fa2062efd394bb584be6c"
assert "--clearenv" in sprawdz.BWRAP and "--unshare-all" in sprawdz.BWRAP

@contextmanager
def locked(lane):
    with open(lane + ".lock","a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def external_sets():
    sources = {}
    checks = {}
    import structural
    invalid = set(load("invalid.json"))
    assert sha("invalid.json") == "0838ec5de88975be2255bf9afe27f163ae496c2ef33bf3320c0eac01393f5bda"
    assert len(invalid) == 26
    for part,mode,prefix in [("HE","named",""),("MBPP","mbpp","mbpp-")]:
        qs = load(prefix+"questions.json")
        raw = load(prefix+"checks.json")
        corrected = structural.transform(qs,raw,mode)
        assert len(raw) == len(qs) == (158 if part == "HE" else 386)
        for q,c in zip(qs,raw,strict=True):
            i = q["id"]
            assert i == c["id"] and i not in sources
            if part == "MBPP" and i in invalid:
                continue
            sources[i] = (q,part)
            checks[i] = corrected.get(i,c)
    assert len(sources) == len(checks) == 518
    return sources, checks


def plain(q):
    item = {k:q[k] for k in ("id","sygnatura","opis")}
    item["skrot"] = signature(item)
    assert set(item) == PUBLIC and item["skrot"] == q.get("skrot",item["skrot"])
    return item


def ten_test():
    return {p:rows(PR / f"test-{name}.wzorce.jsonl") for p,name in (("known","znane"),("new","nowe"))}


def questions():
    sources, _ = external_sets()
    out = {"all":[plain(q) for q in rows(DATA/"kandydaci.jsonl")]}
    for part in ("HE","MBPP"):
        out[part] = [plain(dict(id=i,sygnatura=q["signature"],opis=q["text"]))
                     for i,(q,p) in sources.items() if p == part]
    out.update({p:[plain(q) for q in items] for p,items in ten_test().items()})
    verify_public(out)
    return out


def rp_rows(line, name):
    rel = f"L{line}/{name}.jsonl"
    expected = {s[66:]:s[:64] for s in (RP/"sumy.txt").read_text().splitlines()}
    assert sha(RP/rel) == expected[rel]
    return rows(RP/rel)


def install_sources():
    # Stand.setup creates only local judge files and public benchmark fixtures on R620.
    import stand
    for part in ("named","solve","detail"):
        Path(part).mkdir(exist_ok=True)
    stand.setup()
    assert sha("local_judge.py") == "119bc47fae17eab3eed478680db178faa4ff4bab11c25ea52b21f031e1938849"
    assert sha("mbpp-questions.json") == "f09e36ff396a45751bca135c49e92b96c7781b2332538e465c29f4c4fb575005"
    assert sha("mbpp-checks.json") == "d98102f1c761f0cfe7a53077711dde2500e7de078cddd4f957c9312dc797a7aa"
    assert sha(RP/"werdykty.csv") == "bf3fc6c28a6e84d3fb9f2a6631b85105cc4063852fe79e83e61803de62f93ae4"
    totals = {}
    for q in rows(DATA/"kandydaci.jsonl"):
        typ = q["zwraca"]
        assert len(q["wejscia"])==len(q["oczekiwane"])>=8
        for expected in q["oczekiwane"]:
            assert not isinstance(expected,dict)
            serialized = expected if typ=="string" else dump(expected)
            assert ace.zgodny("="+serialized,expected,typ)
            totals[typ] = totals.get(typ,0)+1
    assert len(totals)==12
    print("verified comparator round trips",len(totals),sum(totals.values()),flush=True)
    out = questions()
    store(OUT/"public.json.gz",out)
    print("verified public fields", {k:len(v) for k,v in out.items()}, sha(OUT/"public.json.gz"))


def initial():
    for path in (SEVEN,NINE,EIGHT):
        assert not path.is_symlink() and path.resolve() == path
        if not path.exists():
            path.mkdir(mode=0o700)
            store(path/".owner",OWNER+"\n")
        assert (path/".owner").read_text().strip() == OWNER
    assert DATA.resolve() == DATA
    for path in (SEVEN,NINE,EIGHT,DATA):
        assert not (path/"sumy.txt").exists()
    assert sha(OUT/"public.json.gz") == (TMP/"public.sha").read_text().strip()


def switch(binary):
    old = sprawdz.BIN
    sprawdz.BWRAP[sprawdz.BWRAP.index(old)] = binary
    sprawdz.BIN = binary


def internal(data, answers, ace_mode, workers):
    assert 1 <= workers <= 8
    if not answers:
        return []
    switch(NEW if ace_mode else OLD)
    call = sprawdz.uruchom
    def bounded(jobs,robotnikow=None,limit=sprawdz.LIMIT_S):
        result = call(jobs,robotnikow=workers,limit=limit)
        assert len(result)==len(jobs)
        for job in jobs:
            w = result[job["klucz"]]
            assert w["klucz"]==job["klucz"]
            if w["werdykt"]=="ok":
                assert len(w["wyniki"])==len(job["wejscia"])>0
        return result
    try:
        sprawdz.uruchom = bounded
        if ace_mode:
            scores = ace.ocen(data,answers,workers)
            values = [v|dict(dobrze=d,kategoria=k,szczegol=s) for v,(d,k,s) in zip(answers,scores,strict=True)]
        else:
            values = sprawdz.ocen_odpowiedzi(data,[dict(v) for v in answers])
        assert all(v["kategoria"] in ("dobrze","kompilacja","niedozwolone","sygnatura","wyjatek",
                                     "zly-wynik","awaria","czas") for v in values)
        confirm.check(sprawdz,data,values,TMP/"worker-review.jsonl")
    finally:
        sprawdz.uruchom = call
    assert len(values) == len(answers)
    assert all(v["dobrze"] == (v["kategoria"] == "dobrze") for v in values)
    return [(v["dobrze"],v["kategoria"]) for v in values]


def external(answers,workers,record):
    assert 1 <= workers <= 4
    if not answers:
        return {}
    import compiler, structural, local_judge
    compiler.enable()
    structural.activate()
    q, checks = external_sets()
    def one(row):
        assert q[row["id"]][1] == row["part"]
        usings,body = local_judge.extract(row["tekst"])
        verdict,detail = local_judge.evaluate(checks[row["id"]],body,usings)
        assert verdict in ("pass","wrong","exception","timeout","runtime","compile","empty","excluded")
        return (verdict == "pass", verdict, detail)
    start = time.monotonic()
    try:
        with ThreadPoolExecutor(workers) as pool:
            jobs = {pool.submit(one,row):k for k,row in answers.items()}
            for j,f in enumerate(as_completed(jobs),1):
                d,c,s = f.result()
                record(jobs[f],(d,c),s)
                if j % 250 == 0:
                    print("external",j,len(jobs),round(time.monotonic()-start,1),flush=True)
    finally:
        compiler.close()


def judge(answers, lane, workers):
    # Caller holds an exclusive lane lock. Only byte-identical questions and answers share a result.
    assert lane in ("ext","int")
    cache = TMP / (lane+"-verdicts.jsonl")
    loaded = {}
    if cache.exists():
        for key,d,c,s in rows(cache):
            assert key not in loaded and type(d) is bool
            loaded[key] = (d,c)
    keep = []
    missing = {}
    for row in answers:
        assert (row["part"] in ("HE","MBPP")) == (lane == "ext")
        mode = row["part"] if lane == "ext" else "RP10" if row["part"] in ("known","new") else "ACE"
        key = digest(dump([mode,row["id"],row["tekst"]]))
        keep.append(key)
        if key not in loaded:
            missing.setdefault(key,row)
    start = time.monotonic()
    with cache.open("a",encoding="utf-8") as file:
        def record(key,value,detail=""):
            assert key not in loaded
            file.write(dump([key,*value,detail])+"\n")
            file.flush()
            loaded[key] = value
        if lane == "ext":
            external(missing,workers,record)
        else:
            for ace_mode in (True,False):
                keys = [k for k,v in missing.items() if (v["part"] not in ("known","new")) == ace_mode]
                if not keys:
                    continue
                tasks = rows(DATA/"kandydaci.jsonl") if ace_mode else sum(ten_test().values(),[])
                by_id = {q["id"]:q for q in tasks}
                assert len(by_id) == len(tasks)
                for pos in range(0,len(keys),1000):
                    group = keys[pos:pos+1000]
                    vals = internal(by_id,[missing[k] for k in group],ace_mode,workers)
                    for key,v in zip(group,vals,strict=True):
                        record(key,v)
                    print("internal",min(len(keys),pos+1000),len(keys),round(time.monotonic()-start,1),flush=True)
    return [loaded[k] for k in keep],len(missing)


def smoke():
    install_sources()
    import compiler, local_judge, structural
    compiler.enable()
    structural.activate()
    try:
        q, checks = external_sets()
        structural.probes()
        local_judge.validate([v[0] for v in q.values()],checks,4)
    finally:
        compiler.close()
    # Actual historical programs, checked with their original task set, no new model calls.
    known = {q["id"]:q for q in sum(ten_test().values(),[])}
    answers = rp_rows(11,"U0r1-test.answers")[:80]
    scores = {q["id"]:q for q in rp_rows(11,"exam-scores") if q["arm"]=="U0" and q["rep"]==1}
    expected = [(scores[v["id"]]["dobrze"],scores[v["id"]]["kategoria"]) for v in answers]
    assert internal(known,answers,False,4) == expected
    converted = {}
    for v in answers:
        q = known[v["id"]]
        expected_values = []
        for value in q["oczekiwane"]:
            assert value[0] == "="
            expected_values.append(value[1:] if q["zwraca"]=="string" else json.loads(value[1:]))
        converted[v["id"]] = q | dict(oczekiwane=expected_values)
    assert internal(converted,answers,True,4) == expected
    store("public.sha",sha(OUT/"public.json.gz")+"\n")
    print("judge smoke passed with",len(answers),"real earlier answers and both binaries",flush=True)


if __name__ == "__main__":
    with locked("int"), locked("ext"):
        smoke()

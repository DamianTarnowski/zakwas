"""Fixed schemas for E07/E09/E08. No test cases in the GPU interchange."""
import gzip
import hashlib
import json
from pathlib import Path
import re

OWNER = "codex-e07-20261217-bc92"
ROOT = Path("/mnt/ssd/zakwas")
TMP = ROOT / "tmp" / OWNER
DATA = ROOT / "dane/e07"
IN = Path("incoming")
OUT = Path("outgoing")
REP = (1, 2, 3)
PUBLIC = {"id", "sygnatura", "opis", "skrot"}
SLOTS = 64
BASE_SHA = "17b2978e53a9f11abe3a53d3a30fc9ff56cfb8e8cb2f37589c0afaf352cc6c7c"
GATE_SHA = "c1e659736d89ac1065fb495330fb824d94001974a4bfa78e7270e43476a8d940"
CANDIDATES = "ba32dc6aa919cae4bdce18351dcd3db7a11c80509922890d7cab7199670cbfa5"
HOLDOUT = ("HE", "MBPP", "R", "known", "new")
SIZES = dict(HE=158, MBPP=360, R=500, known=360, new=180)
SORT = re.compile(r"\b(?:Sort|OrderBy|OrderByDescending|Order|OrderDescending)\s*\(")


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def signature(q):
    return digest(q["sygnatura"] + "\n" + q["opis"])


def load(path):
    path = Path(path)
    if path.suffix == ".gz":
        with gzip.open(path, "rb") as f:
            raw = f.read(72_000_001)
        assert len(raw) <= 72_000_000
    else:
        raw = path.read_bytes()
    return json.loads(raw)


def rows(path):
    with Path(path).open("rb") as f:
        return [json.loads(line) for line in f]


def dump(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def store(path, value):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    if isinstance(value, bytes):
        data = value
    else:
        data = (value if isinstance(value, str) else dump(value) + "\n").encode()
    if path.suffix == ".gz":
        data = gzip.compress(data, compresslevel=2, mtime=0)
    if path.exists():
        assert path.read_bytes() == data, f"saved data differ: {path.name}"
        return
    other = path.with_suffix(path.suffix + ".part")
    other.write_bytes(data)
    other.replace(path)


def save_rows(path, data):
    store(path, "".join(dump(q) + "\n" for q in data))


def split(job):
    kind, index = re.fullmatch(r"([a-z]+)([0-9]{1,2})", job).groups()
    line = int(index)
    valid = dict(gate=range(1,11), redo=range(1,11), level=range(1,3), zero=[0],
                 old=range(11,21), wide=range(11,21), base=range(21,31), mentor=range(21,31),
                 test=range(21,31), mix=range(11,21), four=range(21,31), eight=[0])
    assert line in valid[kind] and job == f"{kind}{line}"
    return kind, line


def tag(arm, r):
    return arm + (f"r{r}" if r else "")


def name(arm, r, line):
    return arm if arm in ("M0", "Q14") else tag(arm, r) + f"-z{line}"


def roster(job):
    kind, z = split(job)
    ext = ("HE", "MBPP")
    full = ext + ("R",)
    prev = ("known", "new")
    if kind in ("gate", "redo"):
        return [("Q14", 0, ("gate",))]
    if kind == "level":
        return [("M0", 0, ("level",))]
    if kind == "zero":
        return [("M0", 0, full)]
    if kind == "base":
        return [("M0", 0, ("A","B"))]
    if kind == "mentor":
        return [("G1", 0, ("B",))]
    if kind == "old":
        return [(a,r,ext) for r in REP for a in ("U0","D","U1")]
    if kind == "wide":
        return [(a,r,("R",)) for r in REP for a in ("U0","D")]
    if kind == "test":
        return [("G1",0,full),("W",0,full)] + [
            (a,r,full + (prev if a != "D" else ())) for r in REP for a in ("U0","U1","D")]
    if kind == "mix":
        return [(a,r,ext+prev) for r in REP for a in ("M","K")]
    if kind == "four":
        return [("X4",4,full)]
    assert kind == "eight"
    return [("X8",r,full) for r in REP]


def seed(job, part, key, j):
    kind, z = split(job)
    if kind not in ("base","mentor","redo"):
        return 0
    content = f"zakwas-E07/{z}/{part}/{key}/{j}".encode()
    return int.from_bytes(hashlib.sha256(content).digest()[:4],"little") % 2147483647


def train_seed(arm, z, rep):
    if arm == "X8":
        return rep
    return z if rep == 0 else z * 100 + rep


def attempts(job):
    kind = split(job)[0]
    return range(4) if kind in ("base","mentor") else [1] if kind == "redo" else [0]


def verify_public(groups):
    assert set(groups) == {"all","HE","MBPP","known","new"}
    pool = {}
    seen = set()
    for part,items in groups.items():
        assert len(items) == (4970 if part == "all" else SIZES[part])
        for q in items:
            assert set(q) == PUBLIC and all(type(x) is str and x for x in q.values())
            assert q["id"] not in pool and q["skrot"] == signature(q)
            assert q["skrot"] not in seen and len(q["opis"]) < 5000
            assert not any(token in q["opis"] for token in ("<|im_start|>","<|im_end|>","<|endoftext|>"))
            seen.add(q["skrot"])
            pool[q["id"]] = q
    return pool


def verify_input(key, data):
    if key == "public":
        verify_public(data)
    elif key == "frozen":
        assert set(data) == {"R","pools","blocked"}
        assert len(data["R"]) == 500 == len(set(data["R"]))
        assert len(data["blocked"]) == len(set(data["blocked"])) == 1558 and all(re.fullmatch("[0-9a-f]{64}",v) for v in data["blocked"])
        assert set(data["pools"]) == {str(z) for z in range(21,31)}
        for v in data["pools"].values():
            assert set(v) == {"A","B"} and len(v["A"]) == len(v["B"]) in (350,450)
            assert len(set(v["A"] + v["B"] + data["R"])) == 2*len(v["B"])+500
            assert all(re.fullmatch("e07-[0-9]+",x) for x in v["A"]+v["B"]+data["R"])
    elif re.fullmatch("(?:redo|level)[0-9]{1,2}",key):
        assert len(set(data)) == len(data) <= 500
        assert all(re.fullmatch("e07-[0-9]+",x) for x in data)
    else:
        assert re.fullmatch("(?:first|second|mix|four|eight)[0-9]{1,2}",key)
        expected = {"first":{"G1"},"second":{"U0","U1","D","W"},"mix":{"core","M","K"},
                    "four":{"X4"},"eight":{"X8"}}[re.match("[a-z]+",key)[0]]
        assert set(data) == expected
        for items in data.values():
            assert 8 <= len(items) <= 5000
            assert len({q["id"] for q in items}) == len(items)
            for q in items:
                assert set(q) == PUBLIC | {"odpowiedz"}
                assert q["skrot"] == signature(q) and type(q["odpowiedz"]) is str and 0 < len(q["odpowiedz"]) < 65536
                assert not any(t in q[f] for f in ("sygnatura","opis","odpowiedz")
                               for t in ("<|im_start|>","<|im_end|>","<|endoftext|>"))
    return data


def tasks(job, public, frozen=None, selected=None):
    kind, z = split(job)
    if kind == "gate":
        return {"gate":public["all"][500*(z-1):500*z]}
    if kind in ("redo","level","base","mentor"):
        lookup = {q["id"]:q for q in public["all"]}
        if kind in ("redo","level"):
            return {"gate" if kind == "redo" else "level":[lookup[x] for x in selected]}
        pool = frozen["pools"][str(z)]
        return {p:[lookup[x] for x in pool[p]] for p in (("A","B") if kind == "base" else ("B",))}
    result = {k:v for k,v in public.items() if k != "all"}
    if any("R" in parts for a,r,parts in roster(job)):
        byid = {q["id"]:q for q in public["all"]}
        result["R"] = [byid[x] for x in frozen["R"]]
    return result


def verify_answers(job, obj, groups=None):
    assert set(obj) == {"job","answers","stats"} and obj["job"] == job
    by = {(a,r,p):{} for a,r,parts in roster(job) for p in parts}
    prompts = {}
    for v in obj["answers"]:
        assert set(v) == {"arm","rep","part","id","proba","seed","tekst","tokeny","input","prompt_hash","uciete"}
        p,k,j = v["part"],v["id"],v["proba"]
        assert type(k) is str and len(k)<200 and type(j) is int and j in attempts(job)
        assert v["seed"] == seed(job,p,k,j)
        assert 0 < v["tokeny"] <= 320 and 0 < v["input"] < 1728
        assert type(v["tekst"]) is str and len(v["tekst"]) < 65536 and type(v["uciete"]) is bool
        assert re.fullmatch("[0-9a-f]{64}",v["prompt_hash"])
        assert prompts.setdefault(k,v["prompt_hash"]) == v["prompt_hash"]
        bucket = by[v["arm"],v["rep"],p]
        assert (k,j) not in bucket
        bucket[k,j] = v
    assert len(obj["stats"]) == len(roster(job))
    for (a,r,parts),stat in zip(roster(job),obj["stats"],strict=True):
        assert (a,r) == (stat["arm"],stat["rep"]) and stat["slots"] == SLOTS
        partrows = [v for p in parts for v in by[a,r,p].values()]
        assert stat["n"] == len(partrows)
        assert stat["tokens"] == sum(v["tokeny"] for v in partrows)
        assert stat["prompt_tokens"] == sum(v["input"] for v in partrows)
        for p in parts:
            if groups is not None:
                assert set(by[a,r,p]) == {(v["id"],j) for v in groups[p] for j in attempts(job)}
            elif p in SIZES:
                assert len(by[a,r,p]) == SIZES[p]
    return by

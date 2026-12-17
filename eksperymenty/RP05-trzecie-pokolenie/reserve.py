"""R620. Freeze the held-out E04 questions and keep all reference solutions on the judge host."""
from pathlib import Path
import json
import hashlib

BASE=Path("/mnt/ssd/zakwas")
OUT=Path("candidates")
OUT.mkdir(exist_ok=True,mode=0o700)


def manifest(path):
    return {s[66:]:s[:64] for s in path.read_text().splitlines() if s[64:66]=="  "}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path,sha):
    assert digest(path)==sha
    rows=[json.loads(line) for line in path.read_bytes().splitlines()]
    assert len({r["id"] for r in rows})==len(rows)
    for row in rows:
        key=hashlib.sha256((row["sygnatura"]+"\n"+row["opis"]).encode()).hexdigest()
        assert row["skrot"]==key
    return rows


def main():
    old=BASE/"dane/e04"
    assert digest(old/"sumy.txt")=="4190d726c515bea2dd325d180c697e1ddaac04d4dccacb56b3072a8bd311c477"
    original=manifest(old/"sumy.txt")
    used=set()
    locked=manifest(Path("sumy.txt"))
    for rel,sha in locked.items():
        if rel.startswith("dane/e05/") and rel.endswith(".zadania.jsonl"):
            used.update(r["skrot"] for r in read(BASE/rel,sha))
    assert len(used)==3240
    chosen=[]
    tally=[]
    seen=set()
    for z,expected in [(4,379),(5,374),(6,387)]:
        rel=f"z{z-3}-pulaB.zadania.jsonl"
        full=f"z{z-3}-pulaB.wzorce.jsonl"
        questions=read(old/rel,original[rel])
        check={r["id"]:r for r in read(old/full,original[full])}
        assert len(questions)==len(check)==450
        subset=[r for r in questions if r["skrot"] not in used]
        assert len(subset)==expected and len({r["szablon"] for r in subset})==27
        for row in subset:
            assert row["skrot"] not in seen
            seen.add(row["skrot"])
            assert check[row["id"]]["skrot"]==row["skrot"]
            assert len(check[row["id"]]["wejscia"])==12
            chosen.append({k:row[k] for k in ("id","sygnatura","opis","szablon","skrot")}|{"z":z})
        tally.append((z,len(subset),original[rel],original[full]))
    assert len({q["id"] for q in chosen})==len(chosen)==len(seen)==1140 and not (used & seen)
    path=OUT/"pool-c.jsonl"
    content="".join(json.dumps(r,ensure_ascii=False)+"\n" for r in chosen)
    if path.exists():assert path.read_text()==content
    else:path.write_text(content)
    (OUT/"sources.json").write_text(json.dumps(tally)+"\n")
    print(digest(path)," pool-c.jsonl")


if __name__=="__main__":
    main()

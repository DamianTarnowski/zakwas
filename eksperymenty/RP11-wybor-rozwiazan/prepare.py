"""R620. Use only checked RP10 teacher responses and the existing, locked B tasks."""
from pathlib import Path
import gzip
import json
import hashlib
import sys
import time

sys.path.insert(0,str(Path.cwd()/"ten"))
import corpus
from corpus import BASE,DATA,RESULT,WORK,rows,store,digest,dane_kod,sprawdz

DATA11=BASE/"dane/rp11"
RESULT11=BASE/"wyniki/RP11"
CSV_SHA="bf3fc6c28a6e84d3fb9f2a6631b85105cc4063852fe79e83e61803de62f93ae4"
GROUPS=("N","O","L")
LINES=range(11,21)


def owner():
    assert (WORK/".rp-owner").read_text().strip()==corpus.OWNER
    assert digest(RESULT/"werdykty.csv")==CSV_SHA
    for where in (DATA11,RESULT11,WORK/"rp11"):
        assert not where.is_symlink() and where.resolve()==where
        if not where.exists():
            where.mkdir(mode=0o700)
            (where/".owner").write_text(corpus.OWNER+"\n")
        assert (where/".owner").read_text().strip()==corpus.OWNER


def manifest(root):
    return {s[66:]:s[:64] for s in (root/"sumy.txt").read_text().splitlines() if s[64:66]=="  "}


def lines_as_text(items):
    return "".join(json.dumps(v,ensure_ascii=False)+"\n" for v in items)


def build():
    owner()
    corpus.frozen()
    assert digest(RESULT/"sumy.txt")=="8f0495ebe5b81a8607f2737946cb42f0a1f025275e0619583b6404dfe5a052b0"
    assert digest(DATA/"sumy.txt")=="5b89401013abd6e61222ebb3ba9ce95345c4bb34d0a3da07f73578f0f5794dce"
    ref=manifest(DATA)
    scores_manifest=manifest(RESULT)
    out=WORK/"rp11/choices.jsonl.gz"
    counts={}
    with out.open("wb") as file,gzip.GzipFile(filename="",mode="wb",fileobj=file,mtime=0) as writer:
        for line in LINES:
            key=f"L{line}"
            name=key+"-B.zadania.jsonl"
            assert digest(DATA/name)==ref[name]
            tasks=rows(DATA/name)
            assert len(tasks)==450
            dane_kod.kontrola_przecieku(tasks,DATA/"test.skroty.txt",DATA/"test.szablony-nowe.txt")
            tables=[]
            for suffix in ("answers","scores"):
                rel=key+"/G1-B."+suffix+".jsonl"
                assert digest(RESULT/rel)==scores_manifest[rel]
                vals=rows(RESULT/rel)
                assert len(vals)==1800 and all(r["arm"]=="G1" and r["part"]=="B" for r in vals)
                table={(v["id"],v["proba"]):v for v in vals}
                assert set(table)=={(t["id"],j) for t in tasks for j in range(4)}
                tables.append(table)
            attempts,checks=tables
            eligible=[]
            for q in sorted(tasks,key=lambda v:v["id"]):
                candidates=[]
                for j in range(4):
                    k=q["id"],j
                    assert checks[k]["dobrze"]==(checks[k]["kategoria"]=="dobrze")
                    if not checks[k]["dobrze"]:continue
                    code=sprawdz.wytnij_kod(attempts[k]["tekst"])
                    assert code.strip()
                    candidates.append(dict(j=j,code=code))
                if len({v["code"] for v in candidates})>=2:
                    eligible.append(dict(line=line,id=q["id"],skrot=q["skrot"],options=candidates))
            count=len(eligible)
            assert count>=90, (line,count)
            payload=lines_as_text(eligible)
            store(DATA11/f"{key}-options.jsonl",payload)
            writer.write(payload.encode())
            counts[line]=dict(tasks=count,accepted=sum(len(v["options"]) for v in eligible),
                distinct=sum(len(set(s["code"] for s in v["options"])) for v in eligible))
            print("eligible",line,counts[line],flush=True)
    store(DATA11/"counts.json",counts)
    print(digest(out)," choices.jsonl.gz",flush=True)


if __name__=="__main__":
    build()

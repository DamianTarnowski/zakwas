"""RP07. Use the existing RP01 judge on the same host. Reuse identical inputs and outputs."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import hashlib
import gzip
import json
import time

from extra_data import arms
import score


def main(series,required,workers):
    assert Path(".rp-owner").is_file() and 1<=workers<=6
    assert hashlib.sha256(Path("score.py").read_bytes()).hexdigest()=="b529836f2d7f72bd7c3b56771754c3be676f68ed2413f67ec6c48ebe624b469f"
    assert hashlib.sha256(Path("local_judge.py").read_bytes()).hexdigest()=="119bc47fae17eab3eed478680db178faa4ff4bab11c25ea52b21f031e1938849"
    assert Path("exam2.code").read_text().strip()=="0"
    assert hashlib.sha256(Path("questions.json").read_bytes()).hexdigest()=="a9378321a13e50b41ef0807a5d503e3bad69dc581b73374a14cd82850bbea53b"
    assert hashlib.sha256(Path("checks.json").read_bytes()).hexdigest()=="cb293320321af1b58064b4aca71642a2129990d19b31b0bcfe0b2e8bf03f1f99"
    source=Path(f"external-{series}.jsonl.gz")
    assert hashlib.sha256(source.read_bytes()).hexdigest()==required
    questions={q["id"]:q for q in json.loads(Path("questions.json").read_bytes())}
    checks={c["id"]:c for c in json.loads(Path("checks.json").read_bytes())}
    assert set(questions)==set(checks) and len(questions)==158
    with gzip.open(source,"rt",encoding="utf-8") as file:
        data=[json.loads(line) for line in file]
    names=arms(series)
    assert len(data)==len(names)*158
    expected={(a,k) for k in questions for a in names}
    assert {(r["arm"],r["id"]) for r in data}==expected
    extra=Path("evidence/compiled-rp07.jsonl")
    prior={}
    for cache in [Path("evidence/compiled.jsonl"),extra]:
        if cache.exists():
            for record in cache.read_bytes().splitlines():
                v=json.loads(record)
                assert v["key"] not in prior
                prior[v["key"]]=v["outcome"]
    requested={}
    keys={}
    for r in data:
        ident=r["id"]
        key=score.key("named",ident,r["text"])
        keys[r["arm"],ident]=key
        if key not in prior:
            requested.setdefault(key,(questions[ident],checks[ident],r["text"]))
    start=time.monotonic()
    print(series,len(data),"answers,",len(requested),"new unique tests",flush=True)
    with extra.open("a") as out,ThreadPoolExecutor(max_workers=workers) as pool:
        future={pool.submit(score.one,*args):k for k,args in requested.items()}
        for count,f in enumerate(as_completed(future),1):
            k=future[f]
            result=f.result()
            assert result["id"]==requested[k][0]["id"]
            prior[k]=result
            out.write(json.dumps(dict(key=k,outcome=result))+"\n")
            out.flush()
            if count%100==0:print(count,"/",len(requested),round(time.monotonic()-start,1),"s",flush=True)
    rows=[]
    for (arm,k),key in sorted(keys.items()):
        assert prior[key]["id"]==k
        rows.append(prior[key]|dict(arm=arm))
    target=Path(f"evidence/transfer-{series}.jsonl")
    target.write_text("".join(json.dumps(row)+"\n" for row in rows))
    counts=Counter(r["verdict"] for r in rows)
    print("checked",len(rows),"timeouts",counts["timeout"],"runtime",counts["runtime"],flush=True)
    print(hashlib.sha256(target.read_bytes()).hexdigest()+"  "+target.name)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("series",choices=("rp03","rp05"))
    ap.add_argument("required")
    ap.add_argument("--workers",type=int,default=6)
    a=ap.parse_args()
    main(a.series,a.required,a.workers)

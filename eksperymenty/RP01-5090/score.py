"""Share only byte-identical evaluations of the same question and method name on R620."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor,as_completed
import hashlib
import json
from pathlib import Path
import re
import time
import local_judge as judge
from exam_data import CORE,MORE,lines


def key(kind,ident,text):
    return hashlib.sha256(json.dumps([kind,ident,text],ensure_ascii=True).encode()).hexdigest()


def one(q,check,text):
    usings,body=judge.extract(text)
    verdict,detail=judge.evaluate(check,body,usings)
    aux=None
    if verdict=="compile" and q["name"]!="Solve" and re.search(r"\bSolve\s*\(",body):
        renamed=re.sub(r"\bSolve(?=\s*\()",q["name"],body)
        aux=judge.evaluate(check,renamed,usings)[0]
    return dict(id=q["id"],verdict=verdict,detail=detail,rename=aux)


def main(mode,workers):
    assert Path("stand.code").read_text().strip()=="0"
    assert 1<=workers<=6
    cache=Path("evidence/compiled.jsonl")
    prev={}
    if cache.exists():
        for line in cache.read_text().splitlines():
            v=json.loads(line)
            assert v["key"] not in prev
            prev[v["key"]]=v["outcome"]
    requested={}
    groups={}
    for folder in ("named","solve","detail"):
        if mode=="more" and folder=="detail":continue
        kind="solve" if folder=="solve" else "named"
        root=Path(folder)
        qs=json.loads((root/"questions.json").read_text())
        checks={v["id"]:v for v in json.loads((root/"checks.json").read_text())}
        assert len(checks)==len(qs)==158
        for arm in (CORE if mode=="core" else MORE):
            items=lines(root/f"evidence/exam.{arm}.jsonl")
            assert set(items)==set(checks)
            output=root/f"evidence/judge.{arm}.jsonl"
            groups[output]=[]
            for q in qs:
                ident=q["id"]
                text=items[ident]["text"]
                k=key(kind,ident,text)
                groups[output].append(k)
                if k not in prev: requested.setdefault(k,(q,checks[ident],text))
    start=time.monotonic()
    print(mode,158*len(groups),"responses,",len(requested),"new unique tests",flush=True)
    total=Counter()
    with cache.open("a") as out,ThreadPoolExecutor(max_workers=workers) as pool:
        future={pool.submit(one,*args):k for k,args in requested.items()}
        for count,f in enumerate(as_completed(future),1):
            k=future[f]
            result=f.result()
            assert result["id"]==requested[k][0]["id"]
            prev[k]=result
            out.write(json.dumps(dict(key=k,outcome=result))+"\n")
            out.flush()
            if count%50==0:
                print(count,"/",len(requested),round(time.monotonic()-start,1),"sec",flush=True)
    for path,keys in groups.items():
        scores=[prev[k] for k in keys]
        assert len(set(v["id"] for v in scores))==len(scores)==158
        total.update(x["verdict"] for x in scores)
        data="".join(json.dumps(s)+"\n" for s in scores)
        if path.exists():assert data==path.read_text()
        else:path.write_text(data)
    print("completed",len(groups),"sets",round(time.monotonic()-start,1),"sec",
          "runtime errors",total["runtime"],"timeouts",total["timeout"],flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("mode",choices=("core","more"))
    ap.add_argument("workers",type=int)
    args=ap.parse_args()
    main(args.mode,args.workers)

"""Independent recount of the accepted tasks and the number of attempts for each teacher."""
import argparse
from collections import Counter
import json
from pathlib import Path

ARM={"C0":"M0","C1":"G1","C2":"U1","CD":"D","CB":"U0"}


def summarize(root,raw):
    previous=json.loads((root/"teachers.json").read_bytes())
    summary={}
    for arm,source in ARM.items():
        pools=[]
        for z,n in [(4,379),(5,374),(6,387)]:
            data=[r for r in map(json.loads,(root/f"z{z}-trials-graded.jsonl").read_bytes().splitlines()) if r["arm"]==arm]
            assert len(data)==4*n
            ids={r["id"] for r in data}
            assert len(ids)==n and {(r["id"],r["proba"]) for r in data}=={(k,j) for k in ids for j in range(4)}
            accepted={k:set() for k in ids}
            for r in data:
                assert r["dobrze"]==(r["kategoria"]=="dobrze")
                if r["dobrze"]:accepted[r["id"]].add(r["proba"])
            per_task=[sum(bool(p and min(p)<k) for p in accepted.values()) for k in (1,2,3,4)]
            passed=sum(len(p) for p in accepted.values())
            meta=json.loads((raw/f"z{z}-{source}.stat.json").read_bytes())
            assert meta["teacher"]==source and meta["n"]==4*n and meta["resumed"]==0
            assert meta["tokens"]==sum(v["tokeny"] for v in data)
            old=previous[str(z)][arm]
            assert old["passed_task"]==per_task[-1] and old["passed_attempt"]==passed
            assert old["statuses"]==dict(Counter(v["kategoria"] for v in data))
            pools.append(dict(z=z,n=n,passed=passed,at_k=per_task,tokens=meta["tokens"],prompt_tokens=meta["prompt_tokens"],
                seconds=meta["elapsed"],distinct=meta["distinct"],capped=meta["capped"],statuses=old["statuses"]))
        summary[arm]=dict(source=source,pools=pools,solved_at_k=[sum(counts) for counts in zip(*(p["at_k"] for p in pools))],
            totals={k:sum(p[k] for p in pools) for k in ("n","passed","tokens","prompt_tokens","seconds","distinct","capped")})
    return summary


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("folder",type=Path)
    ap.add_argument("raw",type=Path)
    opt=ap.parse_args()
    res=summarize(opt.folder,opt.raw)
    (opt.folder/"teacher-summary.json").write_text(json.dumps(res,indent=2)+"\n")
    for a,v in res.items():
        row=v["totals"]
        print(a,v["source"],v["solved_at_k"],row["passed"],round(100*row["passed"]/(4*row["n"]),3),
              "tokens",row["tokens"],"s",round(row["seconds"],1))

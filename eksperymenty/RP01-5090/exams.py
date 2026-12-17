"""RP01-X/N and RP01b. Evaluate paired differences using the frozen AZ01 implementation."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import statistics
import sys
import argparse

from exam_data import CORE,ALL,lines
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"AZ01-transfer-csharp"))
from report import compare


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summary(raw,judged,mode,keys,core_only):
    kind="solve" if mode=="solve" else "exam"
    source=raw/("detail/evidence" if mode=="detail" else "evidence")
    names=CORE if mode=="detail" or core_only else ALL
    scores={}
    stats={}
    prompt={}
    answers={}
    for arm in names:
        filename=source/f"{kind}.{arm}.jsonl"
        verdict=lines(judged/mode/"evidence"/f"judge.{arm}.jsonl")
        reply=lines(filename)
        meta=json.loads(filename.with_suffix(".stat.json").read_bytes())
        assert len(reply)==meta["n"]==158 and not meta["resumed"]
        assert set(reply)==set(verdict)==set(keys)
        assert all(v["prompt_hash"]==prompt.setdefault(k,v["prompt_hash"]) for k,v in reply.items())
        counts=Counter(r["verdict"] for r in verdict.values())
        assert not (set(counts)-{"pass","compile","wrong","timeout","runtime","exception","excluded","empty"})
        scores[arm]={k:verdict[k]["verdict"]=="pass" for k in keys}
        answers[arm]={k:reply[k]["text"].strip() for k in keys}
        stats[arm]=dict(passed=counts["pass"],pct=100*counts["pass"]/158,verdicts=dict(counts),
                        rename_only=sum(v["rename"]=="pass" for v in verdict.values()),
                        capped=meta["capped"],elapsed=meta["elapsed"],tokens=meta["n_generated"])
    groups={}
    for a in ("M0","3B","U0","U1","D","U1w","G1","UG"):
        group=[k for k in names if k==a or k.startswith(a+"-z")]
        if not group:continue
        vals=[stats[g]["pct"] for g in group]
        groups[a]=dict(names=group,counts=[stats[g]["passed"] for g in group],
            pct=statistics.mean(vals),sd=statistics.stdev(vals) if len(vals)==3 else None,
            compiles_failed=sum(stats[g]["verdicts"].get("compile",0) for g in group))
    def vector(a):
        vec=[scores[k] for k in groups[a]["names"]]
        return vec*3 if len(vec)==1 else vec
    paired={}
    result=None
    for a,b in [("U1","U0"),("U1","M0"),("U0","M0"),("U1","G1"),("U1","D"),("U1","3B"),("U1","U1w")]:
        if not (a in groups and b in groups):continue
        item,outcome=compare(vector(a),vector(b),keys)
        paired[a+"-"+b]=item
        if a=="U1" and b=="U0":result=outcome
    assert result
    return dict(groups=groups,arms=stats,deltas=paired,rule=result),scores,answers,prompt


def main(raw,judged,output,core_only):
    reference=raw.parent/"azure-reference/questions.json"
    assert sha(reference)=="a9378321a13e50b41ef0807a5d503e3bad69dc581b73374a14cd82850bbea53b"
    qs=json.loads(reference.read_bytes())
    keys=[q["id"] for q in qs]
    res={}
    ok={}
    text={}
    prompt={}
    for mode in ("named","solve","detail"):
        res[mode],ok[mode],text[mode],prompt[mode]=summary(raw,judged,mode,keys,core_only)
    assert prompt["named"]==prompt["detail"]
    assert {q["id"] for q in qs if q["name"]=="Solve"}=={k for k in keys if prompt["named"][k]==prompt["solve"][k]}
    for mode in ("solve","detail"):
        rows={}
        for arm in ok[mode]:
            a,b=ok[mode][arm],ok["named"][arm]
            same={k for k in keys if text[mode][arm][k]==text["named"][arm][k]}
            if mode=="detail":assert all(a[k]==b[k] for k in same)
            rows[arm]=dict(same=len(same),wins=sum(a[k] and not b[k] for k in keys),
                losses=sum(b[k] and not a[k] for k in keys),pp=100*(sum(a.values())-sum(b.values()))/158)
        res[mode]["changes"]=rows
        res[mode]["shift"]=res[mode]["deltas"]["U1-U0"]["avg"]-res["named"]["deltas"]["U1-U0"]["avg"]
    res["stable"]=res["detail"]["rule"]==res["named"]["rule"] and abs(res["detail"]["shift"])<1
    output.write_text(json.dumps(res,indent=2)+"\n")
    for mode in ("named","solve","detail"):
        print(mode,res[mode]["rule"],"U1-U0",res[mode]["deltas"]["U1-U0"],"shift",res[mode].get("shift",0))
        for name,val in res[mode]["groups"].items():
            print(name,val["counts"],round(val["pct"],3),"sd",round(val["sd"] or 0,3),"compile fail",val["compiles_failed"])
    print("stable",res["stable"])


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("raw",type=Path)
    ap.add_argument("judged",type=Path)
    ap.add_argument("output",type=Path)
    ap.add_argument("--core",action="store_true")
    opt=ap.parse_args()
    main(opt.raw,opt.judged,opt.output,opt.core)

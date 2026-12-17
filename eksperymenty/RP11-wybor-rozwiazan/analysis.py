"""RP11. Independent sample unit is the lineage. Never pool individual test items as replications."""
from pathlib import Path
import collections
import gzip
import json
import csv
import argparse
import statistics as st
import math
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"RP10-niezalezne-linie"))
from decide import decision

ARMS="NOL"


def scores(path):
    d=collections.defaultdict(dict)
    attrs={}
    with path.open(encoding="utf-8",newline="") as stream:
        for v in csv.DictReader(stream):
            k=int(v["linia"]),v["wariant"],int(v["powtorzenie"])
            item=v["id"]
            group=v["czesc"],v["szablon"]
            assert item not in d[k] and v["zaliczone"] in ("0","1") and attrs.setdefault(item,group)==group
            d[k][item]=int(v["zaliczone"])
    assert len(attrs)==540 and all(set(values)==set(attrs) for values in d.values())
    assert collections.Counter(p for p,t in attrs.values())=={"znane":360,"nowe":180}
    return d,attrs


def mean_scores(target,data,meta,labels):
    def one(name,r):
        return data[(0 if name=="M0" else target,name,r)]
    out={}
    for name in labels:
        rr=[0] if name in ("M0","W","G1") else [1,2,3]
        known=[100*sum(v for k,v in one(name,r).items() if meta[k][0]=="znane")/360 for r in rr]
        unseen=[100*sum(v for k,v in one(name,r).items() if meta[k][0]=="nowe")/180 for r in rr]
        vals=[(2*a+b)/3 for a,b in zip(known,unseen)]
        out[name]=dict(all=st.mean(vals),znane=st.mean(known),nowe=st.mean(unseen),by_run=vals)
    return out


def describe(rows):
    a=[r["length"] for r in rows]
    b=[r["nll"] for r in rows]
    return dict(n=len(a),length=st.mean(a),nll=st.mean(b),corr=st.correlation(a,b),
                token_sum=sum(a),prompt_sum=sum(r["prompt"] for r in rows))


def characteristics(root,lines):
    allopts,unique=[],[]
    per_line={}
    groups={a:[] for a in ARMS}
    for line in lines:
        with gzip.open(root/f"L{line}-picked.json.gz","rt",encoding="utf-8") as file:
            data=json.load(file)
        ranking=data["ranking"]
        common=tied=0
        singles={a:[] for a in ARMS}
        for v in ranking:
            candidates={q["j"]:q for q in v["options"]}
            assert v["picks"]["N"]==min(candidates,key=lambda j:(candidates[j]["nll"],j))
            assert v["picks"]["O"]==min(candidates,key=lambda j:(-candidates[j]["nll"],j))
            for a,j in v["picks"].items():
                groups[a].append(candidates[j])
                singles[a].append(candidates[j])
            common+=singles["N"][-1]["sha256"]==singles["L"][-1]["sha256"]
            tied+=singles["N"][-1]["nll"]==singles["O"][-1]["nll"]
            allopts.extend(v["options"])
            unique.extend({q["sha256"]:q for q in candidates.values()}.values())
        trained=json.loads((root/f"L{line}-training.json").read_bytes())["models"]
        assert len(trained)==9 and len(ranking)>=90
        desc={}
        for arm in ARMS:
            records=[trained[f"{arm}r{r}"] for r in (1,2,3)]
            desc[arm]=describe(singles[arm])|dict(
                final_loss=st.mean(v["loss"][-1] for v in records),
                last_12=st.mean(st.mean(v["loss"][-12:]) for v in records),
                input_tokens=records[0]["n_prompts"],response_tokens=records[0]["n_labels"],
                replaced=st.mean(v["replaced"] for v in records),seconds=sum(v["wall_training"] for v in records))
        assert len({(v["n_prompts"],v["n_labels"]) for v in trained.values()})==1
        per_line[line]=dict(arms=desc,tasks=len(ranking),n_l_same=common,n_o_ties=tied,
                        generated=sum(v["tokens"] for v in data["stats"]),generation_s=sum(v["elapsed"] for v in data["stats"]))
    summary={a:describe(group) for a,group in groups.items()}
    for a in ARMS:
        for metric in ("final_loss","last_12","input_tokens","response_tokens","replaced","seconds"):
            summary[a][metric]=st.mean(v["arms"][a][metric] for v in per_line.values())
    return dict(by_line=per_line,arms=summary,distinct=describe(unique),all_candidates=describe(allopts),
          n_l_same=sum(d["n_l_same"] for d in per_line.values()),n_o_ties=sum(d["n_o_ties"] for d in per_line.values()))


def analyze(root,last):
    lines=list(range(11,last+1))
    data,meta=scores(root/"werdykty.csv")
    base,check=scores(root.parent/"rp10/werdykty.csv")
    assert meta==check and 6<=len(lines)<=10
    assert set(data)=={(z,a,r) for z in lines for a in ARMS for r in (1,2,3)}
    report=characteristics(root,lines)
    stats={l:mean_scores(l,data,meta,ARMS)|mean_scores(l,base,meta,["M0","U1","W"]) for l in lines}
    report["levels"]={a:{part:st.mean(s[a][part] for s in stats.values()) for part in ("all","znane","nowe")}
                      for a in [*ARMS,"M0","U1","W"]}
    report["scores"]=stats
    report["comparisons"]={}
    for right,part in (("O","all"),("O","nowe"),("O","znane"),("L","all")):
        report["comparisons"][f"N-{right}:{part}"]=decision([s["N"][part]-s[right][part] for s in stats.values()])
    return report


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("folder",type=Path)
    ap.add_argument("last",type=int)
    args=ap.parse_args()
    res=analyze(args.folder,args.last)
    (args.folder/"wynik.json").write_text(json.dumps(res,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("counts",[v["tasks"] for v in res["by_line"].values()])
    for k in ("distinct","all_candidates","n_l_same","n_o_ties"):print(k,res[k])
    for k,v in res["levels"].items():print(k,*[round(x,4) for x in v.values()])
    for k,v in res["comparisons"].items():print(k,v)

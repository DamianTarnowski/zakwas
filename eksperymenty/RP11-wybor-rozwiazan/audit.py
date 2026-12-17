"""RP11. Controller-only cross-checks of picks, exposure frequencies and trial identity."""
from pathlib import Path
import argparse
from collections import Counter
import csv
import gzip
import json
import random
import statistics as st
import hashlib
import tarfile


def digest(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()


def check(root,last):
    with gzip.open(root/"choices.jsonl.gz","rt",encoding="utf-8") as file:
        entries=[json.loads(line) for line in file]
    stages=json.loads((root/"stages.json").read_bytes())
    summary={}
    sample={}
    for line in range(11,last+1):
        packed=root/f"L{line}-picked.json.gz"
        archive=root/f"L{line}-selected.tar"
        train=json.loads((root/f"L{line}-training.json").read_bytes())
        assert digest(packed)==stages[str(line)]["grading"]["input"]
        assert digest(archive)==train["archive"]
        with gzip.open(packed,"rt",encoding="utf-8") as f:data=json.load(f)
        assert data["stats"]==stages[str(line)]["generation"]
        raw=[v for v in entries if v["line"]==line]
        ids=[a["id"] for a in raw]
        assert len(set(ids))==len(raw)==len(data["ranking"])>=90
        assert ids==sorted(ids)
        rng=random.Random(line)
        for q,record in zip(raw,data["ranking"],strict=True):
            assert q["id"]==record["id"]
            items=record["options"]
            same={}
            for v,w in zip(q["options"],items,strict=True):
                assert v["j"]==w["j"] and hashlib.sha256(v["code"].encode()).hexdigest()==w["sha256"]
                props=(w["nll"],w["length"],w["prompt"])
                assert props==same.setdefault(w["sha256"],props) and w["length"]+w["prompt"]<=1024
            assert len(same)>=2
            minimum=min(v["nll"] for v in items)
            maximum=max(v["nll"] for v in items)
            pick={"N":min(v["j"] for v in items if v["nll"]==minimum),
                  "O":min(v["j"] for v in items if v["nll"]==maximum),
                  "L":items[rng.randrange(len(items))]["j"]}
            assert pick==record["picks"]
        with tarfile.open(archive,mode="r:") as t:
            for rep in (1,2,3):
                file=t.extractfile(f"evidence/schedule-{rep}.json").read()
                plan=json.loads(file)
                assert plan["seed"]==line*100+rep
                for a,g in plan["groups"].items():
                    tag=f"{a}r{rep}"
                    stat=train["models"][tag]
                    assert hashlib.sha256(file).hexdigest()==stat["plan_sha256"]
                    assert set(i for block in g["batches"] for i in block)==set(range(len(raw)))
                    exp=Counter(i for block in g["batches"] for i in block)
                    seq=[]
                    for v in data["ranking"]:
                        chosen,=[o for o in v["options"] if o["j"]==v["picks"][a]]
                        seq.append(chosen)
                    counts=[sum(exp[i]*v[k] for i,v in enumerate(seq)) for k in ("prompt","length")]
                    assert [960,*counts]==g["actual"]==[960,stat["n_prompts"],stat["n_labels"]]
                    assert sum(exp.values())==960
                    sample[line,rep,a]={k:sum(exp[i]*v[k] for i,v in enumerate(seq))/960 for k in ("length","nll")}
                    sample[line,rep,a].update(min_count=min(exp.values()),max_count=max(exp.values()),bound=g["bound"],
                                             replaced=g["replaced"])
        sample_scores={}
        with (root/"werdykty.csv").open("r",encoding="utf-8",newline="") as src:
            for v in csv.DictReader(src):
                if int(v["linia"])!=line:continue
                k=int(v["powtorzenie"]),v["id"],v["wariant"]
                assert k not in sample_scores
                sample_scores[k]=int(v["zaliczone"])
        assert len(sample_scores)==4860
        total=Counter()
        for (_,_,a),ok in sample_scores.items():total[a]+=ok
        summary[line]=dict(adapters=len(train["models"]),qualified=len(raw),n_minus_o=100*(total["N"]-total["O"])/1620,
                           n_minus_l=100*(total["N"]-total["L"])/1620)
    baseline=json.loads((root/"wynik.json").read_bytes())
    for name,key in [("N-O:all","n_minus_o"),("N-L:all","n_minus_l")]:
        values=[r[key] for r in summary.values()]
        assert all(abs(a-b)<1e-8 for a,b in zip(values,baseline["comparisons"][name]["values"],strict=True))
    result=dict(lines=summary)
    for a in "NOL":
        ds=[v for (line,r,arm),v in sample.items() if arm==a]
        result[a]=dict(weighted_nll=st.mean(v["nll"] for v in ds),min_count=min(v["min_count"] for v in ds),
            max_count=max(v["max_count"] for v in ds),max_bound=max(v["bound"] for v in ds),
            changed_percent=100*st.mean(v["replaced"] for v in ds)/960)
        print(a,result[a])
    (root/"audit.json").write_text(json.dumps(result,indent=2)+"\n")
    print("verified",len(summary),"lines",len(sample),"budgets")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("folder",type=Path)
    ap.add_argument("last",type=int)
    args=ap.parse_args()
    check(args.folder,args.last)

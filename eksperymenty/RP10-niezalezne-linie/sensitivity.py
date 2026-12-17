"""Post-hoc sensitivity to the known-template fraction, using the existing RP10 verdicts only."""
from pathlib import Path
import csv
import json
import statistics as st
import math
import argparse
from collections import Counter
from fractions import Fraction


def interval(xs):
    assert len(xs)==10
    mean=st.mean(xs)
    sd=st.stdev(xs)
    width=2.2621571628540993*sd/math.sqrt(10)
    return dict(mean=mean,sd=sd,interval=[mean-width,mean+width],
                counts=[sum(x>0 for x in xs),sum(x==0 for x in xs),sum(x<0 for x in xs)])


def leave_one_out(rows):
    # W and G1 have one run per line, U0, U1 and D have three, M0 is shared.
    # Average within each question first, then weight questions equally.
    lines=range(11,21)
    single={(line,0) for line in lines}
    triple={(line,r) for line in lines for r in range(1,4)}
    runs={"M0":{(0,0)},"G1":single,"W":single,"U0":triple,"U1":triple,"D":triple}
    n_runs={model:len(indices) for model,indices in runs.items()}
    total=Counter()
    ok=Counter()
    seen=set()
    questions={}
    for v in rows:
        key=v["id"],v["wariant"]
        index=int(v["linia"]),int(v["powtorzenie"])
        assert index in runs[v["wariant"]]
        run=key,index
        assert run not in seen and v["zaliczone"] in ("0","1")
        seen.add(run)
        meta=v["czesc"],v["szablon"]
        assert questions.setdefault(v["id"],meta)==meta
        total[key]+=1
        ok[key]+=int(v["zaliczone"])
    assert len(questions)==540 and len(total)==len(questions)*len(n_runs)
    assert all(n==n_runs[model] for (_,model),n in total.items())
    result={}
    for part,size,k in (("znane",360,27),("nowe",180,9)):
        subset={q:t for q,(p,t) in questions.items() if p==part}
        sizes=Counter(subset.values())
        assert len(subset)==size and len(sizes)==k
        comparisons={}
        for left,right in (("U1","U0"),("U1","D"),("U1","W"),("G1","M0"),("U0","M0"),("W","M0")):
            sums=Counter()
            for q,t in subset.items():
                a=Fraction(ok[q,left],n_runs[left])
                b=Fraction(ok[q,right],n_runs[right])
                sums[t]+=100*(a-b)
            full=sum(sums.values())
            dropped={t:float((full-sums[t])/(size-sizes[t])) for t in sorted(sizes)}
            comparisons[left+"-"+right]=dict(
                overall=float(full/size),
                by_template={t:float(sums[t]/sizes[t]) for t in sorted(sizes)},
                without=dropped,
                bounds=[min(dropped.values()),max(dropped.values())])
        result[part]=dict(sizes=dict(sorted(sizes.items())),comparisons=comparisons)
    return result


def main(root):
    counts=Counter()
    n=Counter()
    with (root/"werdykty.csv").open("r",encoding="utf-8",newline="") as file:
        rows=list(csv.DictReader(file))
    for v in rows:
        key=int(v["linia"]),v["wariant"],v["czesc"]
        counts[key]+=int(v["zaliczone"])
        n[key]+=1
    assert sum(n.values())==59940
    ref=json.loads((root/"wynik.json").read_bytes())["comparisons"]
    by_pair={}
    for other in ("U0","D"):
        pair="U1-"+other
        raw={}
        for part,den in [("znane",1080),("nowe",540)]:
            values=[]
            for line in range(11,21):
                left=line,"U1",part
                right=line,other,part
                assert n[left]==n[right]==den
                values.append(Fraction(100*(counts[left]-counts[right]),den))
            assert all(abs(float(a)-b)<1e-10 for a,b in zip(values,ref[pair][part]["values"],strict=True))
            raw[part]=values
        gap=[float(x-y) for x,y in zip(raw["znane"],raw["nowe"],strict=True)]
        weights={}
        for share in [Fraction(0),Fraction(1,3),Fraction(1,2),Fraction(2,3),Fraction(1)]:
            vals=[float(share*x+(1-share)*y) for x,y in zip(raw["znane"],raw["nowe"],strict=True)]
            weights[str(share)]=interval(vals)
        for field in ("mean","sd"):
            assert abs(weights["2/3"][field]-ref[pair]["all"][field])<1e-10
        assert all(abs(a-b)<1e-10 for a,b in zip(weights["2/3"]["interval"],
                                                ref[pair]["all"]["interval"],strict=True))
        result=dict(by_line=gap,difference=interval(gap),mixtures=weights)
        by_pair[pair]=result
        print(pair,json.dumps(result))
    by_pair["omissions"]=leave_one_out(rows)
    for part,results in by_pair["omissions"].items():
        for pair,stats in results["comparisons"].items():
            if pair in ("U1-U0","U1-D"):
                assert abs(stats["overall"]-ref[pair][part]["mean"])<1e-10
            print(part,pair,stats["overall"],stats["bounds"])
    (root/"sensitivity.json").write_text(json.dumps(by_pair,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("folder",type=Path)
    main(ap.parse_args().folder)

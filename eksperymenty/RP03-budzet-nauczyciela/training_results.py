"""Inspect time, number of examples and the two training token budgets without any test scores."""
import argparse
import json
from pathlib import Path
from statistics import median,mean
from study import COMPARISONS, REFERENCE, SEED_BASE


def analyze(folder,blocks):
    durations=[]
    edits=[]
    batches=[]
    records={}
    totals={}
    for z in (4,5,6):
        group={}
        for rep in range(1,blocks+1):
            plan=json.loads((folder/f"plan-z{z}-r{rep}.json").read_bytes())
            assert plan["seed"]==SEED_BASE+z*10+rep
            hashes=set()
            target=None
            padded=None
            for arm in [*COMPARISONS]+([REFERENCE] if rep==1 else []):
                tag=f"{arm}r{rep}-z{z}"
                data=json.loads((folder/f"{tag}.stat.json").read_bytes())
                schedule=plan["groups"][arm]
                assert data["initial"]!=data["trained"] and data["seed"]==plan["seed"]
                hashes.add(data["initial"])
                assert data["batch"]==8 and data["steps"]==120 and data["lr"]==1e-5
                assert len(schedule["pad"])==len(schedule["batches"])==120
                assert schedule["actual"]==[960,data["n_prompts"],data["n_labels"]]
                if arm in COMPARISONS:
                    if target is None:target,padded=schedule["actual"],schedule["pad"]
                    assert target==schedule["actual"] and padded==schedule["pad"]
                    assert target==totals.setdefault(z,target)
                    edits.append(schedule["replaced"])
                durations.append(data["wall_training"])
                assert group.setdefault(arm,data["data_n"])==schedule["n"]
                records[tag]=dict(n=data["data_n"],replacement=schedule["replaced"],
                    peak=data["peak_bytes"],loss_first=mean(data["loss"][:12]),loss_last=mean(data["loss"][-12:]),
                    seconds=data["wall_training"],frequencies=schedule["frequencies"],original=schedule["raw"],
                    actual=schedule["actual"],padded=data["padded"],digest=data["weights_sha256"])
            assert len(hashes)==1
        batches.append(group)
    assert len({v["digest"] for v in records.values()})==len(records)
    return dict(models=len(records),training_sum=sum(durations),median=median(durations),shortest=min(durations),
                longest=max(durations),edits=[min(edits),max(edits),mean(edits)],max_bytes=max(v["peak"] for v in records.values()),
                examples=batches,token_budgets=totals,models_by_id=records)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("folder",type=Path)
    ap.add_argument("out",type=Path)
    ap.add_argument("--blocks",type=int,choices=(1,2,3),default=3)
    opt=ap.parse_args()
    res=analyze(opt.folder,opt.blocks)
    opt.out.write_text(json.dumps(res,indent=2)+"\n")
    del res["models_by_id"]
    print(res)

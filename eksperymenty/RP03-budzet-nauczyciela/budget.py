"""RP03. Sets, schedules and leakage checks for complete training examples."""
import hashlib
import json
from pathlib import Path
import math
import sys
import time
from fractions import Fraction
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from tokenizers import Tokenizer
import generate

from study import TOP, COMPARISONS, REFERENCE, SEED_BASE
DATA, OUT = TOP/"data",TOP/"evidence"
SAMPLES, BATCH = 960,8
MAC = {(4,"B4"):(195.2,71.03),(4,"S4"):(201.2,75.28),(5,"B4"):(196.1,72.02),
       (5,"S4"):(201.3,74.91),(6,"B4"):(199.1,73.50),(6,"S4"):(206.5,79.10)}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(arm,z):
    # Recompute the task digest from text, not from its saved ID. Recheck before every training.
    assert arm in (*COMPARISONS,REFERENCE) and z in (4,5,6)
    manifest={name:h for h,name in (r.split("  ") for r in (TOP/"input.sha256").read_text().splitlines())}
    def verified(name):
        path=DATA/name
        buf=path.read_bytes()
        assert digest(buf)==manifest[path.as_posix()]
        return buf.decode("utf-8").splitlines()
    tests=set(verified("test.skroty.txt"))
    holdout=set(verified("test.szablony-nowe.txt"))
    assert (len(tests),len(holdout))==(540,9)
    rows=[json.loads(line) for line in verified(f"{arm}-z{z}.jsonl")]
    assert len(rows)==len({r["id"] for r in rows})
    seen=set()
    for row in rows:
        key=digest((row["sygnatura"]+"\n"+row["opis"]).encode())
        assert key not in seen and key not in tests and row["szablon"] not in holdout
        seen.add(key)
    tok=Tokenizer.from_file("hf/1.5B/tokenizer.json")
    def ids(text):return tok.encode(text,add_special_tokens=False).ids
    eos=ids(json.loads(Path("hf/1.5B/tokenizer_config.json").read_text())["eos_token"])
    assert eos==[151645]
    data=[]
    for row in rows:
        x=ids(generate.prompt(row["sygnatura"],row["opis"],False))
        y=ids(row["odpowiedz"])+eos
        assert x[0]==151644 and x.count(eos[0])==2 and len(x)+len(y)<=1024
        assert y[-1]==151645 and len(y)>1 and y.count(151645)==1
        data.append((x+y,len(x)))
    length=np.array([(1,n,len(ids_)-n) for ids_,n in data],dtype=np.int64).T
    if (z,arm) in MAC:
        assert (round(length[1:].sum()/len(rows),1),round(length[2].mean(),2))==MAC[z,arm]
    return data,length


class AllocationUnavailable(RuntimeError):
    pass


def allocation(arm,length,seed,target,*,samples=SAMPLES,extra=1):
    n=length.shape[1]
    rng=np.random.default_rng(seed)
    original=np.full(n,samples//n,dtype=np.int64)
    original[rng.permutation(n)[:samples%n]]+=1
    counts=original.copy()
    if target is not None:
        # Distances to a uniformly shuffled schedule. A feasible integer allocation suffices.
        upper=math.ceil(samples/n)+extra
        remaining=target-length@original
        constraints=LinearConstraint(np.column_stack((length,-length)), remaining,remaining)
        bounds=Bounds(0,np.r_[upper-original,original-1])
        sol=milp(1+rng.uniform(0,0.02,2*n),integrality=1,bounds=bounds,constraints=constraints,
                 options={"time_limit":6.0,"mip_rel_gap":0.04})
        if sol.x is None:
            sol=milp(np.ones(2*n),integrality=1,bounds=bounds,constraints=constraints,
                     options={"time_limit":20.0,"mip_rel_gap":0.10})
        if sol.x is None:
            raise AllocationUnavailable(f"{arm} {seed} {sol.message}")
        delta=np.rint(sol.x).astype(np.int64)
        counts+=delta[:n]-delta[n:]
        assert np.array_equal(length@counts,target)
    assert int(counts.sum())==samples
    assert min(counts)>=1 and max(counts)<=math.ceil(samples/n)+extra
    # Each sweep uses a distinct subset, then the batches are ordered by length, not quality.
    sizes=length[1]+length[2]
    items=[]
    for rep in range(max(counts)):
        rows=list(map(int,rng.permutation(np.flatnonzero(counts>rep))))
        rows.sort(key=lambda i:sizes[i])
        items.extend(rows)
    batches=[items[i:i+BATCH] for i in range(0,samples,BATCH)]
    assert np.array_equal(np.bincount(items,minlength=n),counts)
    # A short last sweep can place an example twice in a batch spanning two sweeps.
    # Exchange the duplicate with the closest length in a different batch, preserving counts.
    for j,b in enumerate(batches):
        for slot,i in enumerate(b):
            if i not in b[:slot]:
                continue
            _,other,pos=min((abs(int(sizes[k])-int(sizes[i])),a,t)
                            for a,row in enumerate(batches) if a!=j and i not in row
                            for t,k in enumerate(row) if k not in b)
            b[slot],batches[other][pos]=batches[other][pos],i
    assert np.array_equal(np.bincount(sum(batches,[]),minlength=n),counts)
    assert all(len(set(b))==BATCH for b in batches)
    batches.sort(key=lambda b:max(sizes[b]))
    return dict(batches=batches,raw=(length@original).tolist(),actual=(length@counts).tolist(),
                n=n,frequencies=np.bincount(counts).tolist(),replaced=int(abs(counts-original).sum()//2))


def plan(z,rep,pilot=False):
    arms=["S4"] if pilot else [*COMPARISONS]+([REFERENCE] if rep==1 else [])
    seed=4 if pilot else SEED_BASE+z*10+rep
    size={a:read(a,z)[1] for a in arms}
    target=None
    if not pilot:
        target=np.array([round(sum(Fraction(int(size[a][j].sum())*SAMPLES,len(COMPARISONS)*size[a].shape[1])
                                   for a in COMPARISONS)) for j in range(3)],dtype=np.int64)
    result={a:allocation(a,size[a],seed,None if a==REFERENCE else target) for a in arms}
    order=list(map(int,np.random.default_rng(seed+1000).permutation(SAMPLES//BATCH)))
    for a in arms:
        entry=result[a]
        entry["batches"]=[entry["batches"][j] for j in order]
    for a in arms:
        group=[a] if a==REFERENCE or pilot else COMPARISONS
        entry=result[a]
        entry["pad"]=[math.ceil(max(int((size[v][1]+size[v][2])[result[v]["batches"][j]].max())
                                     for v in group)/16)*16 for j in range(SAMPLES//BATCH)]
        print(seed,a,entry["actual"],"replaced",entry["replaced"],"counts",entry["frequencies"],
              "padded",BATCH*sum(entry["pad"]),flush=True)
    file=OUT/("pilot-plan.json" if pilot else f"plan-z{z}-r{rep}.json")
    assert not file.exists()
    file.write_text(json.dumps(dict(seed=seed,z=z,rep=rep,groups=result))+"\n")


if __name__=="__main__":
    OUT.mkdir(exist_ok=True,parents=True)
    if sys.argv[1]=="pilot":
        assert SEED_BASE==7000
        plan(4,0,True)
    else:
        for rep in (1,2,3):
            for z in (4,5,6):
                if not (OUT/f"plan-z{z}-r{rep}.json").exists():
                    plan(z,rep)

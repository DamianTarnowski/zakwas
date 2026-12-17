"""Train only from signed input bundles, using the RP10 optimizer, batching, and masked loss."""
import argparse
from collections import Counter
import math
from pathlib import Path
import subprocess
import numpy as np
from tokenizers import Tokenizer
import torch

import audit
import budget
import generate
import learn
import train
from gpu_day import inputs
from schema_day import (OWNER, REP, sha, load, store, tag, name, split, train_seed,
                        signature, verify_public, BASE_SHA)

PAIR = ("U0","U1")


def examples(job):
    kind,z = split(job)
    frozen = inputs("frozen")
    public = verify_public(inputs("public"))
    blocked = set(frozen["blocked"])
    assert blocked == {public[k]["skrot"] for k in frozen["R"]} | {
        q["skrot"] for p,items in inputs("public").items() if p!="all" for q in items}
    if kind == "test":
        loaded = inputs(f"first{z}")
        if (Path("incoming")/f"second{z}.json.gz").is_file():
            loaded.update(inputs(f"second{z}"))
            assert loaded["D"] == loaded["G1"] + loaded["U0"]
        seq = frozen["pools"][str(z)]
        allowed = {"G1":set(seq["A"]), "U0":set(seq["B"]), "U1":set(seq["B"]),
                   "W":set(seq["B"]), "D":set(seq["A"]+seq["B"])}
    elif kind=="mix":
        loaded = inputs(job)
        allowed = {"M":set(frozen["pools"][str(z+10)]["B"])}
    else:
        assert kind in ("four","eight")
        loaded = inputs(job)
        allowed = {next(iter(loaded)):set(k for v in frozen["pools"].values() for p in v.values() for k in p)}
    for arm,ls in loaded.items():
        for q in ls:
            key = q["id"]
            assert q["skrot"] == signature(q) and q["skrot"] not in blocked
            if arm in allowed:
                assert key in allowed[arm] and q["skrot"]==public[key]["skrot"]
            else:
                assert kind=="mix" and arm in ("K","core") and key not in public
        assert len({q["skrot"] for q in ls}) == len(ls)
    if "W" in loaded:
        assert len(loaded["W"])==len(allowed["W"])
    return loaded


def encode(items):
    tok = Tokenizer.from_file("hf/1.5B/tokenizer.json")
    def ids(text):
        return tok.encode(text,add_special_tokens=False).ids
    eos = ids(load("hf/1.5B/tokenizer_config.json")["eos_token"])
    assert eos==[151645]
    data = []
    for q in items:
        p = ids(generate.prompt(q["sygnatura"],q["opis"],False))
        a = ids(q["odpowiedz"])+eos
        assert p[0]==151644 and p.count(151645)==2 and len(a)>1 and a.count(151645)==1
        assert len(p)+len(a)<=1024, ("sequence length",q["id"],len(p),len(a))
        data.append((p+a,len(p)))
    n = np.array([(1,l,len(seq)-l) for seq,l in data],dtype=np.int64).T
    return data,n


def reader(arm,z):
    return encode(examples("test"+str(z))[arm])


from sampling_day import mix_indices


def selection(job,arm,plan):
    sets = examples(job)  # includes the leakage check on every training.
    if split(job)[0]=="mix":
        selected,batches = mix_indices(sets,plan["seed"])[arm]
        assert selected == plan["groups"][arm]["selected"] and batches == plan["groups"][arm]["batches"]
        items = sets["core"] + [sets[arm][i] for i in selected]
        assert all(len({items[i]["id"] for i in row})==8 for row in batches)
        return encode(items)
    return encode(sets[arm])


def extra_plan(job,arms,rep,steps,root):
    kind,z = split(job)
    seed = train_seed(arms[0],z,rep)
    data = examples(job)
    choice = mix_indices(data,seed) if kind=="mix" else {}
    groups = {}
    for arm in arms:
        if kind=="mix":
            assert steps==120
            selected, batches = choice[arm]
            items = data["core"] + [data[arm][i] for i in selected]
            _,length = encode(items)
            flat = sum(batches,[])
            counts = np.bincount(flat,minlength=len(items))
            totals = length[:,flat].sum(axis=1).tolist()
            entry = dict(actual=totals,raw=totals,n=len(items),replaced=0,batches=batches,
                         frequencies=np.bincount(counts).tolist(),selected=selected,
                         core_n=len(data["core"]),mix_n=len(data[arm]))
        else:
            from fractions import Fraction
            lines = sorted(int(p.name[6:8]) for p in Path("incoming").glob("second??.json.gz"))
            assert len(lines) in (8,10) and lines==list(range(21,21+len(lines)))
            denom = sum(len(inputs(f"second{i}")["U0"]) for i in lines)
            expected = min(480 if kind=="four" else 1200,round(Fraction(120*len(data[arm])*len(lines),denom)))
            assert steps==expected and steps>0
            _,length = encode(data[arm])
            entry = budget.allocation(arm,length,seed,None,samples=steps*8)
            order = np.random.default_rng(seed+1000).permutation(steps)
            entry["batches"] = [entry["batches"][j] for j in order]
        entry["pad"] = [math.ceil(int((length[1]+length[2])[b].max())/16)*16 for b in entry["batches"]]
        train.validate_batches(entry,length,steps)
        groups[arm] = entry
    file = root/"evidence"/f"schedule-{rep}.json"
    store(file,dict(z=z,rep=rep,steps={a:steps for a in arms},groups=groups,seed=seed))
    return file


def fit(job,phase,steps):
    assert Path(".rp-owner").read_text().strip()==OWNER
    assert sha("weights/1.5B.gguf")==BASE_SHA
    torch.set_num_threads(1)
    assert torch.cuda.device_count()==1 and "5090" in torch.cuda.get_device_name(0)
    assert torch.cuda.is_bf16_supported()
    kind,z = split(job)
    root = Path("work")/job
    out = root/"evidence"
    out.mkdir(exist_ok=True,parents=True)
    train.TOP,train.OUT = root,out
    plans = []
    if kind=="test":
        assert phase in ("first","second")
        learn.reader = reader
        groups = [(0,["G1"])] if phase=="first" else [(0,["W"])]+[(r,["U0","U1","D"]) for r in REP]
        plans = [(r,arms,learn.schedule(z,r,arms,root)) for r,arms in groups]
    else:
        assert phase=="all"
        specs = {"mix":(REP,["M","K"]), "four":([4],["X4"]), "eight":(REP,["X8"])}
        reps,arms = specs[kind]
        plans = [(r,arms,extra_plan(job,arms,r,steps,root)) for r in reps]
    model,wrappers = train.load_base()
    for r,arms,file in plans:
        plan = load(file)
        assert plan["z"]==z and plan["rep"]==r and plan["seed"]==train_seed(arms[0],z,r)
        order = np.random.default_rng(20261217+plan["seed"]).permutation(arms)
        initial = set()
        for arm in map(str,order):
            nsteps = plan["steps"][arm]
            assert nsteps == ((240 if arm=="D" else 120) if kind=="test" else steps)
            group = plan["groups"][arm]
            def read(a,line):
                assert a==arm and line==z
                return selection(job,a,plan)
            _,length = read(arm,z)
            train.validate_batches(group,length,nsteps)
            label = tag(arm,r)
            key = name(arm,r,z)
            stat = out/(key+".stat.json")
            if not stat.exists():
                train.run(model,wrappers,file,arm,label,steps=nsteps,reader=read,
                          comparisons=PAIR if set(PAIR)<=set(arms) else ())
            report = load(stat)
            assert report["arm"]==arm and report["z"]==z and report["seed"]==plan["seed"]
            assert report["plan_sha256"]==sha(file) and report["steps"]==nsteps
            assert group["actual"]==[8*nsteps,report["n_prompts"],report["n_labels"]]
            initial.add(report["initial"])
            raw = root/f"adaptery/data-z{z}"/label/"adapters.safetensors"
            gg = Path(f"weights/{key}.gguf")
            assert sha(raw)==report["weights_sha256"] and sha(gg)==report["gguf_sha256"]
            audit.check(gg,raw)
        assert len(initial)==1
        print("verified training and export",job,r,flush=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("job")
    parser.add_argument("phase",choices=("first","second","all"))
    parser.add_argument("steps",type=int)
    opt = parser.parse_args()
    fit(opt.job,opt.phase,opt.steps)

"""RP05. Four sampled answers per question on a fixed, previously unused pool for these teachers."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import time

import generate

FOLDER=Path("rp05")
SHA="2a1b089c85c5b95c1589353640d7ce86b7c54545304b225aa62b5f627de6ddc7"
SEEDS=(4,5,6)
TEACHERS=("M0","G1","U1","D","U0")


def random_seed(z,key,j):
    b=hashlib.sha256(f"RP05-v1/{z}/{key}/{j}".encode()).digest()
    return int.from_bytes(b[:4],"little")%2147483647


def trial(z,key,j,ids):
    assert ids[0]==151644 and ids.count(151645)==2 and len(ids)+320<2048
    seed=random_seed(z,key,j)
    request=dict(prompt=ids,n_predict=320,temperature=0.8,seed=seed,cache_prompt=False,stream=False,
                 return_tokens=True,samplers=["temperature"],top_p=1.0,top_k=0,min_p=0.0,
                 repeat_penalty=1.0,stop=["<|endoftext|>"])
    r=generate.api("completion",request,timeout=420)
    assert not r["truncated"] and r["stop_type"] in {"limit","eos","word"}
    assert r["tokens_evaluated"]==len(ids) and 0<r["tokens_predicted"]<=320
    return dict(id=key,proba=j,seed=seed,tekst=r["content"],tokeny=r["tokens_predicted"],
                uciete=r["stop_type"]=="limit",input=len(ids),tokens=r.get("tokens"),
                prompt_hash=hashlib.sha256(json.dumps(ids).encode()).hexdigest())


def candidates(z,teacher,questions):
    key=f"z{z}-{teacher}"
    path=FOLDER/f"{key}.jsonl"
    record=FOLDER/f"{key}.stat.json"
    previous={}
    if path.exists():
        for line in path.read_bytes().splitlines():
            row=json.loads(line)
            pair=row["id"],row["proba"]
            assert pair not in previous and row["seed"]==random_seed(z,*pair)
            previous[pair]=row
    keys={(q["id"],j) for q in questions for j in range(4)}
    assert set(previous)<=keys
    if record.exists():
        assert set(previous)==keys
        print("complete",key,flush=True)
        return
    arm=teacher if teacher=="M0" else f"{teacher}-z{z}"
    begin=time.monotonic()
    print("START",key,arm,time.strftime("%FT%TZ",time.gmtime()),flush=True)
    with generate.engine(arm,16,4) as (tok,lora):
        assert bool(lora)==(teacher!="M0")
        smi=subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.used","--format=csv,noheader,nounits"],text=True)
        assert "RTX 5090" in smi and int(smi.strip().split(",")[-1])>=800
        log=Path(f"evidence/{arm}.server.log").read_text(errors="replace")
        assert "offloaded 29/29 layers to GPU" in log
        start=time.monotonic()
        tasks=[(r["id"],tok.encode(generate.prompt(r["sygnatura"],r["opis"],False),
                add_special_tokens=False).ids) for r in questions]
        by_key={k:hashlib.sha256(json.dumps(ids).encode()).hexdigest() for k,ids in tasks}
        assert all(r["prompt_hash"]==by_key[k] for (k,_),r in previous.items())
        elapsed_init=start-begin
        total=dict(previous)
        with path.open("a",encoding="utf-8") as file,ThreadPoolExecutor(16) as pool:
            jobs=[pool.submit(trial,z,k,j,ids) for j in range(4) for k,ids in tasks if (k,j) not in previous]
            for f in as_completed(jobs):
                v=f.result()
                pair=v["id"],v["proba"]
                assert pair not in total
                total[pair]=v
                file.write(json.dumps(v,ensure_ascii=False)+"\n")
                file.flush()
                if len(total)%256==0:
                    print(key,len(total),"/",len(keys),round(time.monotonic()-start,2),"s",flush=True)
        elapsed=time.monotonic()-start
        assert set(total)==keys
        info=dict(z=z,teacher=teacher,arm=arm,n=len(total),resumed=len(previous),n_tasks=len(questions),
                  elapsed=elapsed,load=elapsed_init,capped=sum(r["uciete"] for r in total.values()),
                  tokens=sum(r["tokeny"] for r in total.values()),prompt_tokens=sum(r["input"] for r in total.values()),
                  distinct=sum(len({total[k,j]["tekst"] for j in range(4)}) for k,_ in tasks))
        assert info["distinct"]>info["n_tasks"]
        generate.atomic(record,info)
        print("DONE",json.dumps(info),flush=True)


def main():
    FOLDER.mkdir(exist_ok=True)
    path=Path("pool-c.jsonl")
    assert hashlib.sha256(path.read_bytes()).hexdigest()==SHA
    pool=[json.loads(line) for line in path.read_bytes().splitlines()]
    assert len({q["skrot"] for q in pool})==len(pool)==1140
    assert all(set(q)=={"id","z","sygnatura","opis","skrot","szablon"} for q in pool)
    seeds=list(map(int,sys.argv[1:])) or list(SEEDS)
    os.environ["LLAMA_ARG_N_GPU_LAYERS"]="all"
    for z in seeds:
        assert z in SEEDS
        subset=[q for q in pool if q["z"]==z]
        assert len(subset)=={4:379,5:374,6:387}[z]
        for teacher in TEACHERS:
            candidates(z,teacher,subset)


if __name__=="__main__":
    main()

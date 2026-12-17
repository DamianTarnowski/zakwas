"""RP03. Evaluate the pre-registered students on the same questions and sampler as RP01-T."""
import argparse
import os
import json
from pathlib import Path
import time
import subprocess
import convert
import generate
import budget
from study import REFERENCE, SEED_BASE


def predict(arm,pilot=False):
    meta=json.loads(Path(f"evidence/{arm}.stat.json").read_text())
    assert meta["tag"]==arm and meta["steps"]==120 and meta["trainable"]==9_232_384
    assert convert.digest(f"weights/{arm}.gguf")==meta["gguf_sha256"]
    runs=["probe"] if pilot else ["znane","nowe"]
    if all(Path(f"evidence/{w}.{arm}.stat.json").exists() for w in runs):
        return
    print("START",arm,time.strftime("%FT%TZ",time.gmtime()),flush=True)
    with generate.engine(arm,16,4) as (tok,lora):
        smi=subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.used","--format=csv,noheader,nounits"],text=True)
        assert "RTX 5090" in smi and int(smi.strip().split(",")[-1])>=800
        log=Path(f"evidence/{arm}.server.log").read_text(errors="replace")
        assert "offloaded 29/29 layers to GPU" in log
        assert lora and lora[0]["scale"]==1.0
        for part in runs:
            generate.run(arm,part,tok,lora,16,4)
        if pilot:
            path=Path(f"evidence/probe.{arm}.jsonl")
            rows=[json.loads(s) for s in path.read_text().splitlines()]
            assert len(rows)==16 and all(r["text"].strip() for r in rows)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("rep",type=int,choices=(0,1,2,3))
    ap.add_argument("--seed-pools",nargs="+",type=int,choices=(4,5,6),default=[4,5,6])
    opt=ap.parse_args()
    for item in ("hf","e05","bin","weights"):
        path=budget.TOP/item
        if not path.exists():
            path.symlink_to(Path("..")/item,target_is_directory=True)
        assert path.resolve()==Path(item).resolve()
    os.chdir(budget.TOP)
    os.environ["LLAMA_ARG_N_GPU_LAYERS"]="all"
    if opt.rep==0:
        assert SEED_BASE==7000
        predict("Pilot-z4",True)
    else:
        for z in opt.seed_pools:
            for a in list(budget.COMPARISONS)+([REFERENCE] if opt.rep==1 else []):
                predict(f"{a}r{opt.rep}-z{z}")

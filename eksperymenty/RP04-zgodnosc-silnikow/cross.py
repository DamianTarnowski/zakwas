"""RP04. Retain the three original RP01-T outputs and generate only missing parts."""
import hashlib
import json
from pathlib import Path
import os
import time
import subprocess
import generate

GROUPS=["M0"]+[f"{v}-z{z}" for z in range(4,7) for v in ("U0","U1","D","G1","U1w")]+[f"UG-z{z}" for z in (1,2,3)]
assert len(GROUPS)==len(set(GROUPS))==19


def check(arm,part):
    root=Path("evidence")
    stats=root/f"{part}.{arm}.stat.json"
    if not stats.exists():
        return False
    v=json.loads(stats.read_text())
    path=root/f"{part}.{arm}.jsonl"
    rows=[json.loads(line) for line in path.read_bytes().splitlines()]
    assert len(rows)==len(set(r["id"] for r in rows))==v["n"]==(360 if part=="znane" else 180)
    assert v["arm"]==arm and v["which"]==part and not v["resumed"]
    assert bool(v["adapters"])==(arm!="M0")
    return True


if __name__=="__main__":
    os.environ["LLAMA_ARG_N_GPU_LAYERS"]="all"
    assert check("M0","znane") and check("M0","nowe") and check("U1-z4","nowe")
    for arm in GROUPS:
        parts=[p for p in ("znane","nowe") if not check(arm,p)]
        if not parts: continue
        print("START",arm,time.strftime("%FT%TZ",time.gmtime()),flush=True)
        with generate.engine(arm,16,4) as (tok,lora):
            smi=subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.used","--format=csv,noheader,nounits"],text=True)
            assert "RTX 5090" in smi and int(smi.strip().split(",")[-1])>=800
            assert "offloaded 29/29 layers to GPU" in Path(f"evidence/{arm}.server.log").read_text(errors="replace")
            for part in parts:
                generate.run(arm,part,tok,lora,16,4)
                assert check(arm,part)
    print("RP04 complete",flush=True)

"""RP07. Fresh predictions from all students, one attempt, original names."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import time
import subprocess
import generate

def main(series):
    assert series in ("rp03","rp05")
    base=Path(series)/"evidence"
    options=["B2","S2","B4","S4"] if series=="rp03" else ["C0","C1","C2","CD","CB"]
    gold="W" if series=="rp03" else "CW"
    names=[f"{v}r{r}-z{z}" for r in range(1,4) for z in range(4,7)
           for v in options+([gold] if r==1 else [])]
    assert len(names)==(39 if series=="rp03" else 48)
    assert hashlib.sha256(Path("questions.json").read_bytes()).hexdigest()=="a9378321a13e50b41ef0807a5d503e3bad69dc581b73374a14cd82850bbea53b"
    expect={r["id"]:r["prompt_hash"] for r in map(json.loads,Path("evidence/exam.M0.jsonl").read_bytes().splitlines())}
    assert len(expect)==158
    metadata={arm:json.loads((base/(arm+".stat.json")).read_bytes()) for arm in names}
    folder=Path("rp07")
    (folder/"evidence").mkdir(exist_ok=True,parents=True)
    for name in ("hf","bin","weights","questions.json"):
        path=folder/name
        if not path.exists():path.symlink_to(Path("..")/name)
        assert path.resolve()==Path(name).resolve()
    os.chdir(folder)
    os.environ["LLAMA_ARG_N_GPU_LAYERS"]="all"
    for arm in names:
        path=Path(f"evidence/exam.{arm}.jsonl")
        with Path(f"weights/{arm}.gguf").open("rb") as f:
            assert hashlib.file_digest(f,"sha256").hexdigest()==metadata[arm]["gguf_sha256"]
        if not path.with_suffix(".stat.json").exists():
            print("START",arm,time.strftime("%FT%TZ",time.gmtime()),flush=True)
            with generate.engine(arm,16,4) as (tok,lora):
                smi=subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.used","--format=csv,noheader,nounits"],text=True)
                assert "RTX 5090" in smi and int(smi.strip().split(",")[-1])>=800
                assert "offloaded 29/29 layers to GPU" in Path(f"evidence/{arm}.server.log").read_text(errors="replace")
                generate.run(arm,"exam",tok,lora,16,4)
        rows=[json.loads(line) for line in path.read_bytes().splitlines()]
        assert len(rows)==158 and {v["id"]:v["prompt_hash"] for v in rows}==expect


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("series",choices=("rp03","rp05"))
    main(ap.parse_args().series)

"""RP06. Same named prompts and llama.cpp sampling as RP01-X, without hidden assertions."""
import os
import hashlib
import json
from pathlib import Path
import subprocess
import time
import generate

FOLDER=Path("rp06")
ARMS=generate.ALL+[f"U1w-z{z}" for z in (4,5,6)]


def inputs(which):
    assert which=="mbpp"
    path=Path("mbpp-questions.json")
    assert hashlib.sha256(path.read_bytes()).hexdigest()=="f09e36ff396a45751bca135c49e92b96c7781b2332538e465c29f4c4fb575005"
    questions=json.loads(path.read_bytes())
    assert len(questions)==386 and all(set(q)=={"id","name","signature","text"} for q in questions)
    return [(v["id"],generate.prompt(v["signature"],v["text"],True)) for v in questions]


def main():
    FOLDER.mkdir(exist_ok=True)
    (FOLDER/"evidence").mkdir(exist_ok=True)
    for name in ("hf","weights","bin"):
        path=FOLDER/name
        if not path.exists():path.symlink_to(Path("..")/name,target_is_directory=True)
        assert path.resolve()==Path(name).resolve()
    os.chdir(FOLDER)
    generate.inputs=inputs
    os.environ["LLAMA_ARG_N_GPU_LAYERS"]="all"
    assert len(set(ARMS))==len(ARMS)==20
    for arm in ARMS:
        if Path(f"evidence/mbpp.{arm}.stat.json").exists():continue
        print("START",arm,time.strftime("%FT%TZ",time.gmtime()),flush=True)
        with generate.engine(arm,16,4) as (tok,lora):
            smi=subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.used","--format=csv,noheader,nounits"],text=True)
            assert "RTX 5090" in smi and int(smi.strip().split(",")[-1])>=800
            layers=37 if arm=="3B" else 29
            assert f"offloaded {layers}/{layers} layers to GPU" in Path(f"evidence/{arm}.server.log").read_text(errors="replace")
            generate.run(arm,"mbpp",tok,lora,16,4)


if __name__=="__main__":
    main()

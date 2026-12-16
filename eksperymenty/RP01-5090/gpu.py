"""RP01. Use the same frozen AZ01 prompt, tokenizer, sampler, GGUF and LoRA layout on CUDA."""
import os
import shutil
import sys
import subprocess
from contextlib import contextmanager
from pathlib import Path
import json
import re
import time
import convert
import generate

def adapters():
    for meta in sorted(Path("adaptery").glob("e*-z*/*/adapter_config.json")):
        convert.adapter(meta.parent)

def questions():
    rows=json.loads(Path("questions.json").read_text())
    assert len(rows)==len(set(r['id'] for r in rows))==158
    for q in rows:
        old=q['name']
        sub=re.compile(r"\b"+re.escape(old)+r"(?=\s*\()")
        q['name']="Solve"
        q['signature'],n=sub.subn("Solve",q['signature'])
        assert n==1
        q['text']=sub.sub("Solve",q["text"])
    return rows

original_inputs=generate.inputs
def inputs(which):
    if which=="solve":
        return [(q['id'],generate.prompt(q['signature'],q['text'],True)) for q in questions()]
    if which.startswith("recheck_"):
        return original_inputs(which[8:])
    return original_inputs(which)

def main():
    Path("evidence").mkdir(exist_ok=True)
    Path("weights").mkdir(exist_ok=True)
    action=sys.argv[1]
    if action=="adapters":
        adapters()
        return
    generate.inputs=inputs
    assert action in ("probe","clock","recheck","exam","solve")
    for arm in sys.argv[2:]:
        assert arm in generate.ALL or arm in ("U1w-z4","U1w-z5","U1w-z6")
        tests=[action]
        if action in ("clock","recheck"):
            assert arm in ("M0","U1-z4")
            tests=["znane","nowe"] if arm=="M0" else ["nowe"]
            if action=="recheck":
                tests=["recheck_"+x for x in tests]
        if all(Path(f"evidence/{t}.{arm}.stat.json").exists() for t in tests):
            continue
        os.environ["LLAMA_ARG_N_GPU_LAYERS"]="all"
        start=time.monotonic()
        print("START",action,arm,time.strftime("%FT%TZ",time.gmtime()),flush=True)
        with generate.engine(arm,16,4) as (tok,lora):
            # Refuse silent CPU fallback. Check both device allocations and live server logs.
            log=Path(f"evidence/{arm}.server.log").read_text(errors="replace")
            smi=subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.used","--format=csv,noheader,nounits"],text=True)
            assert "RTX 5090" in smi and int(smi.strip().split(",")[-1])>=800, smi
            assert "CUDA" in log or "cuda" in log, "No CUDA information in server log"
            print("READY",arm,round(time.monotonic()-start,3),smi.strip(),flush=True)
            for test in tests:
                generate.run(arm,test,tok,lora,16,4)
        print("END",action,arm,round(time.monotonic()-start,3),flush=True)

if __name__=="__main__":
    main()

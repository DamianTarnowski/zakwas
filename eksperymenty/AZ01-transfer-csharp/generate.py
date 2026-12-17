"""Real generation on the Azure host only. Separate outputs for the speed test and blind exam."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.request
from tokenizers import Tokenizer

CORE = ["M0"] + [f"{v}-z{i}" for i in [4,5,6] for v in ("U0","U1")] + [f"UG-z{i}" for i in [1,2,3]]
MORE = [f"{v}-z{i}" for i in [4,5,6] for v in ("D","G1")]
ALL = CORE + MORE + ["3B"]
PORT = 18091
T0 = "<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n<|im_start|>user\n"
T1 = "<|im_end|>\n<|im_start|>assistant\n"
LIMIT = 320


def prompt(sig, desc, exam):
    libs = "System, System.Linq, System.Collections.Generic and System.Text"
    if exam:
        libs = "System, System.Numerics, System.Diagnostics, System.Collections.Generic, System.Linq, System.Text and System.Security.Cryptography"
    fence = chr(96)*3
    return (T0 + f"Write a C# method with exactly this signature:\n\n{sig}\n\n{desc}\n\n"
            f"Reply with the method only, in a single {fence}csharp code block. Do not add a class, a Main method, "
            f"using directives or any explanation. {libs} are already imported." + T1)


def api(suffix, payload=None, timeout=300):
    data = json.dumps(payload).encode() if payload is not None else None
    address = f"http://127.0.0.1:{PORT}/" + suffix
    with urllib.request.urlopen(urllib.request.Request(address, data=data, headers={"Content-Type":"application/json"}),timeout=timeout) as response:
        return json.load(response)


def atomic(path, value):
    tmp = path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False)+"\n")
    tmp.replace(path)


@contextmanager
def engine(arm, par, threads):
    size = "3B" if arm == "3B" else "1.5B"
    tok = Tokenizer.from_file(f"hf/{size}/tokenizer.json")
    cmd = ["./bin/llama-server", "-m",f"weights/{size}.gguf", "-c",str(2048*par),"-np",str(par),
           "-t",str(threads),"-tb",str(threads),"-b","1024","-ub","512","-cram","0","-kvu",
           "--host","127.0.0.1","--port",str(PORT),"--no-webui","--no-warmup"]
    adapted = arm not in ("M0","3B")
    if adapted:
        cmd.extend(["--lora", f"weights/{arm}.gguf"])
    with open(f"evidence/{arm}.server.log","a") as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT,
                                env={**os.environ,"LD_LIBRARY_PATH":str(Path("bin").resolve())})
        try:
            for _ in range(500):
                if proc.poll() is not None:
                    raise RuntimeError(f"server exited {proc.returncode}, see {log.name}")
                try:
                    if api("health",timeout=1).get("status") == "ok":
                        break
                except OSError:
                    pass
                time.sleep(.2)
            else:
                raise TimeoutError("health check")
            adapters = api("lora-adapters")
            assert len(adapters) == int(adapted), adapters
            if adapted:
                assert arm+".gguf" in str(adapters) and adapters[0]["scale"] == 1, adapters
            yield tok, adapters
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=12)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


def inputs(which):
    if which == "exam":
        rows = json.loads(Path("questions.json").read_text())
        assert len(rows)==158 and all(set(q)=={"id","name","signature","text"} for q in rows)
        return [(q["id"], prompt(q["signature"],q["text"],True)) for q in rows]
    if which == "probe":
        return [(f"double_{i}", prompt("public static int Solve(int x)", f"Return x plus {i}.", False)) for i in range(2,18)]
    rows = [json.loads(line) for line in Path(f"e05/test-{which}.zadania.jsonl").read_text().splitlines()]
    assert len(rows)=={"znane":360, "nowe":180}[which]
    return [(x["id"],prompt(x["sygnatura"],x["opis"],False)) for x in rows]


def generate(item):
    key, ids = item
    assert ids[0] == 151644 and ids.count(151645) == 2 and len(ids)+LIMIT < 2048
    request = dict(prompt=ids,n_predict=LIMIT,temperature=0,seed=0,cache_prompt=False,stream=False,
                   return_tokens=True,samplers=["temperature"],repeat_penalty=1.0,stop=["<|endoftext|>"])
    r = api("completion",request,timeout=600)
    assert not r["truncated"] and r["stop_type"] in {"limit","eos","word"}
    assert r["tokens_evaluated"] == len(ids), (key, r["tokens_evaluated"], len(ids))
    assert 0 < r["tokens_predicted"] <= LIMIT
    return dict(id=key, text=r["content"], generated=r["tokens_predicted"], input=len(ids),
                stop=r["stop_type"], tokens=r.get("tokens"), prompt_hash=hashlib.sha256(json.dumps(ids).encode()).hexdigest())


def run(arm, which, tok, adapters, par, threads):
    path = Path("evidence")/f"{which}.{arm}.jsonl"
    prev = {v["id"]:v for v in map(json.loads, path.read_text().splitlines())} if path.exists() else {}
    tasks = inputs(which)
    assert set(prev) <= {k for k,_ in tasks} and len(tasks)==len(set(k for k,_ in tasks))
    summary = path.with_suffix(".stat.json")
    if len(prev)==len(tasks) and summary.exists():
        print(f"already done {arm} {which}", flush=True)
        return
    if which in ("znane","nowe") and prev:
        raise RuntimeError("partial timing run cannot be combined")
    started = time.monotonic()
    work = [(k,tok.encode(s,add_special_tokens=False).ids) for k,s in tasks if k not in prev]
    done = dict(prev)
    with path.open("a",encoding="utf-8") as f, ThreadPoolExecutor(max_workers=par) as pool:
        futures = [pool.submit(generate,x) for x in work]
        for fut in as_completed(futures):
            v = fut.result()
            done[v["id"]] = v
            f.write(json.dumps(v,ensure_ascii=False)+"\n")
            f.flush()
            if len(done)%32 == 0:
                print(f"{arm} {which}: {len(done)}/{len(tasks)} {time.monotonic()-started:.1f}s",flush=True)
    elapsed = time.monotonic()-started
    stats = dict(arm=arm,which=which,elapsed=round(elapsed,3),resumed=len(prev),n=len(done),
                 n_input=sum(v["input"] for v in done.values()),n_generated=sum(v["generated"] for v in done.values()),
                 capped=sum(v["stop"]=="limit" for v in done.values()),slots=par,threads=threads,adapters=adapters)
    assert len(done)==len(tasks)
    atomic(summary, stats)
    print("DONE", json.dumps(stats),flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=["probe","timing","exam","nowe"])
    parser.add_argument("arms",nargs="+",choices=ALL)
    parser.add_argument("--par",type=int,default=16)
    parser.add_argument("--threads",type=int,default=4)
    a=parser.parse_args()
    Path("evidence").mkdir(exist_ok=True)
    for arm in a.arms:
        print("loading",arm,a.phase,time.strftime("%FT%TZ",time.gmtime()),flush=True)
        with engine(arm,a.par,a.threads) as (tok, adapters):
            for which in (["znane","nowe"] if a.phase=="timing" else [a.phase]):
                run(arm,which,tok,adapters,a.par,a.threads)


if __name__=="__main__":
    main()

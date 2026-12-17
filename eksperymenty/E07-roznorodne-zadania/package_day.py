"""Build disjoint, allowlisted host bundles from a clean worktree. No credentials."""
import argparse
import ast
import hashlib
import io
from pathlib import Path
import tarfile
from schema_day import sha, OWNER

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
RUN = PROJECT / "runs/e07"
OLD = PROJECT.parent / "zakwas-runpod/runs"
AZ = HERE.parent / "AZ01-transfer-csharp"
RP1 = HERE.parent / "RP01-5090"
RP3 = HERE.parent / "RP03-budzet-nauczyciela"
RP6 = HERE.parent / "RP06-mbpp-csharp"
RP8 = HERE.parent / "RP08-porownanie-kolekcji"
RP10 = HERE.parent / "RP10-niezalezne-linie"


def put(tar,name,raw):
    f = tarfile.TarInfo(name)
    f.mode = 0o600
    f.size = len(raw)
    tar.addfile(f,io.BytesIO(raw))


def adapt_inference():
    # Identical generator flags to RP01 and RP10 for small models.
    text = (AZ/"generate.py").read_text(encoding="utf-8")
    for a,b in [
        ("on the Azure host only","for the E07 worker"),
        ('"--no-webui","--no-warmup"','"--no-webui","--no-warmup","-ngl","all","-lv","4"'),
        ('str(Path("bin").resolve())}', 'str(Path("bin").resolve())+":"+os.environ.get("LD_LIBRARY_PATH","")}'),
        ('f"weights/{size}.gguf"', '("weights/14B.gguf" if arm=="Q14" else f"weights/{size}.gguf")'),
        ('str(2048*par)', 'str((1280 if arm=="Q14" else 2048)*par)'),
        ('adapted = arm not in ("M0","3B")','adapted = arm not in ("M0","3B","Q14")')]:
        assert text.count(a) == 1
        text = text.replace(a,b)
    return text.encode()


def sources(which):
    files = [HERE/"schema_day.py"]
    extras = {}
    if which in ("smoke","judge"):
        files += [HERE/"bench_day.py", AZ/"judge.py", RP1/"score.py", RP1/"stand.py",
                  RP6/"compiler.py", RP8/"structural.py", RP8/"CollectionChecks.cs", RP10/"confirm.py"]
        if which == "judge":
            files += [HERE/"data_day.py",HERE/"deliver_day.py",HERE.parent/"E09-domieszka/sampling_day.py"]
        for name in ("questions.json","checks.json","mbpp-questions.json","mbpp-checks.json","invalid.json"):
            folder = OLD / ("rp01/azure-reference" if name in ("questions.json","checks.json") else "rp06")
            extras[name] = (folder/name).read_bytes()
    else:
        assert which == "gpu"
        files += [HERE.parent/"E09-domieszka/sampling_day.py", AZ/"convert.py", RP3/"study.py", RP3/"train.py", RP3/"budget.py", RP3/"audit.py",
                  RP10/"learn.py", RP10/"protocol.py", HERE/"gpu_day.py", HERE/"train_day.py",
                  HERE/"archive_day.py", HERE/"start_day.sh",RP3/"environment.sh"]
        extras["generate.py"] = adapt_inference()
        extras["tokenizer.sha256"] = (OLD/"rp01/block-all/rp03/evidence/tokenizer.sha256").read_bytes()
        extras[".rp-owner"] = (OWNER+"\n").encode()
    for path in files:
        assert path.name not in extras
        extras[path.name] = path.read_text(encoding="utf-8").encode()
    return extras


def pack(which):
    path = RUN / (which+".tgz")
    files = sources(which)
    with tarfile.open(path,"w:gz") as tar:
        manifest = []
        for name,raw in sorted(files.items()):
            if name.endswith(".py"):
                ast.parse(raw)
            put(tar,name,raw)
            manifest.append(hashlib.sha256(raw).hexdigest()+"  "+name+"\n")
        put(tar,which+".sha256","".join(manifest).encode())
    print(sha(path),path.name,len(files),flush=True)


def narrow(line):
    # Only tensors and LoRA config for the nine relevant models. No other RP10 data.
    from schema_day import load, dump
    assert 11 <= line <= 20
    manifest = {s[66:]:s[:64] for s in (RP10/"sumy.txt").read_text().splitlines() if s and not s.startswith("#")}
    name = f"L{line}-adapters.tar"
    src = OLD/"rp10"/name
    meta = OLD/"rp10"/f"L{line}-training.json"
    assert sha(meta) == manifest["runs/rp10/"+meta.name]
    data = load(meta)
    assert data["archive"] == manifest["runs/rp10/"+name] == sha(src)
    path = RUN / f"prior{line}.tar"
    allowed = {f"{arm}r{r}" for arm in ("U0","U1","D") for r in (1,2,3)}
    with tarfile.open(src,"r:") as tf, tarfile.open(path,"w",format=tarfile.GNU_FORMAT) as tar:
        hashes = {}
        for tag in sorted(allowed):
            key = f"{tag}-z{line}"
            d = data["models"][key]
            assert d["seed"] == 100*line+int(tag[-1])
            for file in ("adapter_config.json","adapters.safetensors"):
                f = tf.getmember(f"rp10/L{line}/adaptery/data-z{line}/{tag}/{file}")
                assert f.isfile() and f.size < 37_100_000
                raw = tf.extractfile(f).read()
                if file.endswith("safetensors"):
                    assert hashlib.sha256(raw).hexdigest() == d["weights_sha256"]
                put(tar,tag+"/"+file,raw)
            hashes[key] = {k:d[k] for k in ("weights_sha256","gguf_sha256")}
        put(tar,"hashes.json",dump(hashes).encode())
    print(sha(path),path.name,flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle",choices=("smoke","judge","gpu","prior"))
    ap.add_argument("line",type=int,nargs="?")
    opt = ap.parse_args()
    RUN.mkdir(parents=True,exist_ok=True)
    if opt.bundle == "prior":
        narrow(opt.line)
    else:
        pack(opt.bundle)

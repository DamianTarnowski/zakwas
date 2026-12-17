"""Verify every expected tensor, schedule, training and reference on the receiving side."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import math
import tarfile
from schema_day import OWNER, load, split, roster, name, tag, train_seed, sha, store, OUT, REP


def index(job):
    kind,z = split(job)
    assert kind in ("test","mix","four","eight")
    root = Path("work")/job
    listing = {}
    for a,r,_ in roster(job):
        model = name(a,r,z)
        path = root/f"adaptery/data-z{z}"/tag(a,r)
        listing[str(path/"adapter_config.json")] = ("config",model)
        listing[str(path/"adapters.safetensors")] = ("weights",model)
        listing[str(root/"evidence"/(model+".stat.json"))] = ("info",model)
        p = "W" if a=="W" else str(r)
        listing[str(root/"evidence"/f"schedule-{p}.json")] = ("plan",p)
    return {k.replace(chr(92),"/"):v for k,v in listing.items()}


def build(job):
    assert Path(".rp-owner").read_text().strip()==OWNER
    files = index(job)
    path = OUT/(job+".tar")
    if not path.exists():
        temp = path.with_suffix(".creating")
        with tarfile.open(temp,"w:",format=tarfile.GNU_FORMAT) as tar:
            for key in sorted(files):
                f = Path(key)
                assert f.is_file() and not f.is_symlink() and f.resolve()==Path.cwd()/f
                tar.add(f,arcname=key,recursive=False)
        temp.replace(path)
    print("sealed",job,sha(path),flush=True)


def check_tensor(source,size):
    assert 36_900_000<size<37_100_000
    h = hashlib.sha256()
    block = source.read(8)
    width = int.from_bytes(block,"little")
    assert 0<width<100000
    hdr = source.read(width)
    tensors = json.loads(hdr)
    assert len(tensors)==392
    position = 0
    for v in sorted(tensors.values(),key=lambda x:x["data_offsets"][0]):
        i,j = v["data_offsets"]
        m,n = v["shape"]
        assert i==position and j-i==4*m*n and 8 in (m,n) and v["dtype"]=="F32"
        position = j
    assert position+width+8 == size
    h.update(block+hdr)
    while part:=source.read(1024**2):
        h.update(part)
    return h.hexdigest()


def check(job,path,expected):
    kind,z = split(job)
    assert sha(path)==expected
    required = index(job)
    filehash = {}
    metadata = {}
    plans = {}
    with tarfile.open(path,"r|") as tf:
        for f in tf:
            cat,key = required.pop(f.name)
            assert f.isfile() and not f.issparse()
            src = tf.extractfile(f)
            if cat=="weights":
                filehash[key] = check_tensor(src,f.size)
            else:
                assert f.size<3_000_000
                raw = src.read()
                v = json.loads(raw)
                if cat=="plan":
                    plans[key] = (hashlib.sha256(raw).hexdigest(),v)
                elif cat=="info":
                    metadata[key] = v
                else:
                    assert v==dict(fine_tune_type="lora",num_layers=28,lora_parameters=dict(rank=8,scale=20.,dropout=0.))
    assert not required and set(filehash)==set(metadata) and len(metadata)==len(roster(job))
    records = {}
    init = {}
    for a,r,_ in roster(job):
        key = name(a,r,z)
        v = metadata[key]
        checksum,plan = plans["W" if a=="W" else str(r)]
        assert v["plan_sha256"]==checksum and filehash[key]==v["weights_sha256"]
        assert (v["tag"],v["arm"],v["repeat"],v["z"])==(key,a,r,z)
        assert v["seed"]==plan["seed"]==train_seed(a,z,r) and plan["z"]==z and plan["rep"]==r
        assert v["lr"]==1e-5 and v["batch"]==8 and v["trainable"]==9232384
        assert v["initial"]!=v["trained"] and init.setdefault(r,v["initial"])==v["initial"]
        n = v["steps"]
        assert len(v["loss"])==n==plan["steps"][a] and all(math.isfinite(x) for x in v["loss"])
        if kind in ("test","mix"):
            assert n==(240 if a=="D" else 120)
        else:
            assert 0<n<=(1200 if a=="X8" else 480)
        g = plan["groups"][a]
        assert len(g["pad"])==len(g["batches"])==n and 8*sum(g["pad"])==v["padded"]
        assert all(len(b)==len(set(b))==8 for b in g["batches"])
        freq = Counter(i for b in g["batches"] for i in b)
        assert set(freq)==set(range(v["data_n"])) and v["data_n"]==g["n"]
        assert [0]+[sum(k==j for k in freq.values()) for j in range(1,max(freq.values())+1)]==g["frequencies"]
        assert g["actual"]==[8*n,v["n_prompts"],v["n_labels"]]
        records[key] = {k:v[k] for k in ("arm","seed","repeat","steps","wall_training","preparation","export",
                "n_prompts","n_labels","padded","peak_bytes","weights_sha256","gguf_sha256","data_n","plan_sha256")}
        records[key].update(raw=g["raw"],replaced=g["replaced"],frequencies=g["frequencies"],
                            fallback=g.get("fallback",False),loss_last=v["loss"][-1])
        if kind=="mix":
            assert all(max(b[:6])<g["core_n"]<=min(b[6:]) for b in g["batches"])
            records[key].update(core_n=g["core_n"],mix_n=g["mix_n"],selected=g["selected"],
                                draws=[g["selected"][i-g["core_n"]] for b in g["batches"] for i in b[6:]])
            assert len(records[key]["draws"])==240
    if kind=="test":
        for r in REP:
            g = plans[str(r)][1]["groups"]
            assert g["U0"]["actual"]==g["U1"]["actual"]==g["U0"]["target"]==g["U1"]["target"]
            assert g["U0"]["pad"]==g["U1"]["pad"]
            assert g["D"]["target"]==[x*2 for x in g["U0"]["actual"]]
            assert g["D"].get("fallback") or g["D"]["actual"]==g["D"]["target"]
    if kind=="mix":
        for r in REP:
            g = plans[str(r)][1]["groups"]
            assert [b[:6] for b in g["M"]["batches"]]==[b[:6] for b in g["K"]["batches"]]
    return dict(job=job,archive=expected,models=records)


def cleanup(job,h):
    assert Path(".rp-owner").read_text().strip()==OWNER
    kind,z = split(job)
    assert kind in ("test","mix","four","eight","wide")
    flag = Path("evidence")/(job+".removed")
    if flag.exists():
        assert flag.read_text().strip()==h
        return
    if kind=="wide":
        src = Path("incoming")/f"prior{z}.tar"
        assert sha(src)==h
        assert all((OUT/f"{mode}{z}.json.gz").is_file() for mode in ("old","wide"))
        files = [src]
        for a,r,_ in roster(f"old{z}"):
            files.append(Path(f"prior/data-z{z}")/tag(a,r)/"adapters.safetensors")
            files.append(Path("weights")/(name(a,r,z)+".gguf"))
    else:
        src = OUT/(job+".tar")
        assert sha(src)==h and (OUT/(job+".json.gz")).is_file()
        files = [src] + [Path(k) for k,(typ,_) in index(job).items() if typ=="weights"]
        files.extend(Path("weights")/(name(a,r,z)+".gguf") for a,r,_ in roster(job))
    assert all(f.resolve()==Path.cwd()/f and f.is_file() and not f.is_symlink() for f in files)
    for f in files:
        f.unlink()
    store(flag,h+"\n")
    print("removed verified transfer copies",job,len(files),flush=True)


if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("job")
    ap.add_argument("--clean")
    op = ap.parse_args()
    if op.clean:
        cleanup(op.job,op.clean)
    else:
        build(op.job)

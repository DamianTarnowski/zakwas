"""RP03 and RP04. Transfer plain response text and identifiers, never external executables."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

OLD=["M0"]+[f"{v}-z{z}" for z in range(4,7) for v in ("U0","U1","D","G1","U1w")]+[f"UG-z{z}" for z in (1,2,3)]
TYPES={"znane":360,"nowe":180}


def new(rep,third=False):
    if third:
        return [f"{v}r{rep}-z{z}" for z in range(4,7)
                for v in ["C0","C1","C2","CD","CB"]+(["CW"] if rep==1 else [])]
    return [f"{v}r{rep}-z{z}" for z in range(4,7)
            for v in ["B2","S2","B4","S4"]+(["W"] if rep==1 else [])]


def extract(root,arm,part,repeat):
    tag=("recheck_" if repeat else "")+part+"."+arm
    f=root/f"{tag}.jsonl"
    v=json.loads(f.with_suffix(".stat.json").read_bytes())
    rows=[json.loads(line) for line in f.read_bytes().splitlines()]
    assert len(rows)==len(set(r["id"] for r in rows))==v["n"]==TYPES[part]
    assert not v["resumed"] and v["slots"]==16 and v["arm"]==arm and v["threads"]==4
    assert (not v["adapters"] if arm=="M0" else len(v["adapters"])==1 and
            v["adapters"][0]["scale"]==1 and v["adapters"][0]["path"].endswith(arm+".gguf"))
    assert v["n_generated"]==sum(r["generated"] for r in rows)
    assert v["n_input"]==sum(r["input"] for r in rows)
    return rows


def prepare(root,rep,reference,out,third=False):
    assert not (third and rep==0)
    expected={part:{r["id"]:r["prompt_hash"] for r in extract(reference,"M0",part,False)} for part in TYPES}
    source=root if rep==0 else root/("rp05" if third else "rp03")
    entries=OLD if rep==0 else new(rep,third)
    n=0
    with gzip.open(out,"xt",encoding="utf-8",newline="\n") as dest:
        for repeat in ([False,True] if rep==0 else [False]):
            for arm in (["M0","U1-z4"] if repeat else entries):
                for part in TYPES:
                    if repeat and arm=="U1-z4" and part!="nowe":continue
                    rows=extract(source/"evidence",arm,part,repeat)
                    assert {r["id"]:r["prompt_hash"] for r in rows}==expected[part]
                    for r in rows:
                        assert isinstance(r["text"],str) and len(r["text"])<65536
                        assert 0<r["generated"]<=320
                        dest.write(json.dumps(dict(id=r["id"],part=part,arm=("again-" if repeat else "")+arm,
                            tekst=r["text"],tokeny=r["generated"]))+"\n")
                        n+=1
    assert n==540*len(entries)+(720 if rep==0 else 0)
    print(n,"lines, all input tokens matched by SHA-256")
    print(hashlib.sha256(out.read_bytes()).hexdigest()+"  "+out.name)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=Path)
    ap.add_argument("rep",type=int,choices=(0,1,2,3))
    ap.add_argument("reference",type=Path)
    ap.add_argument("out",type=Path)
    ap.add_argument("--third",action="store_true")
    opt=ap.parse_args()
    prepare(opt.root,opt.rep,opt.reference,opt.out,opt.third)

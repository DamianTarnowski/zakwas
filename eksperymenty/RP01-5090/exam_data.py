"""Controller. Check arm, question and prompt identity and reserialize ONLY the response data."""
import argparse
import io
import hashlib
import json
from pathlib import Path
import re
import tarfile

CORE=["M0"]+[f"{v}-z{i}" for i in [4,5,6] for v in ("U0","U1")]+[f"UG-z{i}" for i in [1,2,3]]
MORE=[f"{v}-z{i}" for v in ("G1","D","U1w") for i in [4,5,6]]+["3B"]
ALL=CORE+MORE


def lines(path):
    rows=[json.loads(line) for line in path.read_bytes().splitlines()]
    rv={v["id"]:v for v in rows}
    assert len(rv)==len(rows)
    return rv


def check(root,mode):
    keys=[q["id"] for q in json.loads((root.parent/"azure-reference/questions.json").read_bytes())]
    assert len(set(keys))==len(keys)==158
    prompts={}
    records={}
    for folder in ("named","solve","detail"):
        kind="solve" if folder=="solve" else "exam"
        source=root/"detail/evidence" if folder=="detail" else root/"evidence"
        which=CORE if folder=="detail" or mode=="core" else ALL
        for arm in which:
            res=source/f"{kind}.{arm}.jsonl"
            rows=lines(res)
            stat=json.loads(res.with_suffix(".stat.json").read_bytes())
            assert set(rows)==set(keys) and stat["n"]==158 and not stat["resumed"]
            assert stat["which"]==kind and stat["arm"]==arm and stat["slots"]==16
            assert bool(stat["adapters"])==(arm not in ("M0","3B"))
            assert stat["n_generated"]==sum(v["generated"] for v in rows.values())
            assert stat["n_input"]==sum(v["input"] for v in rows.values())
            assert stat["capped"]==sum(v["stop"]=="limit" for v in rows.values())
            for key,v in rows.items():
                assert v["prompt_hash"]==prompts.setdefault((kind,key),v["prompt_hash"])
                assert re.fullmatch(r"[a-f0-9]{64}",v["prompt_hash"])
                assert isinstance(v["text"],str) and len(v["text"])<65536 and 1<=v["generated"]<=320
            if mode=="more" and arm in CORE:continue
            records[f"{folder}/evidence/exam.{arm}.jsonl"]=[
                dict(id=k,text=rows[k]["text"],prompt_hash=rows[k]["prompt_hash"]) for k in keys]
    print(len(records),"files with",len(records)*158,"replies, matching prompt hashes")
    return records


def pack(root,mode):
    records=check(root,mode)
    path=root.parent/f"for-judge-{mode}.tgz"
    assert not path.exists()
    with tarfile.open(path,"w:gz") as archive:
        for name,rows in records.items():
            body=b"".join((json.dumps(v,ensure_ascii=True)+"\n").encode() for v in rows)
            info=tarfile.TarInfo(name)
            info.size=len(body)
            info.mode=0o600
            archive.addfile(info,io.BytesIO(body))
    print(hashlib.sha256(path.read_bytes()).hexdigest()+"  "+path.name)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("run",type=Path)
    ap.add_argument("mode",choices=("core","more","all"))
    args=ap.parse_args()
    pack(args.run,args.mode)

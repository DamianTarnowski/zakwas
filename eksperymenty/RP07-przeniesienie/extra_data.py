"""RP07. Validate filenames and input hashes against the original baseline."""
from pathlib import Path
import argparse
import gzip
import json
import hashlib

def arms(series):
    assert series in ("rp03","rp05")
    options,ref=(["B2","S2","B4","S4"],"W") if series=="rp03" else (["C0","C1","C2","CD","CB"],"CW")
    return [f"{a}r{r}-z{z}" for a in options+[ref] for z in range(4,7) for r in (1,2,3) if a!=ref or r==1]


def pack(series,source,baseline,target):
    prompts={v["id"]:v["prompt_hash"] for v in map(json.loads,baseline.read_bytes().splitlines())}
    assert len(prompts)==158
    names=arms(series)
    assert len(set(names))==len(names)==(39 if series=="rp03" else 48)
    with gzip.open(target,"xt",encoding="utf-8",newline="\n") as out:
        for name in names:
            path=source/f"exam.{name}.jsonl"
            rows=[json.loads(line) for line in path.read_bytes().splitlines()]
            stat=json.loads(path.with_suffix(".stat.json").read_bytes())
            assert {r["id"]:r["prompt_hash"] for r in rows}==prompts
            assert len(rows)==stat["n"]==158 and not stat["resumed"]
            assert stat["slots"]==16 and stat["which"]=="exam" and stat["arm"]==name
            assert len(stat["adapters"])==1 and Path(stat["adapters"][0]["path"]).name==name+".gguf" and stat["adapters"][0]["scale"]==1.0
            assert stat["n_generated"]==sum(r["generated"] for r in rows)
            for row in rows:
                assert isinstance(row["text"],str) and len(row["text"])<65536 and 0<row["generated"]<=320
                out.write(json.dumps(dict(arm=name,id=row["id"],text=row["text"]))+"\n")
    print(hashlib.sha256(target.read_bytes()).hexdigest()+"  "+target.name)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("series",choices=("rp03","rp05"))
    for name in ("source","baseline","target"):ap.add_argument(name,type=Path)
    opt=ap.parse_args()
    pack(opt.series,opt.source,opt.baseline,opt.target)

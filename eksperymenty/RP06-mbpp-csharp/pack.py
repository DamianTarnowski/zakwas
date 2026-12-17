"""Controller. Require one completion per arm per prompt and the same token inputs."""
import gzip
import json
import hashlib
from pathlib import Path
import argparse

def main(folder,questions,out,names):
    assert hashlib.sha256(questions.read_bytes()).hexdigest()=="f09e36ff396a45751bca135c49e92b96c7781b2332538e465c29f4c4fb575005"
    keys={r["id"] for r in json.loads(questions.read_bytes())}
    assert len(keys)==386 and len(names)==len(set(names))==20
    prompts={}
    with gzip.open(out,"xt",encoding="utf-8",newline="\n") as dest:
        for arm in names:
            path=folder/f"mbpp.{arm}.jsonl"
            rows=[json.loads(line) for line in path.read_bytes().splitlines()]
            meta=json.loads(path.with_suffix(".stat.json").read_bytes())
            assert set(r["id"] for r in rows)==keys and len(rows)==meta["n"]==386
            assert meta["arm"]==arm and meta["which"]=="mbpp" and not meta["resumed"] and meta["slots"]==16
            if arm in ("M0","3B"):assert not meta["adapters"]
            else:
                assert len(meta["adapters"])==1 and meta["adapters"][0]["scale"]==1.0
                assert Path(meta["adapters"][0]["path"]).name==arm+".gguf"
            assert meta["n_generated"]==sum(r["generated"] for r in rows)
            assert meta["n_input"]==sum(r["input"] for r in rows)
            for row in rows:
                assert prompts.setdefault(row["id"],row["prompt_hash"])==row["prompt_hash"]
                assert 0<row["generated"]<=320 and len(row["text"])<65536
                dest.write(json.dumps(dict(id=row["id"],arm=arm,text=row["text"]))+"\n")
    print(hashlib.sha256(out.read_bytes()).hexdigest()+"  "+out.name)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    for name in ("folder","questions","out"):ap.add_argument(name,type=Path)
    ap.add_argument("names",nargs="+")
    a=ap.parse_args()
    main(a.folder,a.questions,a.out,a.names)

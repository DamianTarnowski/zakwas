"""Controller. Check all 22,800 observations and deliver only the code texts for the R620 judge."""
from pathlib import Path
import argparse
import hashlib
import gzip
import json

ARMS={"M0":"C0","G1":"C1","U1":"C2","D":"CD","U0":"CB"}


def seed(z,k,j):
    return int.from_bytes(hashlib.sha256(f"RP05-v1/{z}/{k}/{j}".encode()).digest()[:4],"little")%2147483647


def main(raw,pool,target):
    assert hashlib.sha256(pool.read_bytes()).hexdigest()=="2a1b089c85c5b95c1589353640d7ce86b7c54545304b225aa62b5f627de6ddc7"
    questions=[json.loads(line) for line in pool.read_bytes().splitlines()]
    total=0
    prompts={}
    with gzip.open(target,"xt",encoding="utf-8",newline="\n") as dest:
        for z,n in [(4,379),(5,374),(6,387)]:
            keys={q["id"] for q in questions if q["z"]==z}
            assert len(keys)==n
            for teacher,arm in ARMS.items():
                stem=f"z{z}-{teacher}"
                meta=json.loads((raw/f"{stem}.stat.json").read_bytes())
                replies=[json.loads(line) for line in (raw/f"{stem}.jsonl").read_bytes().splitlines()]
                assert len(replies)==meta["n"]==n*4 and meta["teacher"]==teacher and meta["z"]==z
                assert {(v["id"],v["proba"]) for v in replies}=={(k,j) for k in keys for j in range(4)}
                assert meta["arm"]==("M0" if teacher=="M0" else f"{teacher}-z{z}")
                assert meta["tokens"]==sum(v["tokeny"] for v in replies)
                assert meta["prompt_tokens"]==sum(v["input"] for v in replies)
                for v in replies:
                    assert v["seed"]==seed(z,v["id"],v["proba"])
                    assert v["prompt_hash"]==prompts.setdefault((z,v["id"]),v["prompt_hash"])
                    assert 0<v["tokeny"]<=320 and len(v["tekst"])<65536
                    row={key:v[key] for key in ["id","proba","tekst","tokeny","uciete"]}
                    dest.write(json.dumps(row|dict(z=z,arm=arm))+"\n")
                    total+=1
                print(z,teacher,"n",len(replies),"tokens",meta["tokens"],"seconds",round(meta["elapsed"],2),
                      "resumed",meta["resumed"])
    assert total==22800 and len(prompts)==1140
    print(hashlib.sha256(target.read_bytes()).hexdigest()+"  "+target.name)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("raw",type=Path)
    ap.add_argument("pool",type=Path)
    ap.add_argument("output",type=Path)
    opt=ap.parse_args()
    main(opt.raw,opt.pool,opt.output)

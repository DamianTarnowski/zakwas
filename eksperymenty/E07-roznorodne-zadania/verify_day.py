"""Verify nonstandard exits on R620 only, after official scoring, without altering verdicts."""
import time
from collections import Counter
from bench_day import locked,external,SEVEN,EIGHT,NINE,TMP
from schema_day import sha,load,rows,store,digest,dump,OUT


def verify():
    bad = {k:(c,s) for k,d,c,s in rows(TMP/"ext-verdicts.jsonl") if c in ("timeout","runtime")}
    items = {}
    counts = Counter()
    for folder in (SEVEN,NINE,EIGHT):
        for path in sorted(folder.glob("*/ext.jsonl")):
            root = path.parent
            done = load(root/"ext.done.json")
            raw = root/"answers.json.gz"
            assert done["verdicts"]==sha(path) and done["input"]==sha(raw)
            flags = {(v["arm"],v["rep"],v["id"]):v["kategoria"] for v in rows(path)
                     if v["kategoria"] in ("timeout","runtime")}
            if not flags:
                continue
            for v in load(raw)["answers"]:
                key = v["arm"],v["rep"],v["id"]
                if key in flags:
                    category = flags.pop(key)
                    k = digest(dump([v["part"],v["id"],v["tekst"]]))
                    assert category==bad[k][0]
                    counts[k]+=1
                    items[k]=v
            assert not flags
    assert set(items)==set(bad)
    print("repeat isolated",len(items),"unique",sum(counts.values()),"references",flush=True)
    old = [(v["state"],v["reason"],v.get("exit_code")) for v in rows(TMP/"worker-review.jsonl")]
    internal = {str(k):n for k,n in Counter(old).items()}
    assert all(state=="awaria" and code for state,reason,code in old)
    result = {}
    start = time.monotonic()
    def record(k,pair,extra):
        assert k not in result and pair[1] in ("pass","wrong","timeout","runtime","exception","excluded","empty","compile")
        result[k]=dict(before=bad[k][0],after=pair[1],references=counts[k])
        if len(result)%25==0:
            print("confirmed",len(result),round(time.monotonic()-start,1),flush=True)
    external(items,4,record)
    assert result.keys()==items.keys()
    total = Counter(v["before"]+"/"+v["after"] for v in result.values())
    print("status",dict(total),"internal",internal,flush=True)
    store(OUT/"exit-proof.json",dict(outcomes=result,internal=internal,summary=total,
                                     seconds=time.monotonic()-start))
    assert not any(v["after"]=="pass" for v in result.values())


if __name__=="__main__":
    with locked("ext"):
        verify()

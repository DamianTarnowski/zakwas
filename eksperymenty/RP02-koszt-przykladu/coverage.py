"""RP02. Retrospective coverage of the first accepted program, never best-of-k."""
import argparse
import hashlib
from collections import Counter
import itertools
import json
from pathlib import Path
from statistics import mean, stdev

ORDER = list(itertools.permutations(range(4)))
SIZES = (1, 2, 3, 4)
TEACHERS = ("M0", "G1")
N = 450


def manifest(root):
    here = Path(__file__).resolve().parent.parent
    files = [(here/"E04-uczen-nauczyciel-kod/sumy.txt", "wyniki/"),
             (here/"E05-powtorka-uczen-nauczyciel/sumy.txt", ""),
             (root/"dane/e04/sumy.txt", "dane/e04/")]
    expected = {}
    for file, prefix in files:
        for line in file.read_text(encoding="utf-8").splitlines():
            if line[64:66] == "  ":
                expected[prefix+line[66:]] = line[:64]
    return expected


def dataset(root):
    expected = manifest(root)
    verified = {}
    def read(rel, *, tasks=False):
        data = (root/rel).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        assert digest == expected[rel], rel
        verified[rel] = digest
        out = {}
        for line in data.splitlines():
            v = json.loads(line)
            key = v["id"] if tasks else (v["id"],v["proba"])
            assert key not in out
            out[key] = v
        return out
    groups = {}
    for seed in range(1,7):
        exp = "E04" if seed <= 3 else "E05"
        tasks = read(f"dane/{exp.lower()}/z{seed}-pulaB.zadania.jsonl", tasks=True)
        assert len(tasks) == len({t["skrot"] for t in tasks.values()}) == N
        data = {}
        for teacher in TEACHERS:
            prefix = f"wyniki/{exp}/z{seed}/pulaB-{teacher}.proby"
            candidates = read(prefix+".jsonl")
            short = read(prefix+".oceny.jsonl")
            wide = read(prefix+".szerzej.jsonl")
            trials = sorted({i for _,i in candidates})
            assert trials in ([0,1,2,3], [1,2,3,4])
            assert set(candidates) == set(short) == set(itertools.product(tasks,trials))
            assert set(wide) == {key for key,v in short.items() if v["dobrze"]}
            assert all(type(v["dobrze_szerzej"]) is bool and v["wejsc"]>0 for v in wide.values())
            assert all(type(v["dobrze"]) is bool for v in short.values())
            assert all(0<=v["tokeny"]==candidates[key]["tokeny"]<=320 for key,v in short.items())
            data[teacher] = {key:[
                (short[key,i]["dobrze"], wide.get((key,i),{}).get("dobrze_szerzej", False),
                 short[key,i]["tokeny"]) for i in trials] for key in tasks}
        groups[seed] = (tasks, data)
    assert len(verified) == 42
    return groups,verified


def evaluate(rows,k,order=(0,1,2,3)):
    selected = [rows[i] for i in order[:k]]
    first = next((i for i,v in enumerate(selected) if v[0]),None)
    stop = k if first is None else first+1
    return dict(correct=int(first is not None and selected[first][1]),
                accepted=int(first is not None),
                wasted=int(first is not None and not selected[first][1]),
                attempts=k, tokens=sum(x[2] for x in selected),
                stop_attempts=stop, stop_tokens=sum(x[2] for x in selected[:stop]))


def order_coverage(rows,k):
    # The first short-test success wins. The wide judge cannot change selection.
    return sum(next((int(rows[i][1]) for i in order[:k] if rows[i][0]),0)
               for order in ORDER)/len(ORDER)


def seed_summary(tasks,data):
    tables = {}
    solved = {}
    for teacher in TEACHERS:
        for k in SIZES:
            key = teacher+"-"+str(k)
            val = {task:evaluate(data[teacher][task],k) for task in tasks}
            solved[key] = {t:v["correct"] for t,v in val.items()}
            row = Counter()
            for v in val.values():
                row.update(v)
            assert row["correct"]+row["wasted"] == row["accepted"] <= N
            row["over_orders"] = sum(order_coverage(data[teacher][task], k) for task in tasks)
            row["over_orders"] = round(row["over_orders"],8)
            row["pct"] = 100*row["correct"]/N
            tables[key] = dict(row)
    result = {}
    for key in ("G1-1","G1-2","G1-3","G1-4"):
        delta = {t:solved[key][t]-solved["M0-4"][t] for t in tasks}
        counts = Counter(delta.values())
        diff = sum(delta.values())
        by_template = {}
        for name in sorted({v["szablon"] for v in tasks.values()}):
            values = [delta[t] for t,meta in tasks.items() if meta["szablon"]==name]
            by_template[name] = [len(values),sum(values)]
        assert sum(v[0] for v in by_template.values())==N
        assert diff == tables[key]["correct"]-tables["M0-4"]["correct"]
        result[key] = dict(win=counts[1],loss=counts[-1],delta=diff,pp=100*diff/N,
            by_template=by_template,
            permuted_pp=100*(tables[key]["over_orders"]-tables["M0-4"]["over_orders"])/N)
    return dict(arms=tables,vs_M0_4=result)

def aggregate(seeds):
    per_seed = [s["vs_M0_4"]["G1-2"] for s in seeds]
    changes = [r["pp"] for r in per_seed]
    names = sorted(set().union(*(set(r["by_template"]) for r in per_seed)))
    exclude = {}
    for name in names:
        values = []
        for r in per_seed:
            n,delta = r["by_template"].get(name, (0,0))
            values.append(100*(r["delta"]-delta)/(N-n))
        exclude[name] = mean(values)
    permuted = mean(r["permuted_pp"] for r in per_seed)
    avg, sd = mean(changes), stdev(changes)
    decision = "unresolved"
    for sign,label in [(1,"positive"),(-1,"negative")]:
        if (all(x*sign>0 for x in changes) and avg*sign>=3 and avg*sign>sd
                and all(v*sign>0 for v in exclude.values()) and permuted*sign>0):
            decision = label
    totals = {key:{metric:sum(s["arms"][key][metric] for s in seeds)
                   for metric in seeds[0]["arms"][key] if metric!="pct"}
              for key in seeds[0]["arms"]}
    return dict(decision=decision,mean_pp=avg,sd_pp=sd,per_seed_pp=changes,permuted_pp=permuted,
                omit_one_pp=exclude, totals=totals)


def main(root):
    groups,verified = dataset(root)
    result = {"sha256":verified}
    hashes = {}
    for exp,seeds in [("E05",[4,5,6]),("E04",[1,2,3])]:
        samples = {z:seed_summary(*groups[z]) for z in seeds}
        hashes[exp] = {t["skrot"] for z in seeds for t in groups[z][0].values()}
        assert len(hashes[exp])==N*3
        stats = aggregate(list(samples.values()))
        result[exp] = dict(seeds=samples,summary=stats)
        print(exp,stats["decision"], "mean, sd, perm, min omit, max omit",
              *(round(v,3) for v in [stats["mean_pp"],stats["sd_pp"],stats["permuted_pp"],
                                     min(stats["omit_one_pp"].values()),max(stats["omit_one_pp"].values())]))
        for z,s in samples.items():
            r=s["vs_M0_4"]["G1-2"]
            print(z,*[v["correct"] for v in s["arms"].values()],r["win"],r["loss"],round(r["pp"],3))
        for key,row in stats["totals"].items():
            print(key,*[row[f] for f in ("correct","accepted","wasted","tokens","stop_attempts","stop_tokens")])
    result["shared_hashes"] = len(hashes["E04"] & hashes["E05"])
    print("shared hashes",result["shared_hashes"])
    (root/"summary.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root",type=Path)
    main(ap.parse_args().root)

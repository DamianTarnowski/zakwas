"""Dodatkowe zliczenie z już ocenionych odpowiedzi B. Bez nowego przebiegu modeli."""
from collections import Counter
import itertools
from pathlib import Path
import math
import statistics as st
from schema_day import sha,load,store,rows,ROOT


def get(path):
    stamp = load(path/"int.done.json")
    assert stamp["verdicts"]==sha(path/"int.jsonl")
    assert sha(path/"answers.json.gz")==stamp["input"]
    ans = {(r["id"],r["proba"]):r for r in load(path/"answers.json.gz")["answers"] if r["part"]=="B"}
    events = {}
    for r in rows(path/"int.jsonl"):
        if r["part"]!="B":
            continue
        key = r["id"],r["proba"]
        assert key not in events and r["dobrze"]==(r["kategoria"]=="dobrze")
        v = ans.pop(key)
        assert v["tokeny"]==r["tokeny"]
        events[key] = (int(r["dobrze"]),v["tokeny"],v["seed"],v["prompt_hash"])
    assert not ans and len(events)==1800
    return events


def measure(table,policy,order):
    accepted = set()
    tokens = 0
    calls = 0
    for i,source in zip(order,policy):
        for k,r in table[source,i].items():
            if k not in accepted:
                tokens+=r[1]
                calls+=1
                if r[0]:
                    accepted.add(k)
    return accepted,calls,tokens


def main():
    report = {}
    for z in range(21,31):
        a,b = (get(ROOT/f"wyniki/E07/{job}{z}") for job in ("base","mentor"))
        assert a.keys()==b.keys() and all(a[k][2:]==b[k][2:] for k in a)
        table = {(s,i):{k:r for (k,j),r in data.items() if i==j}
                 for s,data in [("M",a),("G",b)] for i in range(4)}
        assert len(set.intersection(*(set(xs) for xs in table.values())))==450
        stats = {}
        original = {}
        for n in range(1,5):
            for chars in itertools.product("GM",repeat=n):
                policy = "".join(chars)
                solved,calls,tokens = measure(table,policy,range(n))
                potential = [measure(table,policy,order) for order in itertools.permutations(range(4),n)]
                original[policy] = solved
                stats[policy] = dict(solved=len(solved),calls=calls,tokens=tokens,
                                     tokens_if_all=sum(r[1] for i,s in enumerate(policy) for r in table[s,i].values()),
                                     order_avg=st.mean(len(s) for s,_,_ in potential),
                                     calls_avg=st.mean(c for _,c,_ in potential),
                                     tokens_avg=st.mean(t for _,_,t in potential))
        contrasts = {}
        for left,right in (("G","M"),("GGG","MMMM"),("GGGG","MMMM"),
                           ("GM","GG"),("GGM","GGG"),("GGGM","GGGG"),("MMMG","MMMM")):
            x,y = original[left],original[right]
            contrasts[left+"/"+right] = dict(both=len(x&y),left_only=len(x-y),right_only=len(y-x),neither=450-len(x|y))
        report[z] = dict(policies=stats,intersections=contrasts)
    total = {}
    for key in stats:
        total[key] = {field:sum(values["policies"][key][field] for values in report.values())
                      for field in stats[key]}
    for p in ("G","M","GG","GM","GGG","GGM","GGGG","GGGM","GGMM","MMMM","MMMG"):
        print(p, *[round(total[p][k],2) for k in ("solved","order_avg","calls","tokens","tokens_if_all")])
    for key in contrasts:
        a,b = key.split("/")
        delta = [v["policies"][a]["solved"]-v["policies"][b]["solved"] for v in report.values()]
        avgdiff = [v["policies"][a]["order_avg"]-v["policies"][b]["order_avg"] for v in report.values()]
        v = {field:sum(line["intersections"][key][field] for line in report.values()) for field in contrasts[key]}
        print(key,v,"difference",sum(delta),"wins",sum(d>0 for d in delta),
              "permuted",round(sum(avgdiff),2),"wins",sum(d>1e-8 for d in avgdiff))
    store(Path("outgoing/teacher-switch.json"),dict(totals=total,lines=report))


if __name__=="__main__":
    main()

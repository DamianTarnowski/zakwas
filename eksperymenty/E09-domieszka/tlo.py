"""Kontrola po RP10 przed E09. Czy wyrównywanie liczby tokenów zmienia ekspozycję na sortowanie?"""
from collections import Counter
import json
from pathlib import Path
import re
import sys
import tarfile


def counts():
    # Laptop. No tensors, code or test cases are extracted.
    project = Path(__file__).resolve().parents[2]
    sys.path.insert(0,str(project/"eksperymenty/E07-roznorodne-zadania"))
    from schema_day import sha,store
    root = project.parent/"zakwas-runpod/runs/rp10"
    sums = project/"eksperymenty/RP10-niezalezne-linie/sumy.txt"
    lookup = {s[66:]:s[:64] for s in sums.read_text().splitlines() if s and not s.startswith("#")}
    result = {}
    for z in range(11,21):
        path = root/f"L{z}-adapters.tar"
        assert sha(path)==lookup["runs/rp10/"+path.name]
        with tarfile.open(path,"r:") as tf:
            for rep in (1,2,3):
                v = json.load(tf.extractfile(f"rp10/L{z}/evidence/schedule-{rep}.json"))
                assert v["seed"]==100*z+rep and v["z"]==z
                for a in ("U0","U1"):
                    item = v["groups"][a]
                    freq = Counter(sum(item["batches"],[]))
                    assert sum(freq.values())==960 and set(freq)==set(range(item["n"]))
                    result[f"{a}-{z}-{rep}"] = [freq[i] for i in range(len(freq))]
    store(project/"runs/e07/prior-counts.json",result)


def check():
    # R620 in protected project work directory, after confirming the counts file.
    from bench_day import rp_rows,sprawdz
    from schema_day import load, SORT, store
    result = {}
    freqs = load("incoming/prior-counts.json")
    for a in ("U0","U1"):
        total = {"tablice":Counter(),"liczby":Counter(),"napisy":Counter()}
        for z in range(11,21):
            data = rp_rows(z,a+".train")
            weights = [freqs[f"{a}-{z}-{rep}"] for rep in (1,2,3)]
            assert all(len(w)==len(data) and sum(w)==960 for w in weights)
            for i,v in enumerate(data):
                group = v["szablon"].split("-")[0]
                text = sprawdz.wytnij_kod(v["odpowiedz"])
                sort = bool(SORT.search(text))
                distinct = bool(re.search(r"\bDistinct\s*\(",text))
                n = sum(w[i] for w in weights)
                total[group].update(n=1,sort=int(sort),distinct=int(distinct),both=int(sort and distinct),
                                    exposures=n,sort_exposures=n*sort,distinct_exposures=n*distinct)
        assert sum(v["exposures"] for v in total.values())==28800
        result[a] = total
    store("outgoing/previous-sorting.json",result)
    print(json.dumps(result))


if __name__=="__main__":
    assert sys.argv[1] in ("counts","check")
    (counts if sys.argv[1]=="counts" else check)()

"""Sprawdzenie opisowe po E09. Używa wyłącznie surowego kodu i już wydanych werdyktów."""
from collections import Counter
import csv
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"E07-roznorodne-zadania"))
from control_day import snippet
from schema_day import load,store,SORT,name,REP


def count(root):
    path = root/"e09"
    wanted = {k for k,v in load(path/"templates.json").items() if v=="tablice-3-drugi"}
    assert len(wanted)==20
    marks = {}
    with (path/"werdykty.csv").open("r",encoding="utf-8") as src:
        for record in csv.DictReader(src):
            if record["id"] in wanted:
                key = int(record["linia"]),record["wariant"],int(record["powtorzenie"]),record["id"]
                assert key not in marks and record["egzamin"]=="new"
                marks[key]=int(record["zaliczone"])
    assert len(marks)==1800
    matrix = Counter()
    unique = {"K":set(),"M":set()}
    for line in range(11,21):
        for file in (root/f"mix{line}.json.gz",root.parents[2]/"zakwas-runpod/runs/rp10"/f"L{line}-exam.json.gz"):
            for row in load(file)["answers"]:
                a = row["arm"]
                if a not in ("M","K","U1") or row["id"] not in wanted:
                    continue
                actual = marks.pop((line,a,row["rep"],row["id"]))
                sort = int(bool(SORT.search(snippet(row["tekst"]))))
                matrix[a,sort,actual]+=1
        data = load(root/f"in-mix{line}.json.gz")
        plans = load(root/f"mix{line}-training.json")["models"]
        for a in ("M","K"):
            for r in REP:
                for index in plans[name(a,r,line)]["draws"]:
                    task = data[a][index]
                    if "[]" in task["sygnatura"].split("(",1)[1] and SORT.search(snippet(task["odpowiedz"])):
                        unique[a].add(task["id"])
    assert not marks
    result = {}
    for a in ("M","K","U1"):
        result[a] = {f"sort{call}_pass{ok}":matrix[a,call,ok] for call in (0,1) for ok in (0,1)}
        assert sum(result[a].values())==600
    result["unique_array_examples_with_sort"] = {a:len(v) for a,v in unique.items()}
    return result


if __name__=="__main__":
    root = Path(sys.argv[1]).resolve()
    values = count(root)
    store(root/"e09/sort-check.json",values)
    print(values)

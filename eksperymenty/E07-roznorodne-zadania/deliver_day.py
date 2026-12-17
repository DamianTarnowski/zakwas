"""R620. Publish a reproducible verdict table with complete answer-to-score joins."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import io
import json
from pathlib import Path
import re
import statistics as st
from schema_day import (OWNER, OUT, DATA, REP, sha, load, store, split, dump, rows, roster, SORT,
                        verify_answers, HOLDOUT, SIZES, name)
from data_day import (saved, scores, target, expected, inputs, frozen, SEVEN, EIGHT, NINE)
from bench_day import (RP, PR, rp_rows, ten_test, sprawdz)


def read_job(job,prompts):
    folder = saved(job)
    details = load(folder/"generated.json")
    path = folder/"answers.json.gz"
    assert sha(path)==details["sha256"]
    raw = load(path)
    groups = expected(job)
    verify_answers(job,raw,groups)
    assert raw["stats"]==details["stats"]
    collect = {}
    ident = lambda v:(v["arm"],v["rep"],v["part"],v["id"],v["proba"])
    for lane in ("int","ext"):
        if not any((v["part"] in ("HE","MBPP"))==(lane=="ext") for v in raw["answers"]):
            continue
        info = load(folder/(lane+".done.json"))
        assert info["input"]==details["sha256"]
        details[lane] = info
        for row in scores(job,lane):
            k = ident(row)
            assert k not in collect and row["dobrze"]==(row["kategoria"] in ("pass","dobrze"))
            collect[k] = row
    for v in raw["answers"]:
        key = ident(v)
        match = collect[key]
        for field in ("tokeny","uciete"):
            assert match[field]==v[field]
        assert prompts.setdefault(v["id"],v["prompt_hash"])==v["prompt_hash"]
        if v["part"]=="new" and "tablice-3-" in v["id"]:
            match["sort"] = bool(SORT.search(sprawdz.wytnij_kod(v["tekst"])))
    assert len(collect)==len(raw["answers"])
    return list(collect.values()), details


def old_rp10(line,arm):
    items = rp_rows(line,"exam-scores")
    test = {v["id"]:(part,v["szablon"]) for part,qs in ten_test().items() for v in qs}
    result = []
    for r in ([0] if arm=="M0" else REP):
        answers = rp_rows(line,arm+(f"r{r}" if r else "")+"-test.answers")
        by_id = {q["id"]:q for q in answers}
        assert set(by_id)==set(test) and len(answers)==540
        marked = [q for q in items if q["arm"]==arm and q["rep"]==r]
        assert len(marked)==540 and {q["id"] for q in marked}==set(test)
        for q in marked:
            i = q["id"]
            q["part"],tpl = test[i]
            if tpl=="tablice-3-drugi":
                q["sort"] = bool(SORT.search(sprawdz.wytnij_kod(by_id[i]["tekst"])))
            result.append(q)
    return result


def groupings(lines):
    # Compute group membership independent of all student verdicts.
    info = frozen()
    q = inputs("public")
    train_ids = {i for z in lines for values in info["pools"][str(z)].values() for i in values}
    words = lambda text:set(re.findall("[a-z]+",text.lower()))
    docs = [words(v["opis"]) for v in q["all"] if v["id"] in train_ids]
    assert len(docs)==len(train_ids)
    groups = {}
    old = {"int","string","int[]"}
    for row in q["HE"]+q["MBPP"]:
        i = row["id"]
        sig = row["sygnatura"].strip()
        match = re.fullmatch(r"public\s+static\s+([^\s]+)\s+\w+\s*\((.*)\)",sig)
        simple = bool(match and match[1] in old and (
            not match[2].strip() or all(re.fullmatch(r"(?:int|string|int\[\])\s+@?\w+",param.strip())
                                         for param in match[2].split(","))))
        w = words(row["opis"])
        sim = max(len(w & d)/max(1,len(w | d)) for d in docs)
        groups[i] = dict(old_types=simple,similarity=sim)
    assert len(groups)==518
    low = set(sorted(groups,key=lambda i:(groups[i]["similarity"],i))[:259])
    for i,rec in groups.items():
        rec["least_similar"] = i in low
    store(SEVEN/"groups.json",groups)
    return groups


def material(lines):
    lookup = {q["id"]:q for q in rows(DATA/"kandydaci.jsonl")}
    data = {}
    for z in lines:
        items = {}
        for arm in ("G1","U0","U1","D","W"):
            selected = rows(SEVEN/f"L{z}"/f"{arm}.train.jsonl")
            lengths = [len(q["opis"]) for q in selected]
            codes = [len(q["odpowiedz"]) for q in selected]
            easy = [lookup[q["id"]]["latwosc"] for q in selected]
            items[arm] = dict(n=len(selected),mean_chars=st.mean(lengths),mean_answer_chars=st.mean(codes),
                              mean_ease=st.mean(easy),ease_quartiles=st.quantiles(easy,n=4))
        for job in ("base"+str(z),"mentor"+str(z)):
            scored = scores(job)
            for part in sorted({v["part"] for v in scored}):
                block = [v for v in scored if v["part"]==part]
                solved = {v["id"] for v in block if v["dobrze"]}
                key = "G1" if part=="A" else "U0" if job.startswith("base") else "U1"
                assert items[key]["n"]==len(solved)
                items[key]["teacher"] = dict(answers=len(block),tried=len({v["id"] for v in block}),
                                            accepted=sum(v["dobrze"] for v in block),solved=len(solved))
        data[z] = items
    store(SEVEN/"material.json",data)


def mixture(lines):
    output = {}
    for line in lines:
        z = line-10
        summary = load(NINE/f"mix{z}"/"training.json")
        for arm in ("K","M"):
            data = rows(NINE/f"L{z}"/(arm+".train.jsonl"))
            for rep in REP:
                model = name(arm,rep,z)
                stats = summary["models"][model]
                assert stats["mix_n"]==len(data) and len(stats["draws"])==240
                assert sorted(set(stats["draws"]))==stats["selected"]
                drawn = [data[i] for i in stats["draws"]]
                picked = [data[i] for i in stats["selected"]]
                def describe(items):
                    calls = [q for q in items if SORT.search(sprawdz.wytnij_kod(q["odpowiedz"]))]
                    array = lambda q:"[]" in q["sygnatura"].split("(",1)[1]
                    return dict(n=len(items),sort=len(calls),array=sum(map(array,items)),
                                sort_array=sum(map(array,calls)))
                output[model] = dict(draws=describe(drawn),distinct=describe(picked),available=describe(data))
    store(NINE/"material.json",output)


def manifest(root,preview=False):
    listing = []
    for p in sorted(root.rglob("*")):
        if p.name.startswith(".") or p==root/"sumy.txt" or not p.is_file():
            continue
        assert p.resolve()==p and not p.name.endswith(".part")
        listing.append(f"{sha(p)}  {p.relative_to(root).as_posix()}\n")
    # The final manifest closes an output to further writes. A working snapshot is kept in tmp.
    path = OUT/(root.name+"-preview.txt") if preview else root/"sumy.txt"
    store(path,"".join(listing))
    print("verified",root.name,len(listing),sha(path),flush=True)


def deliver(experiment,mode,preview=False):
    lines = target()
    base = {7:SEVEN,9:NINE,8:EIGHT}[experiment]
    assert (base/".owner").read_text().strip()==OWNER
    specifications = {}
    if experiment==7:
        groupings(lines)
        material(lines)
        specifications["zero0"] = ("M0",)
        for z in range(11,21):
            for prefix in ("old","wide"):
                specifications[f"{prefix}{z}"] = ("U0","D")
        for z in lines:
            specifications[f"test{z}"] = ("G1","U0","U1","D","W")
    elif experiment==9:
        mixture(lines)
        for z in lines:
            specifications[f"old{z-10}"] = ("U1",)
            specifications[f"mix{z-10}"] = ("M","K")
    else:
        specifications["zero0"] = ("M0",)
        for z in lines:
            specifications[f"test{z}"] = ("D","U0")
            if mode != "none":
                specifications[f"four{z}"] = ("X4",)
        if mode=="full":
            specifications["eight0"] = ("X8",)
    keys = set()
    prompts = {}
    table = []
    summary = {}
    sorting = []
    templates = {q["id"]:q["szablon"] for q in sum(ten_test().values(),[])}
    def add(z,v,wide=False):
        a = v["arm"]+("-w" if wide else "")
        k = (z,a,v["rep"],v["part"],v["id"])
        assert k not in keys
        keys.add(k)
        assert v["dobrze"]==(v["kategoria"] in ("pass","dobrze"))
        table.append((*k,int(v["dobrze"]),v["kategoria"]))
        if templates.get(v["id"])=="tablice-3-drugi":
            sorting.append([*k,int(v["sort"])])
    for job,variants in specifications.items():
        kind,z = split(job)
        records,summary[job] = read_job(job,prompts)
        if kind in ("test","mix","four","eight"):
            saved_meta = load(saved(job)/"training.json")
            assert saved_meta["archive"]==sha(saved(job)/"adapters.tar")
            for s in summary[job]["stats"]:
                assert s["model"]==saved_meta["models"][name(s["arm"],s["rep"],z)]["gguf_sha256"]
        for v in records:
            if v["arm"] not in variants or (experiment==8 and v["part"] in ("known","new")):
                continue
            add(z,v,experiment==7 and kind in ("old","wide"))
    if experiment==7:
        for v in old_rp10(11,"M0"):
            add(0,v)
        for z in lines:
            for k in ("base","mentor"):
                _,summary[k+str(z)] = read_job(k+str(z),prompts)
        for z in range(1,11):
            for k in ("gate","redo"):
                task = k+str(z)
                if k=="redo" and not inputs(task):
                    continue
                _,summary[task] = read_job(task,{})
        for i in range(1,len(load(DATA/"frozen.json")["level_hits"])+1):
            task = "level"+str(i)
            _,summary[task] = read_job(task,prompts)
        total = (61+11*len(lines))*1018 + (1+6*len(lines))*540
    elif experiment==9:
        for z in lines:
            for v in old_rp10(z-10,"U1"):
                add(z-10,v)
        total = len(lines)*9*(540+518)
        assert len(sorting)==len(lines)*9*20
    else:
        total = (1+len(lines)*(6+int(mode!="none"))+3*int(mode=="full"))*1018
    assert len(table)==total,(len(table),total)
    stream = io.StringIO()
    writer = csv.writer(stream,lineterminator="\n")
    writer.writerow(["linia","wariant","powtorzenie","egzamin","id","zaliczone","kategoria"])
    writer.writerows(sorted(table))
    store(base/"werdykty.csv",stream.getvalue())
    store(base/"stages.json",summary)
    store(base/"templates.json",templates)
    if sorting:
        store(base/"sorting.json",sorted(sorting))
    print("sealed verdicts",experiment,total,sha(base/"werdykty.csv"),flush=True)
    manifest(base,preview)
    if experiment==7:
        manifest(DATA,preview)


if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("experiment",type=int,choices=(7,9,8))
    ap.add_argument("--mode",choices=("full","four","none"),default="full")
    ap.add_argument("--preview",action="store_true",help="Save the checksum manifest separately until all GPU stages finish")
    args = ap.parse_args()
    deliver(args.experiment,args.mode,args.preview)

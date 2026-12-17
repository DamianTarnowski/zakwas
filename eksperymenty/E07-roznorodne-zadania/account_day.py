"""Reconcile clocks from successful stage receipts. Excludes evaluations reused across cards."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import statistics as st
from pathlib import Path
from schema_day import sha,load,store,rows,split

def by_study(study,root):
    expected = {7:{"old","wide","zero","test","base","mentor","gate","redo","level"},
                9:{"mix"},8:{"four","eight"}}[study]
    groups = defaultdict(Counter)
    train = defaultdict(list)
    for job,detail in load(root/f"e0{study}/stages.json").items():
        kind,z = split(job)
        if kind not in expected:
            continue
        assert detail["sha256"]==sha(root/f"{job}.json.gz")
        m = groups[kind]
        for v in detail["stats"]:
            m.update({k:v[k] for k in ("n","tokens","prompt_tokens","seconds","load_s","capped","resumed")})
        for lane in ("int","ext"):
            if lane in detail:
                m["judge_seconds"]+=detail[lane]["seconds"]
                m["compiled"]+=detail[lane]["unique_new"]
        if kind in ("test","mix","four","eight"):
            pack = load(root/f"{job}-training.json")
            for v in pack["models"].values():
                train[v["arm"]].append(v)
    summary = {}
    for a,items in train.items():
        fields = ("steps","n_prompts","n_labels","padded","wall_training","preparation","export","replaced","fallback","data_n")
        totals = {k:sum(v[k] for v in items) for k in fields}
        totals.update(n=len(items),peak=max(v["peak_bytes"] for v in items),max_frequency=max(len(v["frequencies"])-1 for v in items),
                      min_steps=min(v["steps"] for v in items),max_steps=max(v["steps"] for v in items))
        summary[a]=totals
    overall = dict(n=sum(v["n"] for v in summary.values()))
    overall.update({k:sum(v[k] for v in summary.values()) for k in
                    ("steps","n_prompts","n_labels","padded","wall_training","preparation","export","replaced","fallback")})
    return dict(training=summary,training_total=overall,parts=groups,
                generated_total={k:sum(m[k] for m in groups.values()) for k in
                                 ("n","tokens","prompt_tokens","seconds","load_s","capped","resumed","compiled","judge_seconds")})


def samples(root):
    populations = defaultdict(list)
    for z,item in load(root/"e07/material.json").items():
        for arm,values in item.items():
            populations[arm].append(values)
    result = {}
    for a,items in populations.items():
        assert len(items)==10
        n = sum(v["n"] for v in items)
        data = dict(n=n,mean_chars=0,mean_ease=0,mean_answer_chars=0)
        for k in ("mean_chars","mean_ease","mean_answer_chars"):
            data[k]=sum(v[k]*v["n"] for v in items)/n
        if "teacher" in items[0]:
            data["attempts"]=sum(v["teacher"]["answers"] for v in items)
            data["accepted"]=sum(v["teacher"]["accepted"] for v in items)
        result[a]=data
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("home",type=Path)
    p.add_argument("study",type=int,choices=(7,8,9))
    arg=p.parse_args()
    res=by_study(arg.study,arg.home)
    if arg.study==7:
        res["material"]=samples(arg.home)
    store(arg.home/f"e0{arg.study}/counts.json",res)
    print("New generations",res["generated_total"])
    print("New training",res["training_total"])

"""R620. Ground-truth verification only, using the E05 sandbox and numerical rule."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
import tarfile

from reserve import BASE,OUT,manifest,read,digest
from publish_trials import ARMS

sys.path.insert(0,str(BASE/"kod"))
assert digest(BASE/"kod/sprawdz.py")=="1cf79b60907718fafad7bb2eef1b4092510d19b86094660e08e7964e23f1d392"
assert digest(BASE/"kod/dane_kod.py")=="a58cee318f7f8fe5fa8b8ff4b62cfa77ae58d0b80214ee4ef5fc253291caabb9"
import sprawdz
import dane_kod

WD=OUT/"rp05"
DATA=WD/"data"


def save(rows,path):
    text="".join(json.dumps(row,ensure_ascii=False)+"\n" for row in rows)
    if path.exists():assert path.read_text()==text
    else:path.write_text(text)


def format_code(code):
    return chr(96)*3+"csharp\n"+code+"\n"+chr(96)*3


def create_set(pool,arm,z,accepted):
    records=[]
    for q in pool:
        if q["id"] in accepted:
            info={k:q[k] for k in ("id","szablon","opis","sygnatura")}
            records.append(info|dict(odpowiedz=format_code(accepted[q["id"]])))
    assert len(records)==len(accepted)>=90
    dane_kod.kontrola_przecieku(records,DATA/"test.skroty.txt",DATA/"test.szablony-nowe.txt")
    file=DATA/f"{arm}-z{z}.jsonl"
    save(records,file)
    return file


def main(workers,expected):
    assert digest(Path("trials.jsonl.gz"))==expected
    print("trials sha256",expected,flush=True)
    assert digest(BASE/"dane/e04/sumy.txt")=="4190d726c515bea2dd325d180c697e1ddaac04d4dccacb56b3072a8bd311c477"
    assert Path(".rp-owner").is_file() and 1<=workers<=6
    assert "--unshare-all" in sprawdz.BWRAP and "--clearenv" in sprawdz.BWRAP
    call=sprawdz.uruchom
    def bounded(jobs,**kwargs):
        print(len(jobs),"distinct task/code pairs",flush=True)
        return call(jobs,robotnikow=workers,**kwargs)
    sprawdz.uruchom=bounded
    DATA.mkdir(parents=True,exist_ok=True)
    locked=manifest(Path("sumy.txt"))
    files=[]
    for name in ("test.skroty.txt","test.szablony-nowe.txt"):
        rel="dane/e05/"+name
        assert digest(BASE/rel)==locked[rel]
        (DATA/name).write_bytes((BASE/rel).read_bytes())
        files.append(DATA/name)
    questions=read(OUT/"pool-c.jsonl","2a1b089c85c5b95c1589353640d7ce86b7c54545304b225aa62b5f627de6ddc7")
    with gzip.open("trials.jsonl.gz","rt",encoding="utf-8") as file:
        trials=[json.loads(line) for line in file]
    assert len(trials)==22800
    old=BASE/"dane/e04"
    ref=manifest(old/"sumy.txt")
    report={}
    for z in [4,5,6]:
        pool=[q for q in questions if q["z"]==z]
        ids={q["id"] for q in pool}
        path=f"z{z-3}-pulaB.wzorce.jsonl"
        checks={v["id"]:v for v in read(old/path,ref[path]) if v["id"] in ids}
        assert len(checks)==len(ids)==len(pool)
        assert all(checks[q["id"]]["skrot"]==q["skrot"] for q in pool)
        data=[v for v in trials if v["z"]==z]
        assert len(data)==len(pool)*4*len(ARMS)
        assert {(v["arm"],v["id"],v["proba"]) for v in data}=={
            (a,k,j) for a in ARMS.values() for k in ids for j in range(4)}
        scores=sprawdz.ocen_odpowiedzi(checks,data)
        assert len(scores)==len(data)
        assert {(r["arm"],r["id"],r["proba"]) for r in scores}=={
            (a,k,j) for a in ARMS.values() for k in ids for j in range(4)}
        assert all(r["dobrze"]==(r["kategoria"]=="dobrze") for r in scores)
        import confirm
        confirm.check(sprawdz,checks,scores,OUT/f"z{z}-worker-review.jsonl")
        save([{k:v[k] for k in ("arm","id","proba","tokeny","dobrze","kategoria")} for v in scores],
             OUT/f"z{z}-trials-graded.jsonl")
        report[z]={}
        for arm in ARMS.values():
            group=[v for v in scores if v["arm"]==arm]
            selected={}
            accepted=Counter()
            for v in sorted(group,key=lambda it:it["proba"]):
                if v["dobrze"]:
                    selected.setdefault(v["id"],sprawdz.wytnij_kod(v["tekst"]))
                    accepted[v["proba"]]+=1
            files.append(create_set(pool,arm,z,selected))
            report[z][arm]=dict(n=len(group),statuses=dict(Counter(v["kategoria"] for v in group)),
                                passed_attempt=sum(accepted.values()),per_trial=[accepted[j] for j in range(4)],
                                passed_task=len(selected),pool=len(pool),token_count=sum(v["tokeny"] for v in group))
        files.append(create_set(pool,"CW",z,{k:row["wzorzec_kod"] for k,row in checks.items()}))
        print("verified seed",z,len(pool),flush=True)
    assert len(files)==20
    (OUT/"teachers.json").write_text(json.dumps(report,indent=2)+"\n")
    hashes=WD/"input.sha256"
    hashes.write_text("".join(f"{digest(path)}  {path.relative_to(OUT).as_posix()}\n" for path in files))
    target=OUT/"data-c.tgz"
    with tarfile.open(target,"w:gz") as tar:
        for path in files+[hashes]:
            tar.add(path,arcname=path.relative_to(OUT).as_posix())
    print(digest(target)," data-c.tgz")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--workers",type=int,default=5)
    ap.add_argument("expected")
    args=ap.parse_args()
    main(args.workers,args.expected)

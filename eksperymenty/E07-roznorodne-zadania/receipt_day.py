"""Control workstation only. Copy the run ledger, no private keys or hidden inputs."""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import json
import re
import tarfile

from bridge_day import Session, HOME, HOST, ROOT, record
from schema_day import sha,load,store,OWNER,verify_answers,verify_input,tasks,split,rows,name,tag,dump
import archive_day

GPU_LEDGER = r'''
set -euo pipefail
test ! -e outgoing/gpu-logs.tgz
(
 find jobs -maxdepth 1 -type f \( -name '*.code' -o -name '*.log' -o -name '*.sh' \)
 find raw -type f -name '*.stat.json'
 find work -type f \( -name '*.stat.json' -o -name 'schedule-*.json' \)
 find evidence rp03/evidence -type f
 printf '%s\n' gpu.sha256 tokenizer.sha256
) | LC_ALL=C sort > receipt-list
while IFS= read -r item; do
 test -f "$item" && test ! -L "$item"
done < receipt-list
xargs -d '\n' -a receipt-list sha256sum > receipt-sha
tar -cf - --no-recursion -T receipt-list receipt-sha | gzip -1 > outgoing/gpu-logs.tgz.part
mv outgoing/gpu-logs.tgz.part outgoing/gpu-logs.tgz
'''
JUDGE_LEDGER = r'''
set -euo pipefail
test ! -e outgoing/judge-logs.tgz
(
 find jobs -maxdepth 1 -type f \( -name '*.code' -o -name '*.log' \)
 printf '%s\n' judge.sha256 smoke.sha256 smoke1.log smoke2.log
 if test -f worker-review.jsonl; then echo worker-review.jsonl; fi
) | LC_ALL=C sort > receipt-list
# Guard against unexpected diagnostic output containing test material.
python3 -B - <<'PY'
from pathlib import Path
import re
for f in Path("receipt-list").read_text().splitlines():
    p=Path(f)
    assert p.is_file() and not p.is_symlink() and p.resolve()==Path.cwd()/p
    assert not re.search(rb'"(oczekiwane|wejscia|assertions)"\s*:',p.read_bytes())
PY
xargs -d '\n' -a receipt-list sha256sum > receipt-sha
tar -cf - --no-recursion -T receipt-list receipt-sha | gzip -1 > outgoing/judge-logs.tgz.part
mv outgoing/judge-logs.tgz.part outgoing/judge-logs.tgz
'''


def verify_logs(path):
    observed = {}
    manifest = None
    with tarfile.open(path,"r|gz") as tf:
        for f in tf:
            assert f.isfile() and not f.issparse() and 0<=f.size<=2_000_000_000
            assert re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_./-]*",f.name) and ".." not in f.name
            assert f.name not in observed
            source = tf.extractfile(f)
            if f.name=="receipt-sha":
                assert manifest is None
                entries = source.read().decode().splitlines()
                manifest = {s[66:]:s[:64] for s in entries}
                assert len(manifest)==len(entries)
            else:
                h = hashlib.sha256()
                while blob:=source.read(1024**2):
                    h.update(blob)
                observed[f.name] = h.hexdigest()
    assert manifest and observed==manifest
    return observed


def check_completeness(s,host,files):
    # Compare the received archive to the remote inventory and the independent controller timeline.
    live = s.remote(host,"cat receipt-list").splitlines()
    assert len(live)==len(files) and set(live)==set(files)
    labels = {v["label"] for v in rows(HOME/"timeline.jsonl")
              if v["event"]=="job" and v.get("host")==host}
    assert labels
    success = hashlib.sha256(b"0\n").hexdigest()
    code_labels = {f[5:-5] for f in files if f.startswith("jobs/") and f.endswith(".code")}
    assert labels<=code_labels,(host,labels-code_labels)
    for label in code_labels:
        prefix = "jobs/"+label
        assert prefix+".log" in files
        if host=="gpu":
            assert prefix+".sh" in files
        if host=="judge" and label=="archive-save-gate1-first":
            assert files[prefix+".code"]==hashlib.sha256(b"1\n").hexdigest()
        else:
            assert files[prefix+".code"]==success,label
    if host=="gpu":
        assert {"evidence/device.csv","evidence/backends.txt","rp03/evidence/env.txt",
                "evidence/llama-version.txt","gpu.sha256","tokenizer.sha256"}<=files.keys()
        jobs_complete = load(HOME/"copies.json")["counts"]
        n = 0
        for job in jobs_complete:
            kind,z = split(job)
            payload = load(HOME/(job+".json.gz"))
            for entry in payload["stats"]:
                a,r = entry["arm"],entry["rep"]
                stat = f"raw/{job}/{tag(a,r)}.stat.json"
                assert files[stat]==hashlib.sha256((dump(entry)+"\n").encode()).hexdigest(),stat
                assert "evidence/"+name(a,r,z)+".server.log" in files
                n+=1
            if kind in ("test","mix","four","eight"):
                assert f"evidence/{job}.removed" in files
                for path,(cat,_) in archive_day.index(job).items():
                    if cat in ("plan","info"):
                        assert path in files,path
        assert n==sum(path.startswith("raw/") and path.endswith(".stat.json") for path in files)
        assert all(f"evidence/wide{z}.removed" in files for z in range(11,21))
        assert not s.remote(host,"find outgoing -type f ! -name '*.json.gz' ! -name 'gpu-logs.tgz' -print")
    print("log receipts",host,len(code_labels),"completed steps,",len(files),"files",flush=True)


def get_logs(s,host):
    fname = host+"-logs.tgz"
    if s.remote(host,f"if test -s outgoing/{fname}; then echo sealed; fi")!="sealed":
        s.remote(host,GPU_LEDGER if host=="gpu" else JUDGE_LEDGER,timeout=420)
    expected = s.get(host,fname)
    check = verify_logs(HOME/fname)
    check_completeness(s,host,check)
    store(HOME/(host+"-log-digests.json"),check)
    record("logs-verified",host=host,n=len(check),sha256=expected)


def jobs(last,mode):
    assert last in (28,30)
    for i in range(1,11):
        yield f"gate{i}"
        if load(HOME/f"in-redo{i}.json.gz"):
            yield f"redo{i}"
    for i in range(1,len(load(HOME/"gate-report.json")["level_hits"])+1):
        yield f"level{i}"
    yield "zero0"
    for z in range(11,21):
        yield f"old{z}"
        yield f"wide{z}"
    for z in range(21,last+1):
        for prefix in ("base","mentor","test"):
            yield f"{prefix}{z}"
        yield f"mix{z-10}"
        if mode!="none":
            yield f"four{z}"
    if mode=="full":
        yield "eight0"


def reconcile(s,last,mode):
    raw = set(jobs(last,mode))
    trained = {job for job in raw if split(job)[0] in ("test","mix","four","eight")}
    public = verify_input("public",load(HOME/"public.json.gz"))
    frozen = verify_input("frozen",load(HOME/"frozen.json.gz"))
    all_hashes = {}
    counts = {}
    for job in sorted(raw):
        kind,z = split(job)
        selected = load(HOME/f"in-{job}.json.gz") if kind in ("redo","level") else None
        file = HOME/(job+".json.gz")
        data = load(file)
        verify_answers(job,data,tasks(job,public,frozen,selected))
        counts[job] = [len(data["answers"]),sum(v["tokens"] for v in data["stats"])]
        all_hashes[file.name] = sha(file)
        if job in trained:
            file = HOME/(job+".tar")
            h = sha(file)
            expected = load(HOME/(job+"-training.json"))
            assert expected["archive"]==h and archive_day.check(job,file,h)==expected
            for v in data["stats"]:
                k = v["arm"]+(f"r{v['rep']}" if v["rep"] else "")+f"-z{z}"
                assert v["model"]==expected["models"][k]["gguf_sha256"]
            all_hashes[file.name] = h
            all_hashes[job+"-training.json"] = sha(HOME/(job+"-training.json"))
    all_remote = s.remote("gpu","cd outgoing; sha256sum -- *.json.gz",timeout=120)
    assert {v[66:]:v[:64] for v in all_remote.splitlines()} == {
        j+".json.gz":all_hashes[j+".json.gz"] for j in raw}
    lines = []
    for job in sorted(raw):
        kind,z = split(job)
        id_ = 9 if kind=="mix" else 8 if kind in ("four","eight") else 7
        r = ROOT/f"wyniki/E0{id_}"/job
        lines.append(all_hashes[job+".json.gz"]+"  "+str(r/"answers.json.gz"))
        if job in trained:
            lines.append(all_hashes[job+".tar"]+"  "+str(r/"adapters.tar"))
            lines.append(all_hashes[job+"-training.json"]+"  "+str(r/"training.json"))
    content = "\n".join(lines)
    s.remote("judge","sha256sum --quiet -c - <<'FILES'\n"+content+"\nFILES",timeout=450)
    store(HOME/"copies.json",dict(files=all_hashes,counts=counts))
    record("verified-both-sides",batches=len(raw),training_archives=len(trained),answers=sum(v[0] for v in counts.values()))


def download(s,folder):
    assert folder in ("E07","E09","E08","dane")
    root = ROOT/("dane/e07" if folder=="dane" else "wyniki/"+folder)
    dest = HOME/folder.lower()
    dest.mkdir(exist_ok=True)
    file = root/"sumy.txt"
    h = s.remote("judge","sha256sum "+str(file)).split()[0]
    def receive(f,expected):
        local = folder.lower()+"-"+f
        if not (dest/f).exists():
            s.transfer("judge",str(root/f),local,expected,False)
            (HOME/local).replace(dest/f)
        assert sha(dest/f)==expected
    receive("sumy.txt",h)
    listing = {line[66:]:line[:64] for line in (dest/"sumy.txt").read_text().splitlines()}
    if folder!="dane":
        keep = {"werdykty.csv","material.json","groups.json","stages.json","templates.json","sorting.json"}
        for item in sorted(keep & set(listing)):
            receive(item,listing[item])
    s.remote("judge",f"cd {root}; sha256sum --quiet -c sumy.txt",timeout=500)
    record("server-digests-ok",folder=folder,n=len(listing),sha256=h)


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action",choices=("gpu","judge","sync","E07","E09","E08","dane"))
    p.add_argument("--last",type=int)
    p.add_argument("--mode",choices=("full","four","none"),default="full")
    args = p.parse_args()
    session = Session(gpu=args.action in ("sync","gpu"))
    if args.action=="sync":
        reconcile(session,args.last,args.mode)
    elif args.action in ("gpu","judge"):
        get_logs(session,args.action)
    else:
        download(session,args.action)

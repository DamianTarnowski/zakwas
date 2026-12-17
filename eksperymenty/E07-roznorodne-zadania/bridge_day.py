"""Short-lived foreground transfer controller. No cloud API and no model execution."""
import datetime as dt
import ipaddress
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import threading
import time

from schema_day import (OWNER,TMP,IN,OUT,ROOT,load,store,sha,split,tasks,verify_input,verify_answers,verify_public)
import archive_day

HOME = Path(__file__).resolve().parents[2]/"runs/e07"
ROOT = PurePosixPath(ROOT.as_posix())
HOST = {"judge":TMP.as_posix(),"gpu":"/root/"+OWNER}
LOG_LOCK = threading.Lock()
SSH = Path.home()/".ssh"


def now():
    return dt.datetime.now(dt.timezone.utc)


def record(event,**kwargs):
    data = dict(utc=now().isoformat(timespec="seconds"),event=event,**kwargs)
    with LOG_LOCK:
        with (HOME/"timeline.jsonl").open("a",encoding="utf-8") as file:
            file.write(json.dumps(data)+"\n")
        print(data["utc"],event,kwargs,flush=True)


def valid(value):
    assert re.fullmatch(r"[a-z0-9][a-zA-Z0-9_.-]*",value) and ".." not in value, value
    return value


class Session:
    def __init__(self, *, gpu=True):
        self.home = HOME
        self.options = {}
        self.login = {}
        opts = ["-o","BatchMode=yes","-o","IdentitiesOnly=yes","-o","ForwardAgent=no","-o","ClearAllForwardings=yes",
                "-o","ConnectTimeout=12","-o","ServerAliveInterval=20","-o","ServerAliveCountMax=4",
                "-o","StrictHostKeyChecking=yes","-o","LogLevel=ERROR"]
        judge = os.environ["ZK_JUDGE"]
        assert re.fullmatch(r"[a-z][a-z0-9_]*@[0-9.]+",judge) and ipaddress.IPv4Address(judge.split("@")[1]).is_private
        self.options["judge"] = opts+["-i",str(SSH/"r620_ed25519")]
        self.login["judge"] = judge
        self.cutoff = None
        if gpu:
            pod = (HOME/"owned-pod.txt").read_text().strip()
            assert pod == os.environ["ZK_POD"] and re.fullmatch("[a-z0-9]+",pod)
            conn = load(HOME/"ssh.json")
            assert conn["username"]=="root" and ipaddress.IPv4Address(conn["host"]).is_global
            assert 0<int(conn["port"])<=65535 and (HOME/("hosts-"+pod)).is_file()
            self.options["gpu"] = opts+["-F","NUL" if os.name=="nt" else "/dev/null",
                       "-o","UserKnownHostsFile="+str(HOME/("hosts-"+pod)),"-i",str(SSH/"zakwas_gpu_ed25519"),
                       "-o","Port="+str(int(conn["port"]))]
            self.login["gpu"] = "root@"+conn["host"]
            self.cutoff = dt.datetime.fromisoformat(os.environ["ZK_CUTOFF"])
            assert self.cutoff.tzinfo is not None
            self.time_left()

    def time_left(self,minimum=0):
        if self.cutoff is not None and (self.cutoff-now()).total_seconds()<=minimum:
            raise TimeoutError("cost/time cutoff, inspect status and collect artifacts")

    def remote(self,where,cmd,timeout=75):
        folder = HOST[where]
        script = f'set -euo pipefail\numask 077\ncd "{folder}"\ntest "$(cat .rp-owner)" = "{OWNER}"\n'+cmd+"\n"
        argv = ["ssh",*self.options[where],self.login[where],'tr -d "\\r" | '+("nice -n 15 " if where=="judge" else "")+"/bin/bash -s"]
        for retry in range(4):
            try:
                result = subprocess.run(argv,input=script.encode(),capture_output=True,timeout=timeout)
            except subprocess.TimeoutExpired:
                record("ssh-timeout",host=where)
            else:
                if result.returncode==0:
                    return result.stdout.decode("utf-8","replace").strip()
                if result.returncode!=255:
                    raise RuntimeError(f"remote {where} failed with code {result.returncode} " +
                                       result.stderr.decode("utf-8","replace")[-330:])
            time.sleep(2+retry*2)
        raise ConnectionError(where)

    def start(self,where,label,cmd,minimum=0):
        self.time_left(minimum)
        valid(label)
        manifest = "gpu" if where=="gpu" else "judge"
        line = f"""
mkdir -p jobs
cd jobs
if test -s {label}.code; then echo prior
elif test -s {label}.pid && kill -0 "$(cat {label}.pid)" 2>/dev/null; then echo attached
else
 cat > {label}.sh <<'JOB'
set -eu -o pipefail
umask 077
export TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 DOTNET_CLI_TELEMETRY_OPTOUT=1
cd "{HOST[where]}"
export TMPDIR="$PWD/scratch"
trap 'echo $? > jobs/{label}.code' EXIT
sha256sum --quiet -c {manifest}.sha256
date -u
{cmd}
date -u
JOB
 nohup bash {label}.sh > {label}.log 2>&1 < /dev/null &
 echo $! > {label}.pid
 echo started
fi"""
        state = self.remote(where,line)
        assert state in ("prior","attached","started")
        record("job",host=where,label=label,state=state)

    def status(self,where,label,seconds=0):
        valid(label)
        assert 0<=seconds<=60
        return self.remote(where,f"""
cd jobs
end=$((SECONDS+{seconds}))
while test ! -s {label}.code && [ $SECONDS -lt $end ]; do
  if ! test -s {label}.pid || ! kill -0 "$(cat {label}.pid)" 2>/dev/null; then break; fi
  sleep 1
done
if test -s {label}.code; then cat {label}.code
elif test -s {label}.pid && kill -0 "$(cat {label}.pid)" 2>/dev/null; then echo running
else echo missing; fi""",95)

    def wait(self,where,label):
        t = time.monotonic()
        while True:
            self.time_left()
            state = self.status(where,label,55)
            if state=="running":
                if time.monotonic()-t>36000:
                    raise TimeoutError(label)
                continue
            record("exit",host=where,label=label,code=state,wait=round(time.monotonic()-t,1))
            if state!="0":
                raise RuntimeError(f"inspect {where} log: {label}")
            return

    def job(self,where,label,cmd,minimum=0):
        self.start(where,label,cmd,minimum)
        self.wait(where,label)

    def transfer(self,where,remote,local,expected,send):
        valid(local)
        assert re.fullmatch(r"[A-Za-z0-9_./-]+",remote) and ".." not in remote
        assert remote.startswith(HOST[where]+"/") or (where=="judge" and not send and
               remote.startswith(str(ROOT)+"/") and remote.endswith((".csv","/sumy.txt",".json",".tgz")))
        assert re.fullmatch("[0-9a-f]{64}",expected)
        dest = HOME/local
        pending = HOME/(local+".part")
        if send:
            assert sha(dest)==expected
        elif dest.exists():
            assert sha(dest)==expected,local
            return
        started = time.monotonic()
        cmd = ["sftp","-q","-B","131072","-R","128","-b","-",*self.options[where],self.login[where]]
        for attempt in range(4):
            self.time_left()
            action = f"put {local} {remote}.part" if send else f"get {remote} {local}.part"
            try:
                p = subprocess.run(cmd,cwd=HOME,input=(action+"\n").encode(),timeout=1500,capture_output=True)
            except subprocess.TimeoutExpired:
                record("transfer-timeout",host=where,filename=local)
                continue
            if p.returncode==0:
                if send:
                    self.remote(where,f"""if test -f {remote}; then echo '{expected}  {remote}' | sha256sum --quiet -c -; fi
if test -f {remote}.part; then
 echo '{expected}  {remote}.part' | sha256sum --quiet -c -
 mv -f -- {remote}.part {remote}
fi
echo '{expected}  {remote}' | sha256sum --quiet -c -
echo '{expected}' > {remote}.sha""")
                else:
                    if sha(pending)!=expected:
                        continue
                    assert not dest.exists()
                    pending.replace(dest)
                record("send" if send else "get",host=where,filename=local,sha256=expected,
                       size=dest.stat().st_size,seconds=round(time.monotonic()-started,2))
                return
            time.sleep(3*(attempt+1))
        raise ConnectionError(where+" failed to transfer "+local)

    def get(self,where,item):
        valid(item)
        remote = HOST[where]+"/outgoing/"+item
        h = self.remote(where,"sha256sum "+remote).split()[0]
        self.transfer(where,remote,item,h,False)
        return h

    def put(self,where,item):
        valid(item)
        h = sha(HOME/item)
        self.transfer(where,HOST[where]+"/incoming/"+item,item,h,True)
        return h

    def input(self,key,send=True):
        fname = valid(key)+".json.gz"
        local = fname if key in ("public","frozen") else "in-"+fname
        source = HOST["judge"]+"/outgoing/"+fname
        h = self.remote("judge","sha256sum "+source).split()[0]
        self.transfer("judge",source,local,h,False)
        data = verify_input(key,load(HOME/local))
        if key=="frozen":
            public = load(HOME/"public.json.gz")
            byid = verify_public(public)
            assert set(data["blocked"])=={byid[k]["skrot"] for k in data["R"]} | {
                v["skrot"] for part,qs in public.items() if part!="all" for v in qs}
        if key.startswith(("first","second","mix","four","eight")):
            blocked = set(load(HOME/"frozen.json.gz")["blocked"])
            assert all(q["skrot"] not in blocked for rows in data.values() for q in rows)
        if send:
            self.transfer("gpu",HOST["gpu"]+"/incoming/"+fname,local,h,True)
        return data

    def answers(self,job):
        kind,z = split(job)
        fname = job+".json.gz"
        h = self.get("gpu",fname)
        obj = load(HOME/fname)
        public = load(HOME/"public.json.gz")
        frozen = None if kind in ("gate","redo","level","old","mix") else load(HOME/"frozen.json.gz")
        # Selected ids and answer batches occupy different filenames for redo and level.
        selected = load(HOME/("in-"+fname)) if kind in ("redo","level") else None
        verify_answers(job,obj,tasks(job,public,frozen,selected))
        record("answers",job=job,generated=sum(v["tokens"] for v in obj["stats"]),
               n=len(obj["answers"]),seconds=round(sum(v["seconds"]+v["load_s"] for v in obj["stats"]),2))
        self.put("judge",fname)
        self.job("judge","save-"+job,f"python3 -B data_day.py ingest {job} {h}")
        return obj["stats"]


    def weights(self,job):
        # The controller checks source hashes, all tensor sizes, tags, seeds, and budgets first.
        kind,z = split(job)
        delivery = {"test":"E07","mix":"E09","four":"E08","eight":"E08"}[kind]
        tar = job+".tar"
        item = job+"-training.json"
        if (HOME/item).is_file() and (HOME/tar).is_file():
            h = load(HOME/item)["archive"]
            dest = str(ROOT/"wyniki"/delivery/job)
            if self.remote("judge",f"if test -f {dest}/adapters.tar && test -f {dest}/training.json; then echo prior; fi")=="prior":
                assert sha(HOME/tar)==h
                self.remote("judge",f"echo '{h}  {dest}/adapters.tar' | sha256sum --quiet -c -\n"
                                    f"echo '{sha(HOME/item)}  {dest}/training.json' | sha256sum --quiet -c -")
                return h
        h = self.get("gpu",tar)
        report = archive_day.check(job,HOME/tar,h)
        store(HOME/item,report)
        self.put("judge",tar)
        hstat = self.put("judge",item)
        dest = str(ROOT/"wyniki"/delivery/job)
        self.remote("judge",f"""
test "$(cat {ROOT}/wyniki/{delivery}/.owner)" = '{OWNER}'
mkdir -p {dest}
test "$(realpath {dest})" = '{dest}'
for arg in '{tar} adapters.tar {h}' '{item} training.json {hstat}'; do
 set -- $arg
 if test -f {dest}/$2; then
    echo "$3  {dest}/$2" | sha256sum --quiet -c -
    if test -f "incoming/$1"; then unlink "incoming/$1"; fi
 else
    mv -- incoming/$1 {dest}/$2
 fi
 echo "$3  {dest}/$2" | sha256sum --quiet -c -
done""")
        record("weights-verified",job=job,sha256=h,n=len(report["models"]))
        return h

    def clear(self,job,h):
        valid(job)
        assert re.fullmatch("[0-9a-f]{64}",h)
        assert (HOME/(job+".json.gz")).is_file()
        if job.startswith("wide"):
            old = "old"+job[4:]+".json.gz"
            assert (HOME/old).is_file()
            self.remote("judge",f"echo '{sha(HOME/old)}  {ROOT}/wyniki/E07/{old[:-8]}/answers.json.gz' | sha256sum --quiet -c -")
        self.remote("gpu",f".venv/bin/python -B archive_day.py {job} --clean {h}")
        record("removed-verified",job=job)

    def prior(self,z):
        assert 11<=z<=20
        item = f"prior{z}.tar"
        if not (HOME/item).exists():
            import package_day
            package_day.narrow(z)
        h = self.put("gpu",item)
        self.job("gpu",f"prior{z}",f".venv/bin/python -B gpu_day.py prior{z}")
        record("verified-original",line=z,sha256=h)
        return h

    def generate(self,jobs,blocking=True):
        assert jobs
        for job in jobs:
            split(job)
        label = "run-"+jobs[0]+("-"+jobs[-1] if len(jobs)>1 else "")
        cmd = "sha256sum --quiet -c tokenizer.sha256\n.venv/bin/python -B -u gpu_day.py "+" ".join(jobs)
        self.start("gpu",label,cmd,60)
        if blocking:
            self.wait("gpu",label)
        return label

    def prepare(self,key):
        valid(key)
        self.job("judge","prep-"+key,f"python3 -B -u data_day.py prepare {key}")

    def teacher(self,key,blocking=True):
        valid(key)
        label = "teach-"+key
        self.start("judge",label,f"python3 -B -u data_day.py teach {key}")
        if blocking:
            self.wait("judge",label)
        return label

    def exam(self,jobs,lane):
        assert lane in ("int","ext")
        label = lane+"-"+jobs[0]+"-"+jobs[-1]
        for j in jobs:
            split(j)
        self.job("judge",label,"\n".join(f"python3 -B -u data_day.py score {j} {lane}" for j in jobs))

    def train(self,job,phase,steps=120,blocking=True):
        kind,z = split(job)
        assert phase in ("first","second","all") and 0<steps<=1200
        assert (kind=="test")==(phase!="all")
        cmd = f"sha256sum --quiet -c tokenizer.sha256\ntrain-env/bin/python -B -u train_day.py {job} {phase} {steps}"
        label = "train-"+job+"-"+phase
        if phase!="first":
            cmd += f"\n.venv/bin/python -B archive_day.py {job}"
        self.start("gpu",label,cmd,120)
        if blocking:
            self.wait("gpu",label)
        return label

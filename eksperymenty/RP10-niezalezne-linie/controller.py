"""Foreground controller for exactly one RP10 line. Uses an already running pod. Never provisions or deletes cloud resources."""
from pathlib import Path
import argparse
import datetime as dt
import ipaddress
import json
import os
import re
import subprocess
import sys
import time

from archive import check
from protocol import file_digest,read_batch,verify_bundle

SSH=Path.home()/".ssh"
TMP="/mnt/ssd/zakwas/tmp/codex-rp-20261217-17a4"
ROOTS={"judge":TMP,"gpu":"$HOME/rp01"}


class Controller:
    def __init__(self,line,run_dir,workers):
        self.z=line
        self.workers=workers
        self.home=run_dir.resolve()
        self.home.mkdir(parents=True,exist_ok=True)
        self.trace=self.home/f"L{line}-timeline.jsonl"
        if self.trace.exists() and any(json.loads(row)["event"]=="line-complete" for row in self.trace.read_bytes().splitlines()):
            raise RuntimeError(f"L{line} is already complete")
        conn=self.home.parent/"rp01"
        pod=(conn/"owned-pod.txt").read_text().strip()
        assert pod==os.environ["ZK_POD"] and re.fullmatch(r"[a-z0-9]+",pod)
        gpu=json.loads((conn/"ssh.json").read_bytes())
        judge=os.environ["ZK_JUDGE"]
        assert re.fullmatch(r"[a-z][a-z0-9_]*@[0-9.]+",judge) and ipaddress.IPv4Address(judge.split("@")[1]).is_private
        assert ipaddress.IPv4Address(gpu["host"]).is_global and 0<int(gpu["port"])<=65535
        assert gpu["username"]=="root" and (conn/("hosts-"+pod)).is_file()
        opts=["-o","BatchMode=yes","-o","IdentitiesOnly=yes","-o","ForwardAgent=no","-o","ClearAllForwardings=yes",
              "-o","ConnectTimeout=12","-o","ServerAliveInterval=18","-o","ServerAliveCountMax=5",
              "-o","StrictHostKeyChecking=yes","-o","LogLevel=ERROR"]
        self.opts={"gpu":opts+["-F","NUL" if os.name=="nt" else "/dev/null",
                       "-o","UserKnownHostsFile="+str(conn/("hosts-"+pod)),"-i",str(SSH/"zakwas_gpu_ed25519")],
                   "judge":opts+["-i",str(SSH/"r620_ed25519")]}
        self.login={"gpu":"root@"+gpu["host"],"judge":judge}
        self.port=str(gpu["port"])
        self.cutoff=dt.datetime.fromisoformat(os.environ["ZK_CUTOFF"])
        assert self.cutoff.tzinfo is not None and dt.datetime.now(dt.timezone.utc)<self.cutoff
        self.record("controller-start")

    def record(self,event,**details):
        now=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        raw=dict(utc=now,line=self.z,event=event,**details)
        with self.trace.open("a",encoding="utf-8") as file:
            file.write(json.dumps(raw)+"\n")
        print(now,event,details,flush=True)

    def deadline(self):
        if dt.datetime.now(dt.timezone.utc)>=self.cutoff:
            raise TimeoutError("local time limit, check running operation")

    def remote(self,which,cmd,timeout=80):
        directory=ROOTS[which]
        guard='test "$(cat .rp-owner)" = codex-rp-20261217-17a4' if which=="judge" else 'test -f ten/infer.py'
        script=f"set -eo pipefail; umask 077; cd \"{directory}\"; {guard}\n"+cmd+"\n"
        argv=["ssh",*self.opts[which]]
        if which=="gpu":argv+=["-p",self.port]
        argv+=[self.login[which],'tr -d "\\r" | /bin/bash -s']
        for n in range(3):
            try:
                res=subprocess.run(argv,input=script.encode(),capture_output=True,timeout=timeout)
            except subprocess.TimeoutExpired:
                self.record("ssh-timeout",host=which)
            else:
                if res.returncode==0:return res.stdout.decode("utf-8","replace").strip()
                if res.returncode!=255:raise RuntimeError(f"remote command {which}, exit {res.returncode}")
            time.sleep(3*(n+1))
        raise ConnectionError(which+" unreachable after three tries")

    def job(self,which,step,cmd,background=False):
        self.deadline()
        label=f"line{self.z}-{step}"
        assert re.fullmatch("[a-z0-9-]+",label)
        low="nice -n 15 " if which=="judge" else ""
        begin=self.remote(which,f"""
if ! test -s {label}.code; then
 if test -s {label}.pid && kill -0 "$(cat {label}.pid)" 2>/dev/null; then
   echo attached
 else
   cat >exec-{label}.sh <<'LINE_JOB'
#!/bin/bash
set -eo pipefail
umask 077
export TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 DOTNET_CLI_TELEMETRY_OPTOUT=1
trap 'echo $? > {label}.code' EXIT
date -u
{cmd}
date -u
LINE_JOB
   nohup {low}bash exec-{label}.sh > {label}.log 2>&1 < /dev/null &
   echo $! > {label}.pid
   echo started
 fi
else echo previous; fi""")
        assert begin in ("attached","started","previous")
        self.record(label,host=which,state=begin)
        if not background:self.wait(which,step)

    def wait(self,which,step):
        label=f"line{self.z}-{step}"
        t0=time.monotonic()
        while True:
            self.deadline()
            answer=self.remote(which,f"""end=$((SECONDS+60))
while ! test -s {label}.code && [ $SECONDS -lt $end ]; do
  if ! kill -0 "$(cat {label}.pid)" 2>/dev/null; then sleep 1; break; fi
  sleep 2
done
if test -s {label}.code; then cat {label}.code
elif kill -0 "$(cat {label}.pid)" 2>/dev/null; then echo running
else echo missing; fi""",95)
            elapsed=round(time.monotonic()-t0,1)
            if answer=="running":
                self.record(label,host=which,state="running",seconds=elapsed)
                if elapsed>7200:raise TimeoutError(label)
                continue
            self.record(label,host=which,exit=answer if answer.isdigit() else "missing",seconds=elapsed)
            if answer!="0":raise RuntimeError(label+" failed, inspect isolated job log")
            return

    def transfer(self,which,filename,send,expected):
        assert re.fullmatch(r"L[0-9]+-[a-z]+\.(json\.gz|tgz|tar)",filename)
        assert re.fullmatch(r"[0-9a-f]{64}",expected)
        local=self.home/filename
        rel="rp01/rp10/"+filename if which=="gpu" else TMP+"/rp10/"+filename
        if not send and local.exists():
            if file_digest(local)==expected:return
            raise RuntimeError("local archive differs; preserve it and check before replacing")
        pending=local.with_name(filename+".part")
        if send:self.remote(which,"mkdir -p rp10")
        if send:assert file_digest(local)==expected
        argv=["sftp","-q","-B","131072","-R","128","-b","-",*self.opts[which]]
        if which=="gpu":argv+=["-P",self.port]
        argv+=[self.login[which]]
        t0=time.monotonic()
        for attempt in range(3):
            self.deadline()
            script=f"put {filename} {rel}.part" if send else f"get {rel} {filename}.part"
            try:
                res=subprocess.run(argv,cwd=self.home,input=(script+"\n").encode(),capture_output=True,timeout=1350)
            except subprocess.TimeoutExpired:
                self.record("transfer-timeout",file=filename)
                continue
            if res.returncode==0:
                if send:
                    self.remote(which, f"""echo '{expected}  rp10/{filename}.part' | sha256sum --quiet -c -
if test -f rp10/{filename}; then echo '{expected}  rp10/{filename}' | sha256sum --quiet -c -; fi
mv -f -- rp10/{filename}.part rp10/{filename}""")
                else:
                    if file_digest(pending)!=expected:continue
                    assert not local.exists()
                    pending.replace(local)
                self.record("sent" if send else "received",host=which,file=filename,sha256=expected,
                            bytes=local.stat().st_size,seconds=round(time.monotonic()-t0,2))
                return
            time.sleep(2+attempt)
        raise ConnectionError("SFTP failed "+filename)

    def fetch(self,which,name):
        filename=f"L{self.z}-{name}"
        info=self.remote(which,"sha256sum rp10/"+filename)
        h=info.split()[0]
        self.transfer(which,filename,False,h)
        return filename,h

    def inputs(self,name):
        file,h=self.fetch("judge",name+".tgz")
        verify_bundle(self.home/file,self.z,name)
        prior=self.remote("gpu",f"""if test -f rp10/{file} && test -f rp10/L{self.z}/input/{name}.sha256; then
echo '{h}  rp10/{file}' | sha256sum --quiet -c -
sha256sum --quiet -c rp10/L{self.z}/input/{name}.sha256
echo checked
fi""")
        if prior=="checked":
            self.record("reused-input",file=file)
            return
        self.transfer("gpu",file,True,h)
        self.remote("gpu",f"""echo '{h}  rp10/{file}' | sha256sum -c -
tar --no-same-owner -xzf rp10/{file}
sha256sum --quiet -c rp10/L{self.z}/input/{name}.sha256""")

    def pass_back(self,phase,*,background=False):
        file,h=self.fetch("gpu",phase+".json.gz")
        index,stats=read_batch(self.home/file,self.z,phase)
        self.record("answers-checked",phase=phase,n=sum(len(v) for v in index.values()),
                    generated=sum(v["tokens"] for v in stats),seconds=round(sum(v["elapsed"] for v in stats),2))
        self.transfer("judge",file,True,h)
        prior=os.environ.get("ZK_JUDGE_PRIOR")
        if phase=="base" and prior:
            assert re.fullmatch(r"[a-z0-9_-]+",prior)
            while self.remote("judge",f"if test -s {prior}.code; then echo done; elif test -s {prior}.pid && kill -0 $(cat {prior}.pid) 2>/dev/null; then echo busy; else echo done; fi")=="busy":
                self.deadline()
                self.record("waiting-for-judge",prior=prior)
                time.sleep(20)
        self.job("judge","check"+phase,
                 f"python3 -B ten/mark.py {self.z} {phase} {h} --workers {self.workers}",
                 background=background or phase=="exam")

    def gpu(self,step,cmd,*,background=False):
        pre="sha256sum --quiet -c ten/manifest.sha256\nsha256sum --quiet -c rp03/evidence/tokenizer.sha256\n"
        self.job("gpu",step,pre+cmd,background=background)

    def line(self):
        z=self.z
        self.job("judge","questions",f"python3 -B ten/mark.py {z} questions --workers {self.workers}")
        self.inputs("questions")
        self.gpu("base",f".venv/bin/python ten/infer.py {z} base")
        self.pass_back("base")
        self.inputs("first")
        self.gpu("first",f"train-env/bin/python ten/learn.py {z} first")
        if z:
            self.gpu("mentor",f".venv/bin/python ten/infer.py {z} mentor")
            self.pass_back("mentor")
            self.inputs("second")
            self.gpu("second",f"train-env/bin/python ten/learn.py {z} second")
            self.inputs("examquestions")
        self.gpu("exam",f".venv/bin/python ten/infer.py {z} exam")
        self.pass_back("exam")
        self.gpu("archive",f".venv/bin/python ten/archive.py {z}")
        filename,h=self.fetch("gpu","adapters.tar")
        check(z,self.home/filename,h,self.home)
        self.wait("judge","checkexam")
        self.record("line-complete",sha256=h)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("line",type=int,choices=[0,*range(11,21)])
    ap.add_argument("--folder",type=Path,default=Path("runs/rp10"))
    ap.add_argument("--workers",type=int,required=True,choices=range(1,9))
    opt=ap.parse_args()
    controller=Controller(opt.line,opt.folder,opt.workers)
    controller.line()

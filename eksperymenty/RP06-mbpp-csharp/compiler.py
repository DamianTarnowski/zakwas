"""RP06/07/08. Reuse Roslyn compiler metadata only. Every program runs in a fresh sandbox."""
import atexit
import base64
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import select
import subprocess
import sys
import tempfile
import threading
import time

import local_judge as judge

# Same unprivileged user namespace, no network, no home, read-only SDK and isolated tmpfs.
BOX=["/usr/bin/bwrap","--unshare-all","--die-with-parent","--new-session","--cap-drop","ALL","--clearenv",
     "--ro-bind","/usr","/usr","--tmpfs","/usr/local","--remount-ro","/usr/local",
     "--symlink","usr/lib","/lib","--symlink","usr/bin","/bin","--symlink","usr/lib64","/lib64",
     "--ro-bind","/usr/lib/dotnet","/dotnet","--dev","/dev","--proc","/proc",
     "--perms","1777","--tmpfs","/tmp","--chdir","/tmp",
     "--setenv","PATH","/usr/bin:/bin","--setenv","HOME","/tmp",
     "--setenv","DOTNET_ROOT","/dotnet","--setenv","DOTNET_CLI_TELEMETRY_OPTOUT","1",
     "--setenv","DOTNET_PROCESSOR_COUNT","1","--setenv","DOTNET_EnableDiagnostics","0",
     "--setenv","DOTNET_GCHeapHardLimit","0x20000000","--setenv","DOTNET_gcServer","0",
     "--setenv","LANG","C.UTF-8","--setenv","DOTNET_SYSTEM_GLOBALIZATION_INVARIANT","0"]
SERVICE=r'''
import base64,hashlib,json,sys,resource,subprocess,os
from pathlib import Path
os.umask(0o077)
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
resource.setrlimit(resource.RLIMIT_FSIZE,(131072*512,131072*512))
assert os.geteuid()!=0 and not Path("/home").exists() and not Path("/mnt/ssd").exists()
# Roslyn uses the current username to choose its local pipe. No host identities are mounted.
Path("/etc/passwd").write_text(f"compiler:x:{os.getuid()}:{os.getgid()}:compiler:/tmp:/usr/bin/false\n")
refs=sorted(Path("/dotnet/packs/Microsoft.NETCore.App.Ref").glob("11.*/ref/net11.0/*.dll"))
assert len(refs)>70
Path("refs").write_text("".join("-r:"+str(f)+"\n" for f in refs))
cmd=["/usr/bin/timeout","-k","2","30","/dotnet/dotnet","/dotnet/sdk/11.0.101/Roslyn/bincore/csc.dll",
     "-shared",*sys.argv[1:],"@refs","-out:P.dll","P.cs"]
for line in sys.stdin.buffer:
    blob=base64.b64decode(line.strip(),validate=True)
    Path("P.cs").write_bytes(blob)
    path=Path("P.dll")
    path.unlink(missing_ok=True)
    with open("diagnostic","w+b") as output:
        res=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=output,stderr=output,timeout=37)
        output.seek(0)
        first=output.read(4096)
        total=output.seek(0,2)
        if total>4096:
            output.seek(-4096,2)
            first+=output.read(4096)
    if res.returncode:
        payload=first
    else:
        payload=path.read_bytes()
    print(json.dumps([hashlib.sha256(blob).hexdigest(),res.returncode,base64.b64encode(payload).decode("ascii")]),flush=True)
'''
RUN=r'''
set -eu
umask 077
ulimit -c 0
ulimit -f 131072
cd /tmp
cat > P.dll
echo '{"runtimeOptions":{"tfm":"net11.0","framework":{"name":"Microsoft.NETCore.App","version":"11.0.0"}}}' > P.runtimeconfig.json
exec /usr/bin/timeout -k 1 10 /dotnet/dotnet ./P.dll
'''
local=threading.local()
processes=[]
lock=threading.Lock()


def close():
    with lock:
        workers=processes.copy()
        processes.clear()
    for worker in workers:retire(worker)


def retire(worker):
    if not worker.stdin.closed:worker.stdin.close()
    if worker.poll() is None:
        try:worker.wait(timeout=3)
        except subprocess.TimeoutExpired:worker.kill();worker.wait()
    worker.stdout.close()
    with lock:
        if worker in processes:processes.remove(worker)


atexit.register(close)


def compile_only(program):
    if hasattr(local,"worker") and (local.worker.poll() is not None or local.jobs>=160):
        retire(local.worker)
        del local.worker
    if not hasattr(local,"worker"):
        local.jobs=0
        local.worker=subprocess.Popen(BOX+["--tmpfs","/etc","/usr/bin/python3","-I","-B","-u","-c",SERVICE,*judge.CFLAGS.split()],
                        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=0)
        with lock:processes.append(local.worker)
    worker=local.worker
    local.jobs+=1
    payload=program.encode()
    assert len(payload)<1_000_000
    framed=base64.b64encode(payload)+b"\n"
    while framed:
        n=worker.stdin.write(framed)
        if not n:raise RuntimeError("compiler input failure")
        framed=framed[n:]
    deadline=time.monotonic()+42
    raw=bytearray()
    fd=worker.stdout.fileno()
    while not raw.endswith(b"\n"):
        remaining=deadline-time.monotonic()
        if remaining<=0 or not select.select([fd],[],[],remaining)[0]:
            raise RuntimeError("compiler response timeout")
        chunk=os.read(fd,65536)
        if not chunk:raise RuntimeError("compiler sandbox quit")
        raw.extend(chunk)
        assert len(raw)<4_000_000
    fingerprint,rc,value=json.loads(raw)
    assert fingerprint==hashlib.sha256(payload).hexdigest()
    data=base64.b64decode(value,validate=True)
    if rc!=0:
        msg=data.decode("utf-8","replace")
        err=re.findall("error (CS[0-9]+)",msg)
        if err and "P.cs(" in msg and rc not in (124,137):return None,err[0]
        raise RuntimeError("compiler environment failed "+str(rc))
    assert data.startswith(b"MZ") and len(data)>512
    return data,""


def sandbox(source,marker,compile_only_flag=False):
    try:
        artifact,error=compile_only(source)
    except Exception:
        if hasattr(local,"worker"):
            retire(local.worker)
            del local.worker
        raise
    if artifact is None:return "compile",error
    if compile_only_flag:return "compiled",""
    # No source text, compiler pipes, prior programs or working directories inside execution box.
    with tempfile.TemporaryFile() as logs:
        r=subprocess.run(BOX+["/bin/sh","-c",RUN],input=artifact,stdout=logs,stderr=logs,timeout=18)
        end=logs.seek(0,2)
        logs.seek(0)
        data=logs.read(4096)
        if end>4096:
            logs.seek(-4096,2)
            data+=logs.read(4096)
    out=data.decode("utf-8","replace")
    if r.returncode==0 and marker+":PASS" in out:return "pass",""
    if r.returncode==12 and marker+":FAIL" in out:return "wrong",""
    if marker+":THREW" in out:return "exception",""
    if r.returncode in (124,137):return "timeout",""
    if any(w in out for w in ["You must install","Could not execute","bwrap:","error while loading shared"]):
        raise RuntimeError("runtime environment failed")
    return "runtime",str(r.returncode)


def enable():
    assert Path(".rp-owner").is_file() and os.geteuid()!=0
    assert hashlib.sha256(Path("local_judge.py").read_bytes()).hexdigest()=="119bc47fae17eab3eed478680db178faa4ff4bab11c25ea52b21f031e1938849"
    judge.sandbox=sandbox


def verify():
    from concurrent.futures import ThreadPoolExecutor
    from exam_data import lines
    import score,structural
    start=time.monotonic()
    q={v["id"]:v for v in json.loads(Path("questions.json").read_bytes())}
    ck={v["id"]:v for v in json.loads(Path("checks.json").read_bytes())}
    baseline=lines(Path("named/evidence/judge.M0.jsonl"))
    text=lines(Path("named/evidence/exam.M0.jsonl"))
    assert set(q)==set(ck)==set(baseline)==set(text) and len(q)==158
    enable()
    judge.validate([],{},3)
    structural.probes()
    def one(k):
        a=score.one(q[k],ck[k],text[k]["text"])
        return (a["verdict"],a["detail"])==(baseline[k]["verdict"],baseline[k]["detail"])
    with ThreadPoolExecutor(4) as pool:
        results=list(pool.map(one,q))
    close()
    print("RP01-X replicated",sum(results),"/",len(results),round(time.monotonic()-start,1),"sec",flush=True)
    assert all(results)


if __name__=="__main__":
    if sys.argv[1]=="verify":
        verify()
    else:
        import runpy
        assert sys.argv[1] in ("mbpp_judge.py","extra_judge.py","structural_judge.py","wrapper.py")
        assert Path("checkcompiler3.code").read_text().strip()=="0"
        enable()
        sys.argv=sys.argv[1:]
        try:runpy.run_path(sys.argv[0],run_name="__main__")
        finally:close()

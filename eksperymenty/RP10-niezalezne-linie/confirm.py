"""Confirm E05's existing 'awaria' verdict separately from a transient worker incident."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

def check(sprawdz,tasks,records,dest):
    flagged=[v for v in records if v["kategoria"]=="awaria"]
    if not flagged:return
    assert "--unshare-all" in sprawdz.BWRAP and "--clearenv" in sprawdz.BWRAP
    print("isolated worker confirmations required",len(flagged),flush=True)
    tested={}
    with Path(dest).open("a") as out:
        for v in flagged:
            key=v["id"]
            code=sprawdz.wytnij_kod(v["tekst"])
            stamp=hashlib.sha256((key+"\0"+code).encode()).hexdigest()
            if stamp in tested:continue
            with tempfile.TemporaryFile() as logs:
                worker=object.__new__(sprawdz.Robotnik)
                worker.p=subprocess.Popen(sprawdz.BWRAP,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=logs,bufsize=0)
                try:
                    state,response=worker.wyslij(sprawdz.ROZRUCH,sprawdz.LIMIT_STARTU_S)
                    assert state=="ok" and response["wyniki"]==["=2"]
                    state,response=worker.wyslij(sprawdz.praca(stamp,code,tasks[key]),sprawdz.LIMIT_S)
                    exitcode=worker.p.wait(timeout=4) if state=="awaria" else None
                finally:worker.zabij()
                logs.seek(0)
                text=logs.read(4096).decode("utf-8","replace").lower()
            reason="stack" if "stack overflow" in text else "memory" if "outofmemory" in text or "out of memory" in text else "other"
            row=dict(id=key,digest=stamp,state=state,exit_code=exitcode,reason=reason)
            tested[stamp]=row
            out.write(json.dumps(row)+"\n")
            out.flush()
            assert state=="awaria" and exitcode!=0, "worker incident did not reproduce"
    print("isolated worker confirmations completed",len(tested),flush=True)

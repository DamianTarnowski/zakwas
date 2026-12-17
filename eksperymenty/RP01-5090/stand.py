"""R620, unprivileged user. Stage the exact AZ01 judge with the R620 SDK layout."""
from pathlib import Path
import hashlib
import json
import re
import sys
import subprocess
import time

def setup():
    assert Path(".rp-owner").is_file()
    assert hashlib.sha256(Path("questions.json").read_bytes()).hexdigest()=="a9378321a13e50b41ef0807a5d503e3bad69dc581b73374a14cd82850bbea53b"
    assert hashlib.sha256(Path("checks.json").read_bytes()).hexdigest()=="cb293320321af1b58064b4aca71642a2129990d19b31b0bcfe0b2e8bf03f1f99"
    source=Path("judge.py").read_text()
    for before,after in [
        ('Path("/opt/dotnet")','Path("/usr/lib/dotnet")'),
        ('"sudo","-n","/usr/bin/bwrap"','"/usr/bin/bwrap"'),
        ('"--uid","65534","--gid","65534","--cap-drop"','"--cap-drop"'),
        ('"--ro-bind","/usr","/usr"','"--ro-bind","/usr","/usr","--tmpfs","/usr/local","--remount-ro","/usr/local"'),
    ]:
        assert source.count(before)==1
        source=source.replace(before,after)
    Path("local_judge.py").write_text(source)
    questions=json.loads(Path("questions.json").read_text())
    checks=json.loads(Path("checks.json").read_text())
    assert len(questions)==len(checks)==158 and sum(len(c["assertions"]) for c in checks)==1102
    for folder in ("named","detail","solve"):
        if folder=="solve":
            for q,c in zip(questions,checks):
                assert q["id"]==c["id"]
                old=q["name"]
                pattern=re.compile(r"\b"+re.escape(old)+r"(?=\s*\()")
                q["signature"],n=pattern.subn("Solve",q["signature"])
                assert n==1 and all(pattern.search(v) for v in c["assertions"])
                q["name"]="Solve"
                q["text"]=pattern.sub("Solve",q["text"])
                c["assertions"]=[pattern.sub("Solve",v) for v in c["assertions"]]
        for name,obj in [("questions",questions),("checks",checks)]:
            Path(folder,f"{name}.json").write_text(json.dumps(obj,ensure_ascii=False)+"\n")

def preflight():
    for part in ("named","solve"):
        start=time.monotonic()
        subprocess.run([sys.executable,"../local_judge.py","preflight","--workers","6"],cwd=part,check=True)
        print(part,"preflight",round(time.monotonic()-start,2),flush=True)

if __name__=="__main__":
    setup()
    preflight()

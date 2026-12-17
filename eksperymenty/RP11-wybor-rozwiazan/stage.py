"""Prepare explicit source bundles for the two RP11 hosts without disturbing RP10."""
from pathlib import Path
import ast
import tarfile
import hashlib
import io
import sys

source=Path(__file__).resolve().parent
root=Path(sys.argv[1])
root.mkdir(parents=True,exist_ok=True)
for path in source.glob("*.py"):ast.parse(path.read_bytes())
for kind,files in (("gpu",["likelihood.py","students.py"]),("judge",["prepare.py","verify.py"])):
    archive=root/f"rp11-{kind}.tgz"
    checks=[]
    with tarfile.open(archive,"w:gz") as t:
        for name in files+["manifest.sha256"]:
            raw=((source/name).read_bytes() if name!="manifest.sha256" else "".join(checks).encode())
            item=tarfile.TarInfo("eleven/"+name)
            item.size=len(raw)
            item.mode=0o600
            t.addfile(item,io.BytesIO(raw))
            checks.append(hashlib.sha256(raw).hexdigest()+"  eleven/"+name+"\n")
    print(hashlib.sha256(archive.read_bytes()).hexdigest()+"  "+archive.name)

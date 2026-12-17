"""Create small, explicit source bundles for the two hosts without credentials or raw data."""
from pathlib import Path
import argparse
import ast
import hashlib
import io
import tarfile

HERE=Path(__file__).resolve().parent
TRAIN=HERE.parent/"RP03-budzet-nauczyciela"


def bundle(root,name,files):
    path=root/(name+".tgz")
    sha=[]
    with tarfile.open(path,"w:gz") as tar:
        def add(f,blob):
            member=tarfile.TarInfo("ten/"+f)
            member.size=len(blob)
            member.mode=0o600
            tar.addfile(member,io.BytesIO(blob))
        for f in files:
            src=f.read_text(encoding="utf-8").encode()
            ast.parse(src)
            add(f.name,src)
            sha.append(hashlib.sha256(src).hexdigest()+"  ten/"+f.name)
        add("manifest.sha256",("\n".join(sha)+"\n").encode())
    print(hashlib.sha256(path.read_bytes()).hexdigest()+"  "+path.name)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("folder",type=Path)
    opt=ap.parse_args()
    opt.folder.mkdir(exist_ok=True,parents=True)
    for f in HERE.glob("*.py"):ast.parse(f.read_bytes())
    common=[HERE/"protocol.py"]
    bundle(opt.folder,"rp10-gpu",common+[HERE/f for f in ("learn.py","infer.py","archive.py")]+
           [TRAIN/f for f in ("train.py","study.py","audit.py","budget.py")])
    bundle(opt.folder,"rp10-judge",common+[HERE/f for f in ("corpus.py","mark.py","deliver.py","confirm.py")])

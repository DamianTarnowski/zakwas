"""Retain the server's own inference logs as inert data, no unpacking on the controller."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import re
import tarfile

ENTRY=re.compile(r"(?:(?:detail|rp03|rp05|rp06|rp07)/)?evidence/[\w-]+\.server\.log")
TOP=re.compile(r"[a-z0-9][a-z0-9_-]*\.(?:log|code)")


def digest(f):
    with f.open("rb") as file:return hashlib.file_digest(file,"sha256").hexdigest()


def create(path):
    assert Path("generate.py").is_file() and Path("rp10").is_dir()
    names=[f for f in Path(".").iterdir() if TOP.fullmatch(f.name)]
    for folder in ("evidence","detail/evidence","rp03/evidence","rp05/evidence","rp06/evidence","rp07/evidence"):
        names.extend(Path(folder).glob("*.server.log"))
    hashes={}
    with tarfile.open(path,"w:gz",compresslevel=2,format=tarfile.GNU_FORMAT) as tf:
        for f in sorted(names):
            name=f.as_posix()
            assert ENTRY.fullmatch(name) or TOP.fullmatch(name)
            assert f.is_file() and f.resolve().is_relative_to(Path.cwd()) and not f.is_symlink()
            hashes[name]=digest(f)
            tf.add(f,arcname=name,recursive=False)
        manifest=json.dumps(hashes,sort_keys=True).encode()
        info=tarfile.TarInfo("checksums.json")
        info.size=len(manifest)
        tf.addfile(info,io.BytesIO(manifest))
    print(digest(path)," "+path.name,len(hashes),"logs")


def verify(path,h):
    assert digest(path)==h
    got={}
    expected=None
    total=0
    with tarfile.open(path,"r|gz") as tf:
        for rec in tf:
            assert rec.isfile() and not rec.issparse()
            if rec.name=="checksums.json":
                assert expected is None and rec.size<1000000
                expected=json.loads(tf.extractfile(rec).read())
                continue
            assert ENTRY.fullmatch(rec.name) or TOP.fullmatch(rec.name)
            assert rec.name not in got and len(got)<3000
            total+=rec.size
            assert total<8*1024**3 and rec.size<600*1024**2
            data=tf.extractfile(rec)
            item=hashlib.sha256()
            while b:=data.read(1024**2):item.update(b)
            got[rec.name]=item.hexdigest()
    assert got==expected and "evidence/M0.server.log" in got
    print(len(got),"verified files,",total,"bytes,",h)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("archive",type=Path)
    ap.add_argument("--verify")
    opt=ap.parse_args()
    if opt.verify:verify(opt.archive,opt.verify)
    else:create(opt.archive)

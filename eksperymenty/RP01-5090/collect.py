"""Read back plain evidence only. Never unpack arbitrary paths or run remote code on the controller."""
from pathlib import Path
import argparse
import hashlib
import re
import tarfile

ENTRY = re.compile(r"(?:(?:evidence|named|solve|timing|detail|group|rp03|rp05|rp06|rp07|rp10|candidates)/){0,3}[A-Za-z0-9][A-Za-z0-9_.-]{0,135}\.(?:csv|jsonl?|txt|log|sha256|code|tsv)")
LIMIT = 384 * 1024**2

def extract(src, dest, expected):
    assert re.fullmatch(r"[a-f0-9]{64}",expected)
    assert src.is_file() and src.stat().st_size < LIMIT and not dest.exists()
    with src.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==expected
    total=0
    seen=set()
    dest.mkdir()
    with tarfile.open(src, mode="r|gz") as archive, (dest/"collected.sha256").open("x", encoding="ascii", newline="\n") as out:
        for rec in archive:
            name=rec.name
            assert ENTRY.fullmatch(name) and rec.isfile() and not rec.issparse(), name[:140]
            assert name.casefold() not in seen and len(seen)<2500
            seen.add(name.casefold())
            total+=rec.size
            assert total<LIMIT and 0<=rec.size<=64*1024**2
            data=archive.extractfile(rec).read()
            assert len(data)==rec.size
            path=dest/name
            assert path.resolve().is_relative_to(dest.resolve()) and not path.is_reserved()
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open("xb") as file:
                file.write(data)
            out.write(hashlib.sha256(data).hexdigest()+"  "+name+"\n")
    assert len(seen)>0
    print(len(seen),"regular files,",total,"bytes")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("archive",type=Path)
    ap.add_argument("folder",type=Path)
    ap.add_argument("sha256")
    opt=ap.parse_args()
    extract(opt.archive,opt.folder,opt.sha256)

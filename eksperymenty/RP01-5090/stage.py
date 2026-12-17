"""Build the small upload on the controller, after verifying the adapter and reference archive."""
import ast
import hashlib
from pathlib import Path
import shutil
import sys
import tarfile

here=Path(__file__).resolve().parent
az=here.parent/"AZ01-transfer-csharp"
raw=Path(sys.argv[1]).resolve()
ref=raw/"azure-reference"
folder=raw/"pilot"
folder.mkdir(exist_ok=True)
for path in ("convert.py","generate.py","gpu.py","init.sh"):
    src=(az if path in ("convert.py","generate.py") else here)/path
    txt=src.read_text(encoding="utf-8")
    if path=="generate.py":
        txt=txt.replace("on the Azure host only","for RP01").replace('"--no-webui","--no-warmup"','"--no-webui","--no-warmup","-ngl","all","-lv","4"')
        txt=txt.replace('str(Path("bin").resolve())}', 'str(Path("bin").resolve())+":"+os.environ.get("LD_LIBRARY_PATH","")}')
        assert '"-ngl","all"' in txt and 'os.environ.get("LD_LIBRARY_PATH"' in txt
    if path.endswith(".py"):
        ast.parse(txt)
    (folder/path).write_text(txt,encoding="utf-8",newline="\n")
refs=((ref/"evidence/base.sha256").read_text().splitlines()+
      [s for s in (ref/"evidence/converted.sha256").read_text().splitlines() if s.endswith("U1-z4.gguf")])
assert len(refs)==2
(folder/"parity.sha256").write_text("\n".join(refs)+"\n",encoding="ascii",newline="\n")
files=["e05/test-nowe.zadania.jsonl","e05/test-znane.zadania.jsonl","questions.json"]
for path in files:
    (folder/path).parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(ref/path,folder/path)
names=[s.split("  ")[1] for s in (raw/"adapters.sha256").read_text().splitlines() if "/e05-z4/U1/" in s]
assert len(names)==2
for path in names:
    (folder/path).parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(raw/path,folder/path)
paths=sorted(p for p in folder.rglob("*") if p.is_file() and p.name!="pilot.sha256")
assert len(paths)==10 and not (folder/"checks.json").exists()
rows=[hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.relative_to(folder).as_posix() for p in paths]
(folder/"pilot.sha256").write_text("\n".join(rows)+"\n",encoding="ascii",newline="\n")
with tarfile.open(raw/"pilot.tar","w") as tar:
    for path in paths+[folder/"pilot.sha256"]:
        tar.add(path,arcname=path.relative_to(folder).as_posix())
print("pilot",len(paths),"files + manifest")

"""R620 only. Generate the same clean training bundle beside the verification data."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tarfile

HERE = Path(__file__).resolve().parent
SOURCE=Path("/mnt/ssd/zakwas")
sys.path.insert(0,str(SOURCE/"kod"))
import dane_kod
import sprawdz


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(root):
    assert (SOURCE/'kod/sprawdz.py').is_file()
    folder = root/"transfer"
    data = folder/"rp03/data"
    data.mkdir(exist_ok=True,parents=True)
    ref = HERE/"sumy.txt"
    known = {s[66:]:s[:64] for s in ref.read_text(encoding="utf-8").splitlines() if s[64:66]=="  "}
    def read(rel):
        path=SOURCE/rel
        assert sha(path)==known[rel], rel
        return dane_kod.wczytaj(path)
    for name in ("test.skroty.txt","test.szablony-nowe.txt"):
        rel = "dane/e05/"+name
        assert sha(SOURCE/rel)==known[rel]
        (data/name).write_bytes((SOURCE/rel).read_bytes())
    for name,n in (("test.skroty.txt",540),("test.szablony-nowe.txt",9)):
        assert len(set((data/name).read_text(encoding="utf-8").splitlines()))==n
    files=[data/"test.skroty.txt",data/"test.szablony-nowe.txt"]
    for z in (4,5,6):
        tasks=read(f"dane/e05/z{z}-pulaB.wzorce.jsonl")
        byid={r["id"]:r for r in tasks}
        assert len(byid)==len(tasks)==450
        def save(name,rows):
            path=data/f"{name}-z{z}.jsonl"
            assert len({r["id"] for r in rows})==len(rows)
            assert all(set(r)=={"id","szablon","sygnatura","opis","odpowiedz"} for r in rows)
            dane_kod.kontrola_przecieku(rows,*files[:2])
            with path.open("w",encoding="utf-8",newline="\n") as out:
                for v in rows:
                    assert all(v[f]==byid[v["id"]][f] for f in ["szablon","sygnatura","opis"])
                    assert v["odpowiedz"].strip()
                    out.write(json.dumps(v,ensure_ascii=False)+"\n")
            files.append(path)
            print(name,z,len(rows))
        fence=chr(96)*3
        def code(text):return fence+"csharp\n"+text+"\n"+fence
        for arm,teacher,name in (("U0","M0","B"),("U1","G1","S")):
            prefix=f"wyniki/E05/z{z}/pulaB-{teacher}.proby"
            trials=read(prefix+".jsonl")
            verdicts=read(prefix+".oceny.jsonl")
            answers={(r["id"],r["proba"]):r["tekst"] for r in trials}
            ok={(v["id"],v["proba"]) for v in verdicts if v["dobrze"]}
            expected={(key,i) for key in byid for i in range(4)}
            assert set(answers)==expected=={(v["id"],v["proba"]) for v in verdicts}
            assert len(answers)==len(verdicts)==len(trials)==1800
            picked={key:min(i for i in range(4) if (key,i) in ok) for key in {k for k,_ in ok}}
            rows=read(f"wyniki/E05/z{z}/{arm}.dane.jsonl")
            assert set(picked)=={r["id"] for r in rows}
            for r in rows:
                key=r["id"]
                assert r["odpowiedz"]==code(sprawdz.wytnij_kod(answers[key,picked[key]]))
            save(name+"2",[r for r in rows if picked[r["id"]]<2])
            save(name+"4",rows)
        save("W",[dict(id=r["id"],szablon=r["szablon"],sygnatura=r["sygnatura"],
                       opis=r["opis"],odpowiedz=code(r["wzorzec_kod"])) for r in tasks])
    assert len(files)==17
    manifest=folder/"rp03/input.sha256"
    manifest.write_text("".join(f"{sha(f)}  {f.relative_to(folder).as_posix()}\n" for f in files),encoding="ascii",newline="\n")
    with tarfile.open(root/"students.tgz","w:gz") as tar:
        for f in files+[manifest]:
            tar.add(f,arcname=f.relative_to(folder).as_posix())
    print(sha(root/"students.tgz"), " students.tgz")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=Path)
    stage(ap.parse_args().root)

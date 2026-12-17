"""Foreground runner for an ordered group of RP10 lines after the initial measurement.

One active calculation per host. The next GPU job can run while R620 checks a
different line. No worker survives its phase, no account API or scheduled job.
"""
import argparse
import json
from pathlib import Path
from archive import check
from controller import Controller


def run(numbers,folder,workers):
    assert 2<=len(numbers)<=3 and numbers==list(range(numbers[0],numbers[-1]+1))
    assert min(numbers)>=12 and max(numbers)<=20
    completed=set()
    for line in range(11,numbers[-1]+1):
        trace=folder/f"L{line}-timeline.jsonl"
        if trace.exists() and any(json.loads(r)["event"]=="line-complete" for r in trace.read_bytes().splitlines()):
            completed.add(line)
    assert set(range(11,numbers[0]))<=completed,"preceding lines are not complete"
    assert not completed.intersection(numbers),"resume only unfinished lines"
    group=[Controller(line,folder,workers) for line in numbers]
    code=group[0].remote("judge","cat /mnt/ssd/zakwas/wyniki/RP10/target.txt")
    assert code=="20"
    pending=None
    archived=None
    receipts={}

    def release():
        nonlocal pending
        if pending is None:return
        other,step=pending
        other.wait("judge",step)
        if step=="checkexam":
            assert other.z in receipts
            other.record("line-complete",sha256=receipts[other.z])
        pending=None

    def download():
        nonlocal archived
        if archived is None:return
        file,h=archived.fetch("gpu","adapters.tar")
        check(archived.z,archived.home/file,h,archived.home)
        receipts[archived.z]=h
        archived=None

    for c in group:
        c.job("judge","questions",f"python3 -B ten/mark.py {c.z} questions --workers {workers}")
    for c in group:
        c.inputs("questions")
        c.gpu("base",f".venv/bin/python ten/infer.py {c.z} base")
        release()
        c.pass_back("base",background=True)
        pending=(c,"checkbase")
    for c in group:
        assert pending[0] is not c
        c.inputs("first")
        c.gpu("first",f"train-env/bin/python ten/learn.py {c.z} first")
        c.gpu("mentor",f".venv/bin/python ten/infer.py {c.z} mentor")
        release()
        c.pass_back("mentor",background=True)
        pending=(c,"checkmentor")
    for c in group:
        assert pending[0] is not c
        c.inputs("second")
        c.gpu("second",f"train-env/bin/python ten/learn.py {c.z} second",background=True)
        download()
        c.wait("gpu","second")
        c.inputs("examquestions")
        c.gpu("exam",f".venv/bin/python ten/infer.py {c.z} exam")
        release()
        c.pass_back("exam")
        pending=(c,"checkexam")
        c.gpu("archive",f".venv/bin/python ten/archive.py {c.z}")
        archived=c
    download()
    release()
    assert set(receipts)==set(numbers)
    print("verified group",numbers,flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("lines",nargs="+",type=int)
    ap.add_argument("--folder",type=Path,default=Path("runs/rp10"))
    ap.add_argument("--workers",type=int,required=True,choices=range(1,9))
    opt=ap.parse_args()
    run(opt.lines,opt.folder,opt.workers)

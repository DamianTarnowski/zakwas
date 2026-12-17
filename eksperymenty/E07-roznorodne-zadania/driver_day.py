"""Foreground runner for bounded stages of today's commission. No account credentials or clocks that provision instances."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import time
from bridge_day import Session, HOME, HOST, record, now
from schema_day import sha, split, load, verify_input


def await_file(s,label,job):
    split(job)
    while True:
        s.time_left()
        cmd = f"""
end=$((SECONDS+45))
while test ! -f outgoing/{job}.json.gz && [ $SECONDS -lt $end ]; do
 if test -s jobs/{label}.code; then break; fi
 if ! test -s jobs/{label}.pid || ! kill -0 "$(cat jobs/{label}.pid)" 2>/dev/null; then break; fi
 sleep 2
done
if test -f outgoing/{job}.json.gz; then echo ready
elif test -s jobs/{label}.code; then echo failed
elif test -s jobs/{label}.pid && kill -0 "$(cat jobs/{label}.pid)" 2>/dev/null; then echo running
else echo lost; fi"""
        state = s.remote("gpu",cmd)
        if state=="ready":
            return
        if state!="running":
            raise RuntimeError(label+" did not produce "+job)


def batch_teachers(s,jobs,callback):
    label = s.generate(jobs,blocking=False)
    for job in jobs:
        await_file(s,label,job)
        s.answers(job)
        s.teacher(job)
        callback(job)
    s.wait("gpu",label)


def prior_group(s,start,end):
    for z in range(start,end+1):
        s.prior(z)


def gate(s,load_prior=True):
    # The upload/conversion of stored RP10 weights uses the CPU and link while 14B runs.
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(prior_group,s,11,20) if load_prior else None
        jobs = [f"gate{j}" for j in range(1,11)]
        def on_first(job):
            s.input("redo"+str(split(job)[1]))
            if future and future.done():
                future.result()
        batch_teachers(s,jobs,on_first)
        jobs = [f"redo{j}" for j in range(1,11) if load(HOME/f"in-redo{j}.json.gz")]
        if jobs:
            batch_teachers(s,jobs,lambda _:None)
        if future:
            future.result()
    record("gate-batches-complete")


def level(s):
    # Verify all generated batches are stored and copied before releasing just the 14B weights.
    for z in range(1,11):
        for prefix in ("gate","redo"):
            if prefix=="redo" and not load(HOME/f"in-redo{z}.json.gz"):
                continue
            job = prefix+str(z)
            assert sha(HOME/(job+".json.gz"))==s.remote("judge",f"sha256sum /mnt/ssd/zakwas/wyniki/E07/{job}/answers.json.gz").split()[0]
    s.remote("gpu","""if test -f weights/14B.gguf; then
 test ! -L weights/14B.gguf
 echo 'c1e659736d89ac1065fb495330fb824d94001974a4bfa78e7270e43476a8d940  weights/14B.gguf' | sha256sum --quiet -c -
 unlink weights/14B.gguf
fi
test ! -e weights/14B.gguf""")
    record("gate-model-released")
    s.prepare("qualify")
    s.input("level1")
    for n in (1,2):
        job = "level"+str(n)
        s.generate([job])
        s.answers(job)
        s.teacher(job)
        s.prepare("freeze"+str(n))
        if s.remote("judge","if test -s outgoing/frozen.json.gz; then echo yes; else echo no; fi")=="yes":
            break
        assert n==1
        s.input("level2")
    s.input("frozen")
    s.get("judge","gate-report.json")
    report = load(HOME/"gate-report.json")
    assert report["frozen_sha"]==sha(HOME/"frozen.json.gz")
    record("frozen",kept=report["kept"],qualified=report["qualified"],hits=report["level_hits"],size=report["pool"])


def exam_later(s,jobs,lane):
    assert jobs
    for j in jobs:
        split(j)
    label = lane+"-"+jobs[0]+"-"+jobs[-1]
    s.start("judge",label,"\n".join(f"python3 -B -u data_day.py score {j} {lane}" for j in jobs))
    return label


def fixed(s,keys,release=True):
    for job in keys:
        kind,z = split(job)
        assert kind in ("old","wide","zero")
        s.generate([job])
        s.answers(job)
        if kind in ("old","zero"):
            exam_later(s,[job],"ext")
        if kind in ("wide","zero"):
            exam_later(s,[job],"int")
        if kind=="wide" and release:
            s.clear(job,sha(HOME/f"prior{z}.tar"))


def receive_training(s,job):
    # Start inference immediately. Check and send weights to R620 during inference.
    label = s.generate([job],blocking=False)
    h = s.weights(job)
    s.wait("gpu",label)
    s.answers(job)
    s.clear(job,h)
    record("line-collected",job=job)


def first(s):
    record("first-start")
    s.generate(["base21"])
    s.answers("base21")
    pending = s.teacher("base21",blocking=False)
    # Do not keep the GPU idle waiting for uploaded historical tensors.
    ready = s.remote("gpu","if test -s jobs/prior11.code && grep -qx 0 jobs/prior11.code; then echo ready; fi")=="ready"
    if ready:
        fixed(s,["old11"])
    s.wait("judge",pending)
    s.input("first21")
    s.train("test21","first")
    s.generate(["mentor21"])
    s.answers("mentor21")
    pending = s.teacher("mentor21",blocking=False)
    fixed(s,["zero0"])
    s.wait("judge",pending)
    s.input("second21")
    s.train("test21","second")
    receive_training(s,"test21")
    exam_later(s,["test21"],"ext")
    exam_later(s,["test21"],"int")
    if not ready:
        s.wait("gpu","prior11")
        fixed(s,["old11"])
    fixed(s,["wide11"])
    record("first-finished")


def assigned(s):
    last = int(s.remote("judge","cat /mnt/ssd/zakwas/wyniki/E07/target.txt"))
    assert last in (28,30)
    return last


def group(s,lines):
    assert 1<=len(lines)<=4 and min(lines)>=22 and max(lines)<=assigned(s)
    assert lines==list(range(lines[0],lines[-1]+1))
    # A finite set of GPU stages. R620 holds a single internal lane, ordered by dependencies.
    def base(job):
        s.input("first"+str(split(job)[1]))
    batch_teachers(s,["base"+str(z) for z in lines],base)
    with ThreadPoolExecutor(max_workers=1) as pool:
        def finish(z):
            s.teacher(f"mentor{z}")
            s.input(f"second{z}")
        pending = {}
        for z in lines:
            s.train(f"test{z}","first")
            s.generate([f"mentor{z}"])
            s.answers(f"mentor{z}")
            pending[z] = pool.submit(finish,z)
        for z in lines:
            pending[z].result()
            job = f"test{z}"
            s.train(job,"second")
            receive_training(s,job)
            exam_later(s,[job],"ext")
            exam_later(s,[job],"int")


def extra(s,job):
    kind,z = split(job)
    assert kind in ("mix","four","eight")
    last = assigned(s)
    assert (kind=="eight" and z==0) or (kind=="mix" and z+10<=last) or (kind=="four" and z<=last)
    s.prepare(job)
    data = s.input(job)
    steps = 120
    if kind!="mix":
        from fractions import Fraction
        arm = "X4" if kind=="four" else "X8"
        denom = sum(len(load(HOME/f"in-second{n}.json.gz")["U0"]) for n in range(21,last+1))
        steps = min(480 if kind=="four" else 1200,round(Fraction(120*len(data[arm])*(last-20),denom)))
        assert s.remote("judge",f"grep '^steps ' jobs/prep-{job}.log").split()[:2] == ["steps",str(steps)]
    s.train(job,"all",steps)
    receive_training(s,job)
    exam_later(s,[job],"ext")
    exam_later(s,[job],"int")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase",choices=("gate","level","first","group","fixed","extra","prior"))
    parser.add_argument("jobs",nargs="*")
    opt = parser.parse_args()
    s = Session()
    record("driver",phase=opt.phase,jobs=opt.jobs)
    if opt.phase=="gate":
        gate(s)
    elif opt.phase=="level":
        level(s)
    elif opt.phase=="first":
        first(s)
    elif opt.phase=="group":
        group(s,list(map(int,opt.jobs)))
    elif opt.phase=="fixed":
        fixed(s,opt.jobs)
    elif opt.phase=="extra":
        for job in opt.jobs:
            extra(s,job)
    elif opt.phase=="prior":
        prior_group(s,*map(int,opt.jobs))
    record("finished",phase=opt.phase,jobs=opt.jobs)


if __name__=="__main__":
    main()

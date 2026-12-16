"""Compare first complete clock runs. Count verbatim matches after trimming outer whitespace."""
import argparse
import json
from pathlib import Path


def read(path):
    rows = [json.loads(v) for v in path.read_text(encoding="utf-8").splitlines()]
    result = {v["id"]: v for v in rows}
    assert len(result)==len(rows)
    return result


def compare(ref, raw):
    def part(arm, which):
        n = {"znane":360, "nowe":180}[which]
        key = f"{which}.{arm}"
        mac_name = ("" if arm=="M0" else arm+".")+"test-"+which+".jsonl"
        mac = read(ref/"e05"/mac_name)
        times = []
        counts = []
        trials = []
        for parent,stem in ((ref,key),(raw,key),(raw,"recheck_"+key)):
            root = parent/"evidence"
            stat = json.loads((root/(stem+".stat.json")).read_text(encoding="utf-8"))
            rows = read(root/(stem+".jsonl"))
            assert stat["n"]==n==len(mac) and stat["resumed"]==0 and set(mac)==set(rows)
            assert stat["n_input"]==sum(v["input"] for v in rows.values())
            assert stat["n_generated"]==sum(v["generated"] for v in rows.values())
            assert stat["slots"]==16 and stat["arm"]==arm
            assert bool(stat["adapters"])==(arm!="M0")
            times.append(stat["elapsed"])
            counts.append(stat["n_generated"])
            trials.append(rows)
        az,gpu,repeat=trials
        assert all(az[k]["prompt_hash"]==gpu[k]["prompt_hash"]==repeat[k]["prompt_hash"] for k in mac)
        same = [sum(a[k]["text"].strip()==b[k][field].strip() for k in mac)
                for a,b,field in [(gpu,mac,"tekst"),(gpu,az,"text"),(gpu,repeat,"text")]]
        return dict(n=n,azure_s=times[0],gpu_s=times[1],repeat_s=times[2],
                    tokens_gpu=counts[1],tokens_repeat=counts[2],equal_mac=same[0],
                    equal_azure=same[1],equal_repeat=same[2])
    def combined(arm, which, seconds):
        rows=[part(arm,w) for w in which]
        res={k:round(sum(r[k] for r in rows),3) for k in rows[0]}
        res.update(mac_s=seconds,speedup=seconds/res["gpu_s"],
                   vs_azure=res["azure_s"]/res["gpu_s"],responses_per_s=res["n"]/res["gpu_s"])
        return res
    for name in ("base.sha256","pilot-adapter.sha256"):
        expected = "base.sha256" if name=="base.sha256" else "converted.sha256"
        assert (raw/"evidence"/name).read_text().strip() in (ref/"evidence"/expected).read_text().splitlines()
    return dict(M0=combined("M0",["znane","nowe"],166.3),U1=combined("U1-z4",["nowe"],67.2))


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("reference",type=Path)
    ap.add_argument("run",type=Path)
    args=ap.parse_args()
    print(json.dumps(compare(args.reference,args.run),indent=2))

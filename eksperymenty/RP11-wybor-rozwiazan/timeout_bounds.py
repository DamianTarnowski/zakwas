"""Post-hoc sensitivity: the widest possible t bounds if any timeout had been a pass."""
from pathlib import Path
import collections
import itertools
import json
import statistics
import math
import sys

root=Path(sys.argv[1])
counts={}
for line in range(11,21):
    vals=[json.loads(row) for row in (root/f"L{line}/exam-scores.jsonl").read_bytes().splitlines()]
    assert len({(v['arm'],v['rep'],v['id']) for v in vals})==len(vals)==4860
    counts[line]=collections.Counter((v["arm"],v["kategoria"]) for v in vals)
print("timeouts",{k:sum(t[k,"czas"] for t in counts.values()) for k in "NOL"})
for arm in ["O","L"]:
    # A t bound is the mean +/- a constant times the norm of the centered vector.
    # Convex upper and concave lower endpoints attain their outer extrema at box vertices.
    box=[]
    for t in counts.values():
        nominal=t["N","dobrze"]-t[arm,"dobrze"]
        box.append(((nominal-t[arm,"czas"])/16.2,(nominal+t["N","czas"])/16.2))
    bounds=[]
    for v in itertools.product(*box):
        avg=statistics.mean(v)
        margin=2.2621571628540993*statistics.stdev(v)/math.sqrt(10)
        bounds.append((avg-margin,avg+margin))
    print("N-"+arm,min(a for a,b in bounds),max(b for a,b in bounds))

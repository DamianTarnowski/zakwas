"""Controller-only reconciliation. Run from the worktree root after checking the evidence."""
from pathlib import Path
import gzip,json,collections,math
r=Path("runs")
a=r/"rp01"
counts=collections.Counter()
tokens=collections.Counter()
seconds=collections.Counter()
methods={
 "RP01-X":(a/"exam-full/evidence","exam.*",3160),
 "RP01-N":(a/"exam-full/evidence","solve.*",3160),
 "RP01b":(a/"exam-full/detail/evidence","exam.*",1580),
 "RP01-T repeated":(a/"exam-full/evidence","recheck_*",720),
 "RP03":(a/"block-all/rp03/evidence","*-z?",21060),
 "RP04":(a/"cross1/evidence","[zn]*",10260),
 "RP05 teachers":(a/"teachers/rp05","z*-*",22800),
 "RP05 exam":(a/"third-all/rp05/evidence","*-z?",25920),
 "RP06":(a/"mbpp1/rp06/evidence","mbpp.*",7720),
 "RP07-3":(a/"external-rp03/rp07/evidence","exam.*",6162),
 "RP07-5":(a/"external-rp05/rp07/evidence","exam.*",7584),
 "pilot T":(a/"exam-full/evidence","probe.*",32),
 "pilot train":(a/"training-all/rp03/evidence","probe.*",16)}
for label,(folder,pattern,n) in methods.items():
 for f in folder.glob(pattern+".jsonl"):
  if label in ("RP03","RP05 exam") and not f.name.startswith(("znane.","nowe.")):continue
  rows=[json.loads(line) for line in f.read_bytes().splitlines()]
  meta=json.loads(f.with_suffix(".stat.json").read_bytes())
  assert len(rows)==len({(v['id'],v.get('proba',0)) for v in rows})==meta["n"]
  assert meta["resumed"]==0
  counts[label]+=len(rows)
  seconds[label]+=meta["elapsed"]
  tokens[label]+=sum(v["tokeny"] if "tokeny" in v else v["generated"] for v in rows)
 assert counts[label]==n,(label,counts[label],n)
for folder,key in (("rp10","RP10"),("rp11","RP11")):
 for f in (r/folder).glob("L*-*.json.gz"):
  if f.name.startswith("L0-"):
   assert key=="RP10",f
   name="pilot "+key
  else:
   name=key
  with gzip.open(f,"rb") as stream:
   payload=json.load(stream)
  data=payload["answers"]
  assert len(data)==sum(v['n'] for v in payload['stats']) and all(not v["resumed"] for v in payload["stats"])
  counts[name]+=len(data)
  seconds[name]+=sum(v["elapsed"] for v in payload["stats"])
  tokens[name]+=sum(v["tokeny"] for v in data)
assert (counts["RP10"],counts["RP11"],counts["pilot RP10"])==(113940,48600,392)
print("workload / responses / generated tokens / generation seconds")
for label in counts:print(label,counts[label],tokens[label],round(seconds[label],3))
print('experiments',sum(n for l,n in counts.items() if not l.startswith("pilot")),sum(n for l,n in tokens.items() if not l.startswith("pilot")))
print('incl technical',sum(counts.values()),sum(tokens.values()))

print("generation_seconds",sum(v for k,v in seconds.items() if not k.startswith("pilot")))
print("generation_seconds_incl_technical",sum(seconds.values()))

def read(p):
    return json.loads(p.read_bytes())

# RP03/RP05 and RP10 aggregate the same wall_training field also used by RP11.
# Preparation and adapter export have separate counters. Never include the L0 pilot.
training={}
for label,n in (("RP03",39),("RP05",48)):
    summary=read(r/label.lower()/"training-summary.json")
    assert len(summary["models_by_id"])==summary["models"]==n
    value=sum(v["seconds"] for v in summary["models_by_id"].values())
    assert math.isclose(value,summary["training_sum"],abs_tol=1e-8)
    training[label]=value
expected=set(range(11,21))
measures=read(r/"rp10/measured.json")["lines"]
assert len(measures)==10 and {m["line"] for m in measures}==expected
for label,n in (("RP10",11),("RP11",9)):
    training[label]=0
    for line in sorted(expected):
        metadata=read(r/label.lower()/f"L{line}-training.json")
        models=metadata["models"]
        assert len(models)==n
        assert all(m["wall_training"]>0 for m in models.values())
        value=sum(m["wall_training"] for m in models.values())
        if label=="RP10":
            assert metadata["line"]==line
            reported=next(m["training_seconds"] for m in measures if m["line"]==line)
            assert math.isclose(value,reported,abs_tol=1e-8)
        else:
            assert all(m["z"]==line for m in models.values())
        training[label]+=value
print("training_seconds",training,sum(training.values()))

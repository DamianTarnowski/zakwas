"""Independent check of LoRA metadata, identity, shapes, seed pairing and actual training budgets."""
from pathlib import Path
import hashlib
import json
import sys
import gguf
import numpy as np
from statistics import median

import convert
from study import TOP, COMPARISONS, REFERENCE, SEED_BASE


def check(path,source):
    trained=convert.read_tensors(source)
    model=gguf.GGUFReader(path)
    assert len(model.tensors)==len(trained)==392
    alpha=model.fields["adapter.lora.alpha"]
    assert alpha.parts[alpha.data[0]].item()==160
    actual={t.name:t for t in model.tensors}
    pairs=0
    for name,value in trained.items():
        key,ab=name.rsplit(".",1)
        tensor=actual[convert.tensor_name(key+".weight")+"."+ab]
        assert value.dtype==np.float32 and tuple(value.shape)==tuple(tensor.shape)
        assert np.array_equal(tensor.data,value.T)
        if ab=="lora_a":
            assert value.shape[1]==8
            pairs+=1
        else:
            assert ab=="lora_b" and value.shape[0]==8
    assert pairs==196


def verify(at):
    times=[]
    rt=TOP/"evidence"
    for folder in Path("adaptery").glob("e*-z*/*"):
        if folder.is_dir():
            tag=folder.name+"-"+folder.parent.name.split("-")[-1]
            check(f"weights/{tag}.gguf",folder/"adapters.safetensors")
    for rep in range(1,at+1):
        for z in range(4,7):
            entries=[]
            for arm in list(COMPARISONS)+([REFERENCE] if rep==1 else []):
                tag=f"{arm}r{rep}-z{z}"
                data=json.loads((rt/(tag+".stat.json")).read_text())
                file=Path(f"weights/{tag}.gguf")
                source=TOP/f"adaptery/data-z{z}/{arm}r{rep}/adapters.safetensors"
                assert convert.digest(file)==data["gguf_sha256"]
                assert convert.digest(source)==data["weights_sha256"]
                assert convert.digest(rt/f"plan-z{z}-r{rep}.json")==data["plan_sha256"]
                assert data["steps"]==len(data["loss"])==120 and np.isfinite(data["loss"]).all()
                assert data["seed"]==SEED_BASE+10*z+rep and data["trainable"]==9232384
                assert data["arm"]==arm and data["tag"]==tag
                check(file,source)
                entries.append(data)
                times.append(data["wall_training"])
            assert len({v["trained"] for v in entries})==len(entries)
            assert len({v["initial"] for v in entries})==1
            assert len({(v["n_labels"],v["n_prompts"],v["padded"]) for v in entries[:len(COMPARISONS)]})==1
    print("verified",len(times),"students",round(min(times),3),round(median(times),3),round(max(times),3),flush=True)


if __name__=="__main__":
    verify(int(sys.argv[1]))

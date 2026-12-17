"""RP11. M0 response-token NLL, ranking and an independent uniform draw per task."""
from pathlib import Path
import gzip
import json
import random
import hashlib
import math
import sys
import time

sys.path.insert(0,str(Path.cwd()/"ten"))
import numpy as np
import torch
import torch.nn.functional as F
import train
import generate
from tokenizers import Tokenizer
from protocol import file_digest

ROOT=Path("rp11")
ARMS=("N","O","L")


def digest(s):return hashlib.sha256(s.encode()).hexdigest()


def encode(tok,q,answer):
    question=generate.prompt(q["sygnatura"],q["opis"],False)
    x=tok.encode(question,add_special_tokens=False).ids
    y=tok.encode(answer,add_special_tokens=False).ids+[151645]
    assert x[0]==151644 and x.count(151645)==2 and len(x)+len(y)<=1024
    assert y.count(151645)==1 and len(y)>1
    return (x+y,len(x))


def training_text(code):return chr(96)*3+"csharp\n"+code+"\n"+chr(96)*3


def questions(line):
    sub=Path(f"rp10/L{line}/input")
    listing={r[66:]:r[:64] for r in (sub/"questions.sha256").read_text().splitlines()}
    for name in ("B.jsonl","blocked.txt","reserved.txt"):
        path=sub/name
        assert file_digest(path)==listing[str(path)]
    data=[json.loads(s) for s in (sub/"B.jsonl").read_bytes().splitlines()]
    assert len(data)==len({r["id"] for r in data})==450
    tests=set((sub/"blocked.txt").read_text().splitlines())
    hold=set((sub/"reserved.txt").read_text().splitlines())
    assert len(tests)==540 and len(hold)==9
    for q in data:
        assert digest(q["sygnatura"]+"\n"+q["opis"])==q["skrot"] and q["skrot"] not in tests
        assert q["szablon"] not in hold
    return {q["id"]:q for q in data}


@torch.inference_mode()
def measure(model,seq):
    # For prompt length n, the logit at position n-1 predicts answer token 0.
    width=max(len(v[0]) for v in seq)
    x=np.full((len(seq),width),151643,dtype=np.int64)
    positions=[]
    labels=[]
    sizes=[]
    for j,(ids,n) in enumerate(seq):
        x[j,:len(ids)]=ids
        positions.extend(range(j*width+n-1,j*width+len(ids)-1))
        labels.extend(ids[n:])
        sizes.append(len(ids)-n)
    assert np.array_equal(x.reshape(-1)[np.array(positions)+1],labels)
    def gpu(a):return torch.as_tensor(a,dtype=torch.long,device="cuda")
    hidden=model(input_ids=gpu(x),use_cache=False,return_dict=True).last_hidden_state
    chosen=hidden.reshape(-1,hidden.shape[-1]).index_select(0,gpu(positions))
    logits=F.linear(chosen,model.embed_tokens.weight).float()
    truth=gpu(labels)
    losses=F.cross_entropy(logits,truth,reduction="none")
    # Check first and last terms directly against the log partition function.
    ind=[0,len(labels)-1]
    direct=torch.logsumexp(logits[ind],dim=1)-logits[ind,truth[ind]]
    assert torch.allclose(losses[ind],direct,atol=2e-5,rtol=1e-5)
    assert torch.isfinite(losses).all()
    loss=losses.double().cpu().numpy()
    return [float(v.mean()) for v in np.split(loss,np.cumsum(sizes)[:-1])]


def select(model,tok,line,rows):
    start=time.monotonic()
    pool=questions(line)
    assert len(rows)==len({v["id"] for v in rows})>=90
    assert [r["id"] for r in rows]==sorted(r["id"] for r in rows)
    todo={}
    for v in rows:
        k=v["id"]
        assert v["skrot"]==pool[k]["skrot"]
        assert len({c["code"] for c in v["options"]})>=2
        for c in v["options"]:
            h=digest(c["code"])
            todo.setdefault((k,h),encode(tok,pool[k],training_text(c["code"])))
    ids=sorted(todo,key=lambda e:(len(todo[e][0]),e))
    values={}
    for i in range(0,len(ids),12):
        batch=ids[i:i+12]
        nll=measure(model,[todo[k] for k in batch])
        values.update(zip(batch,nll,strict=True))
    assert set(values)==set(todo)
    rng=random.Random(line)
    selected={a:[] for a in ARMS}
    records=[]
    for v in rows:
        k=v["id"]
        options=[]
        bodies={}
        for c in v["options"]:
            h=digest(c["code"])
            seq,n=todo[k,h]
            options.append(dict(j=c["j"],sha256=h,nll=values[k,h],length=len(seq)-n,prompt=n))
            bodies[c["j"]]=c["code"]
        assert [c["j"] for c in options]==sorted(bodies)
        choices=dict(N=min(options,key=lambda e:(e["nll"],e["j"])),
                     O=min(options,key=lambda e:(-e["nll"],e["j"])),L=rng.choice(options))
        records.append(dict(line=line,id=k,options=options,picks={a:b["j"] for a,b in choices.items()}))
        for a,b in choices.items():
            item={name:pool[k][name] for name in ("id","szablon","sygnatura","opis")}
            selected[a].append(item|dict(odpowiedz=training_text(bodies[b["j"]])))
    root=ROOT/f"L{line}"
    inputs=root/"input"
    ev=root/"evidence"
    inputs.mkdir(exist_ok=True,parents=True)
    ev.mkdir(exist_ok=True)
    files=[]
    for name,data in [(inputs/f"{a}.train.jsonl",selected[a]) for a in ARMS]+[(ev/"choices.jsonl",records)]:
        text="".join(json.dumps(v,ensure_ascii=False)+"\n" for v in data)
        if name.exists():assert name.read_text()==text
        else:name.write_text(text)
        files.append(name)
    (inputs/"choices.sha256").write_text("".join(file_digest(f)+"  "+str(f)+"\n" for f in files))
    seconds=time.monotonic()-start
    print("NLL",line,len(rows),"tasks",len(values),"distinct",round(seconds,2),"s",flush=True)


def main():
    source=ROOT/"choices.jsonl.gz"
    assert file_digest(source)==sys.argv[1]
    with gzip.open(source,"rt",encoding="utf-8") as file:
        entries=[json.loads(line) for line in file]
    assert set(v["line"] for v in entries)==set(range(11,21))
    tok=Tokenizer.from_file("hf/1.5B/tokenizer.json")
    assert tok.encode(json.loads(Path("hf/1.5B/tokenizer_config.json").read_bytes())["eos_token"],add_special_tokens=False).ids==[151645]
    torch.set_num_threads(1)
    model,wrappers=train.load_base()
    for key,m in wrappers.items():
        parent,leaf=key.removeprefix("model.").rsplit(".",1)
        setattr(model.get_submodule(parent),leaf,m.base)
    assert not any(isinstance(v,train.LoRA) for v in model.modules())
    assert not any(p.requires_grad for p in model.parameters())
    model.eval()
    for line in range(11,21):
        select(model,tok,line,[r for r in entries if r["line"]==line])


if __name__=="__main__":
    main()

"""RP03. Real LoRA on the frozen MLX 4-bit checkpoint expanded to BF16. No grading here."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import time

os.environ["HF_HUB_OFFLINE"]="1"
os.environ["TOKENIZERS_PARALLELISM"]="false"

import gguf
import numpy as np
from safetensors.torch import save_file
import torch
from torch import nn
import torch.nn.functional as F
from transformers import Qwen2Config, Qwen2Model
from transformers.modeling_utils import no_init_weights
from budget import TOP, OUT, read, BATCH, SAMPLES, COMPARISONS
import convert
import generate
from study import REFERENCE, SEED_BASE

DEVICE="cuda"
DTYPE=torch.bfloat16
RANK=8
SCALE=20.0
CONFIG={"fine_tune_type":"lora","num_layers":28,
        "lora_parameters":{"rank":RANK,"dropout":0.0,"scale":SCALE}}
BASE_SHA="17b2978e53a9f11abe3a53d3a30fc9ff56cfb8e8cb2f37589c0afaf352cc6c7c"


class LoRA(nn.Module):
    def __init__(self, base):
        super().__init__()
        self.base=base
        self.lora_a=nn.Parameter(torch.empty((base.in_features,RANK),device=DEVICE,dtype=torch.float32))
        self.lora_b=nn.Parameter(torch.empty((RANK,base.out_features),device=DEVICE,dtype=torch.float32))

    @torch.no_grad()
    def restart(self):
        scale=1/math.sqrt(self.base.in_features)
        self.lora_a.uniform_(-scale,scale)
        self.lora_b.zero_()

    def forward(self,x):
        low=(x@self.lora_a.to(x.dtype))@self.lora_b.to(x.dtype)
        return self.base(x)+SCALE*low


def load_base():
    start=time.monotonic()
    path=Path("hf/1.5B")
    source=path/"model.safetensors"
    assert convert.digest(source)==convert.MODELS["1.5B"][1]
    assert convert.digest("weights/1.5B.gguf")==BASE_SHA
    info=json.loads((path/"config.json").read_text())
    assert info.pop("quantization")=={"bits":4,"group_size":64}
    assert info["tie_word_embeddings"] and info["num_hidden_layers"]==28
    assert info["attention_dropout"]==0 and info["model_type"]=="qwen2"
    cfg=Qwen2Config(**info)
    cfg._attn_implementation="sdpa"
    cfg.use_cache=False
    with no_init_weights(),torch.device(DEVICE):
        model=Qwen2Model(cfg)
    model.requires_grad_(False)
    packed=convert.read_tensors(source)
    raw={k for k in packed if not k.endswith((".biases",".scales"))}
    assert raw=={"model."+n for n,_ in model.named_parameters()}
    gg={t.name:t for t in gguf.GGUFReader("weights/1.5B.gguf").tensors}
    shifts=4*torch.arange(8,dtype=torch.int32,device=DEVICE)
    def gpu(a):return torch.from_numpy(a.copy()).to(DEVICE)
    for name,param in model.named_parameters():
        key="model."+name
        arr=packed[key]
        if arr.dtype==np.uint32:
            prefix=key.removesuffix(".weight")
            weight=gpu(arr.view(np.int32))
            digits=((weight.unsqueeze(-1)>>shifts)&15).reshape(len(weight),-1,64)
            scales=gpu(packed[prefix+".scales"]).float().unsqueeze(2)
            biases=gpu(packed[prefix+".biases"]).float().unsqueeze(2)
            result=(digits.float()*scales+biases).reshape(len(weight),-1)
            del digits,weight,scales,biases
            # One independent GGUF row at each end of every unpacked matrix.
            candidate=gg[convert.tensor_name(key)]
            assert candidate.tensor_type==gguf.GGMLQuantizationType.Q4_1
            expected=gguf.dequantize(candidate.data[[0,-1]],candidate.tensor_type)
            assert np.array_equal(expected,result[[0,-1]].cpu().numpy()),key
        else:
            assert arr.ndim==1 and arr.dtype==np.float16
            result=gpu(arr)
        assert param.shape==result.shape and torch.isfinite(result).all()
        param.data=result.to(DTYPE)
        del result
    wrappers={}
    for name,mod in list(model.named_modules()):
        if not isinstance(mod,nn.Linear):
            continue
        parent,leaf=name.rsplit(".",1)
        assert leaf in {"k_proj","q_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"}
        wrapper=LoRA(mod)
        setattr(model.get_submodule(parent),leaf,wrapper)
        wrappers["model."+name]=wrapper
    assert len(wrappers)==7*28
    assert sum(p.numel() for p in model.parameters() if p.requires_grad)==9_232_384
    assert len([p for p in model.parameters() if p.requires_grad])==392
    assert all(not p.requires_grad or n.endswith((".lora_a",".lora_b")) for n,p in model.named_parameters())
    assert all(t.device.type=="cuda" for t in model.buffers())
    model.train()
    torch.cuda.synchronize()
    print("base",round(time.monotonic()-start,3),"s, trainable",
          sum(p.numel() for p in model.parameters() if p.requires_grad),flush=True)
    return model,wrappers


def stage_batch(data,batch,pad):
    assert len(set(batch))==BATCH
    x=np.full((BATCH,pad),151643,dtype=np.int64)
    positions=[]
    labels=[]
    for j,key in enumerate(batch):
        ids,n=data[key]
        assert 1<n<len(ids)<=pad and ids[-1]==151645
        x[j,:len(ids)]=ids
        positions.extend(range(j*pad+n-1,j*pad+len(ids)-1))
        labels.extend(ids[n:])
    # All selected positions precede any right padding. The attention mask is causal.
    assert np.array_equal(x.reshape(-1)[np.array(positions)+1],labels)
    return tuple(torch.as_tensor(t,device=DEVICE,dtype=torch.long) for t in (x,positions,labels))


def get_parameters(wrappers):
    return {f"{name}.{key}":getattr(m,key) for name,m in wrappers.items() for key in ("lora_a","lora_b")}


def fingerprint(params):
    return hashlib.sha256(b"".join(v.detach().cpu().contiguous().numpy().tobytes() for v in params.values())).hexdigest()


def validate_batches(rows,length,steps=120):
    ids=np.array(rows["batches"]).reshape(-1)
    assert len(ids)==steps*BATCH and len(rows["pad"])==len(rows["batches"])==steps
    assert min(ids)==0 and max(ids)==length.shape[1]-1
    assert np.bincount(ids).min()>=1
    assert np.bincount(np.bincount(ids)).tolist()==rows["frequencies"]
    assert length[:,ids].sum(axis=1).tolist()==rows["actual"]


def run(model,wrappers,file,arm,tag,*,steps=120,reader=read,comparisons=COMPARISONS):
    active=time.monotonic()
    plan=json.loads(file.read_text())
    z,seed=plan["z"],plan["seed"]
    filename=f"{tag}-z{z}"
    directory=TOP/f"adaptery/data-z{z}"/tag
    report=OUT/f"{filename}.stat.json"
    assert not report.exists(),filename
    allocation=plan["groups"][arm]
    if plan["rep"]!=0 and arm in comparisons:
        for variant in comparisons:
            assert plan["groups"][variant]["actual"]==allocation["actual"]
            assert plan["groups"][variant]["pad"]==allocation["pad"]
    data,length=reader(arm,z)
    validate_batches(allocation,length,steps)
    work=[stage_batch(data,idx,pad) for idx,pad in zip(allocation["batches"],allocation["pad"])]
    assert sum(len(v[2]) for v in work)==allocation["actual"][2]
    torch.manual_seed(seed)
    for wrapper in wrappers.values():wrapper.restart()
    params=get_parameters(wrappers)
    start_hash=fingerprint(params)
    optimizer=torch.optim.Adam(params.values(),lr=1e-5,betas=(0.9,0.999),eps=1e-8,fused=True)
    optimizer.zero_grad(set_to_none=True)
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    start=time.monotonic()
    losses=[]
    print("START",filename,seed,allocation["actual"],start_hash[:12],flush=True)
    for step,(ids,positions,labels) in enumerate(work,1):
        optimizer.zero_grad(set_to_none=True)
        hidden=model(input_ids=ids,use_cache=False,return_dict=True).last_hidden_state
        chosen=hidden.reshape(-1,hidden.shape[-1]).index_select(0,positions)
        logits=F.linear(chosen,model.embed_tokens.weight)
        loss=F.cross_entropy(logits.float(),labels)
        loss.backward()
        if step in (1,2,steps):
            assert all(p.grad is not None for p in params.values())
            assert torch.stack([p.grad.norm() for p in params.values()]).isfinite().all()
            assert next(iter(wrappers.values())).lora_b.grad.norm()>0
            if step>=2:assert next(iter(wrappers.values())).lora_a.grad.norm()>0
        optimizer.step()
        losses.append(float(loss.detach()))
        assert math.isfinite(losses[-1])
        del logits,chosen,hidden,loss
        if step%12==0:
            print("STEP",filename,step,round(np.mean(losses[-12:]),5),round(time.monotonic()-start,2),flush=True)
    torch.cuda.synchronize()
    seconds=time.monotonic()-start
    peak=torch.cuda.max_memory_allocated()
    assert len(losses)==steps
    trained=fingerprint(params)
    assert trained!=start_hash
    directory.mkdir(exist_ok=True,parents=True)
    (directory/"adapter_config.json").write_text(json.dumps(CONFIG))
    saved=directory/"adapters.safetensors"
    save_file({n:v.detach().cpu() for n,v in params.items()},str(saved))
    convert.adapter(directory)
    adapter=Path(f"weights/{filename}.gguf")
    result=dict(tag=filename,arm=arm,z=z,seed=seed,repeat=plan["rep"],lr=1e-5,batch=BATCH,steps=steps,
        initial=start_hash,trained=trained,plan_sha256=convert.digest(file),data_n=len(data),
        n_prompts=allocation["actual"][1],n_labels=allocation["actual"][2],padded=BATCH*sum(allocation["pad"]),
        wall_training=seconds,preparation=start-active,export=time.monotonic()-start-seconds,peak_bytes=peak,
        trainable=sum(p.numel() for p in params.values()),loss=losses,
        weights_sha256=convert.digest(saved),gguf_sha256=convert.digest(adapter))
    generate.atomic(report,result)
    print("DONE",filename,round(seconds,3),"s",round(peak/1e9,3),"GB",flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("rep",type=int,choices=(0,1,2,3))
    parser.add_argument("--seed-pools",nargs="+",type=int,choices=(4,5,6),default=[4,5,6])
    opt=parser.parse_args()
    torch.set_num_threads(1)
    assert torch.cuda.device_count()==1 and "RTX 5090" in torch.cuda.get_device_name(0)
    assert torch.cuda.is_bf16_supported()
    OUT.mkdir(exist_ok=True,parents=True)
    model,wrappers=load_base()
    if opt.rep==0:
        assert SEED_BASE==7000
        run(model,wrappers,OUT/"pilot-plan.json","S4","Pilot")
        return
    for z in opt.seed_pools:
        file=OUT/f"plan-z{z}-r{opt.rep}.json"
        arms=list(COMPARISONS)+([REFERENCE] if opt.rep==1 else [])
        order=np.random.default_rng(9000+z*10+opt.rep).permutation(arms)
        for arm in order:
            arm=str(arm)
            tag=f"{arm}r{opt.rep}"
            report=OUT/f"{tag}-z{z}.stat.json"
            if report.exists():
                stats=json.loads(report.read_text())
                assert stats["plan_sha256"]==convert.digest(file)
                assert stats["gguf_sha256"]==convert.digest(f"weights/{tag}-z{z}.gguf")
                print("already exported",tag,z,flush=True)
                continue
            run(model,wrappers,file,arm,tag)


if __name__=="__main__":
    main()

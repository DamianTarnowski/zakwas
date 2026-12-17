import json,gzip,re,sys,collections,statistics as st,tarfile,struct,itertools
import numpy as np
RP=sys.argv[1]
# 1. różnorodność prób nauczycieli
ok={}
for z in (4,5,6):
    for l in open(f"{RP}/runs/rp05/z{z}-trials-graded.jsonl",encoding="utf-8"):
        r=json.loads(l); ok[r["arm"],r["id"],r["proba"]]=r["dobrze"]
g=collections.defaultdict(dict)
for l in gzip.open(f"{RP}/runs/rp05/trials.jsonl.gz","rt",encoding="utf-8"):
    r=json.loads(l); g[r["arm"],r["z"],r["id"]][r["proba"]]=r["tekst"]
naz={"C0":"M0","CB":"U0","CD":"D","C1":"G1","C2":"U1"}
print("nauczyciel, unikalnych na 4, % 4 identyczne (pule 4,5,6)")
for a in ("C0","CB","CD","C1","C2"):
    u=[len(set(v.values())) for k,v in g.items() if k[0]==a]
    pp=[round(100*st.mean(len(set(v.values()))==1 for k,v in g.items() if k[0]==a and k[1]==z),1) for z in (4,5,6)]
    print(" ",naz[a],round(st.mean(u),2),round(100*st.mean(x==1 for x in u),1),pp)
# 2. normy LoRA
def wczytaj(buf):
    n=struct.unpack("<Q",buf[:8])[0]; h=json.loads(buf[8:8+n]); o={}
    for k,v in h.items():
        if k!="__metadata__":
            x,y=v["data_offsets"]; o[k]=np.frombuffer(buf[8+n+x:8+n+y],dtype={"F32":np.float32,"F16":np.float16}[v["dtype"]]).reshape(v["shape"]).astype(np.float64)
    return o
N=collections.defaultdict(list); D={}
for r in (1,2,3):
    with tarfile.open(f"{RP}/runs/rp05/lineage-r{r}.tar") as t:
        for m in t:
            if not m.name.endswith("adapters.safetensors"): continue
            z=int(m.name.split("data-z")[1][0]); a=m.name.split("/")[-2]
            w=wczytaj(t.extractfile(m).read()); ks=sorted({k.rsplit(".",1)[0] for k in w}); s=0; d=[]
            for k in ks:
                A,B=w[k+".lora_a"],w[k+".lora_b"]; s+=np.sum((A@B)**2) if A.shape[1]==B.shape[0] else np.sum((B@A)**2)
                if r==1 and z in(4,5,6): d.append((A,B))
            N[a[:2]].append(s**.5)
            if r==1: D[a[:2],z]=d
print("norma ΔW (bez skali)",{a:(round(st.mean(v),3),round(st.stdev(v),3)) for a,v in sorted(N.items())})
def il(p,q): return sum(np.sum((A.T@C)*(B@E.T)) for (A,B),(C,E) in zip(p,q))
for a,b in (("C1","C2"),("C1","CD"),("C2","CB"),("C1","CB"),("C1","CW"),("C2","CW"),("CB","CW"),("C0","CW"),("C0","C1")):
    print("  cos",a,b,[round(il(D[a,z],D[b,z])/(il(D[a,z],D[a,z])*il(D[b,z],D[b,z]))**.5,3) for z in (4,5,6)])

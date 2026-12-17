import json,gzip,re,collections,statistics as st
B="/mnt/ssd/zakwas/tmp/codex-rp-20261217-17a4/"
part={}
for l in open(B+"evidence/internal-c1.jsonl",encoding="utf-8"):
    r=json.loads(l); part[r["id"]]=r["part"]
KW=set("for foreach while if else return int long string char bool new var in public static void true false using break continue do switch case".split())
def szk(t):
    m=re.search(r"```[^\n]*\n(.*?)```",t,re.S); k=m.group(1) if m else t; d={}; o=[]
    for x in re.findall(r"[A-Za-z_]+|\d+|[^\sA-Za-z_\d]",k):
        o.append("0" if x.isdigit() else d.setdefault(x,f"v{len(d)}") if x[0].islower() and x not in KW else x)
    return " ".join(o)
w=collections.defaultdict(dict)
for n in (1,2,3):
    for l in gzip.open(B+f"answers-c{n}.jsonl.gz","rt",encoding="utf-8"):
        r=json.loads(l)
        if n==1 and not w: print(sorted(r))
        w[r.get("arm")][r["id"]]=szk(r["tekst"])
def zg(a,b,c): return st.mean(w[a][i]==w[b][i] for i in part if part[i]==c)
for a,b in (("C2","C1"),("C2","CB"),("C1","CB"),("C1","CD")):
    for c in ("znane","nowe"):
        s,o=collections.defaultdict(list),[]
        for x in (4,5,6):
            for y in (4,5,6):
                v=st.mean(zg(f"{a}r{r}-z{x}",f"{b}r{q}-z{y}",c) for r in (1,2,3) for q in (1,2,3))
                (s[x] if x==y else o).append(v)
        t=[100*s[x][0] for x in (4,5,6)]
        print(a,b,c,"ta sama linia",[round(q,1) for q in t],round(st.mean(t),1),"| inna linia",round(100*st.mean(o),1),"zakres",round(100*min(o),1),round(100*max(o),1))

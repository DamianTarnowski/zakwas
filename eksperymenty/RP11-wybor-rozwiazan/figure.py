"""Static scientific figure for the morning report. Only reads aggregate statistics."""
from pathlib import Path
import json
import argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.font_manager import fontManager


def draw(root,output):
    ten=json.loads((root/"rp10/wynik.json").read_bytes())["comparisons"]
    eleven=json.loads((root/"rp11/wynik.json").read_bytes())["comparisons"]
    face=next((x for x in ("Segoe UI","DejaVu Sans") if x in {f.name for f in fontManager.ttflist}),"sans-serif")
    plt.rcParams.update({"font.family":face,"text.usetex":False})
    ink,dim,rule="#14283b","#455c70","#c2ced6"
    colors=["#096958","#096958","#a44128",ink,ink,ink]
    rows=[
        ("Nauczyciel G1 wobec bazy, całość",ten["U1-U0"]["all"],.712),
        ("Tylko znane typy zadań",ten["U1-U0"]["znane"],.623),
        ("Tylko nowe typy zadań",ten["U1-U0"]["nowe"],.534),
        ("Dwie rundy wobec jednej długiej",ten["U1-D"]["all"],.422),
        ("Najbardziej vs najmniej przewidywalny",eleven["N-O:all"],.256),
        ("Najbardziej przewidywalny vs losowy",eleven["N-L:all"],.167)]
    fig=plt.figure(figsize=(14,8.35),facecolor="white",dpi=150)
    def label(x,y,s,sz=13,col=ink,bold=False,align="left"):
        return fig.text(x,y,s,fontsize=sz,color=col,ha=align,va="center",weight="bold" if bold else "normal")
    def segment(x,y,u,v,col=rule,w=1,ls="solid",z=1):
        fig.add_artist(Line2D([x,u],[y,v],color=col,linewidth=w,linestyle=ls,
                              transform=fig.transFigure,solid_capstyle="round",zorder=z))
    def fmt(x):
        return f"{x:+.2f}".replace(".",",").replace("-","−")
    left=.371
    def pos(x):return left+(x+6)*.0262
    label(.038,.946,"ZAKWAS     /     17 GRUDNIA 2026",12,"#096958",True)
    label(.038,.877,"Kiedy uczeń rozwiązuje więcej zadań?",24,ink,True)
    label(.038,.814,"Różnice skuteczności w punktach procentowych. Dodatnia wartość sprzyja pierwszemu wariantowi.",13,dim)
    label(.038,.761,"RP10     •     ŹRÓDŁO DANYCH DO NAUKI",11,dim,True)
    label(.797,.761,"Średnia",11,dim,True,"right")
    label(.964,.761,"Przedział 95%",11,dim,True,"right")
    for lo,hi in ((.377,.748),(.123,.297)):
        fig.add_artist(Rectangle((pos(-3),lo),pos(3)-pos(-3),hi-lo,facecolor="#eef3f6",
                                 edgecolor="none",transform=fig.transFigure,zorder=0))
        for tick in [-6,-3,0,3,6]:
            segment(pos(tick),lo,pos(tick),hi,ink if tick==0 else rule,
                    1.15 if not tick else .9,"dashed" if abs(tick)==3 else "solid")
    for j,(description,value,y) in enumerate(rows):
        if j==4:label(.038,.332,"RP11     •     WYBÓR POPRAWNEGO KODU WEDŁUG PRZEWIDYWALNOŚCI",11,dim,True)
        color=colors[j]
        lower,upper=value["interval"]
        x=value["mean"]
        assert -6<=lower<=x<=upper<7.5
        label(.063 if j in (1,2) else .038,y,description,13.3,ink,j in (0,3))
        if j in (1,2):segment(.040,y,.052,y,dim,1.3)
        segment(pos(lower),y,pos(upper),y,color,2.4,z=2)
        for end in (lower,upper):segment(pos(end),y-.009,pos(end),y+.009,color,1.6,z=2)
        fig.add_artist(Line2D([pos(x)],[y],marker="o",markersize=9.5,markeredgewidth=0,
                              color=color,transform=fig.transFigure,zorder=3))
        label(.797,y,fmt(x),14,color,True,"right")
        label(.964,y,f"{fmt(lower)} do {fmt(upper)}",12,ink,False,"right")
    for tick in [-6,-3,0,3,6]:
        label(pos(tick),.102,f"{tick:+d}".replace("-","−") if tick else "0",11,dim,False,"center")
    label(.038,.047,"Punkt to średnia z 10 linii. Odcinek wyznacza 95% przedział t dla średniej. Szare pole obejmuje zakres od −3 do +3 p.p.",11.5,dim)
    fig.savefig(output,dpi=150,metadata={"Title":"Zakwas RP10 i RP11","Software":"Zakwas"})
    plt.close(fig)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=Path)
    ap.add_argument("output",type=Path)
    args=ap.parse_args()
    draw(args.root,args.output)

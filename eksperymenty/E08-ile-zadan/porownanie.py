"""Static report figure. Read directly from the three final analyses, without raw test inputs."""
from pathlib import Path
import math
import argparse
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.font_manager import fontManager


def draw(root,output):
    results = {i:json.loads((root/f"e0{i}/analysis.json").read_bytes()) for i in [7,9,8]}
    assert all(v["n"]==10 for v in results.values())
    fields = [
        (7,"U0-U0-w/external","Różnorodne zadania a szablony","HumanEval i MBPP"),
        (7,"U1-U0/R","Ulepszony nauczyciel a bazowy","Test R"),
        (7,"U1-D/R","Dwie rundy a jedna długa","Test R"),
        (9,"M-K/new","Różnorodna domieszka a wąska","Nowe typy zadań RP10"),
        (8,"X4-U0/external","Większa dawka X4 a podstawowa","HumanEval i MBPP")]
    data = [results[i]["comparisons"][k] for i,k,*_ in fields]
    bound = max(4,math.ceil(max(abs(v) for row in data for name in ("interval","bootstrap") for v in row[name])))
    face=next((x for x in ("Segoe UI","DejaVu Sans") if x in {f.name for f in fontManager.ttflist}),"sans-serif")
    plt.rcParams.update({"font.family":face,"text.usetex":False})
    fig = plt.figure(figsize=(16.6,9.3),facecolor="white",dpi=130)
    navy,gray,green,soft = "#132E44","#425E71","#006A60","#C1D0D9"
    def label(x,y,s,sz=13,col=navy,bold=False,align="left"):
        return fig.text(x,y,s,fontsize=sz,color=col,ha=align,va="center",weight="bold" if bold else "normal")
    def segment(x,y,u,v,col=soft,w=1,ls="solid",z=1):
        fig.add_artist(Line2D([x,u],[y,v],color=col,linewidth=w,linestyle=ls,
                              transform=fig.transFigure,solid_capstyle="round",zorder=z))
    def fmt(x):
        if abs(x)<0.005:
            return "0,00"
        return f"{x:+.2f}".replace(".",",").replace("-","−")
    left,right = .347,.623
    def pos(x):
        return left+(x+bound)*(right-left)/(2*bound)
    label(.032,.952,"ZAKWAS     /     17 GRUDNIA 2026",12,green,True)
    label(.032,.889,"O ile zmieniła się skuteczność ucznia?",25,navy,True)
    label(.032,.827,"Różnice w punktach procentowych. Wynik dodatni oznacza przewagę pierwszego wariantu.",14,gray)
    label(.032,.756,"PORÓWNANIE",11.8,gray,True)
    label(.702,.756,"ŚREDNIA",11.8,gray,True,"right")
    label(.839,.756,"95% PO LINIACH",11.8,navy,True,"right")
    label(.970,.756,"95% PO PYTANIACH",11.8,green,True,"right")
    ytop,ybot = .719,.217
    fig.add_artist(Rectangle((pos(-3),ybot),pos(3)-pos(-3),ytop-ybot,facecolor="#EEF4F6",
                             edgecolor="none",transform=fig.transFigure,zorder=0))
    for tick in [-3,0,3]:
        segment(pos(tick),ybot,pos(tick),ytop,navy if not tick else gray,1 if tick else 1.15,
                "dashed" if tick else "solid")
        label(pos(tick),.753,str(tick).replace("-","−") if tick<=0 else "+3",12,gray,True,"center")
    for j,((study,key,title,exam),v) in enumerate(zip(fields,data,strict=True)):
        y = .668-j*.100
        label(.032,y,"E0"+str(study),12,green,True)
        label(.079,y+.014,title,13.4,navy,True)
        label(.079,y-.017,exam,11.8,gray)
        label(.702,y,fmt(v["mean"]),15,navy,True,"right")
        for field,col,offset,x,marker in (("interval",navy,.011,.839,"o"),("bootstrap",green,-.011,.970,"s")):
            lo,hi = v[field]
            assert -bound<=lo<=v["mean"]<=hi<=bound
            yc = y+offset
            segment(pos(lo),yc,pos(hi),yc,col,2.1,z=3)
            for xend in [pos(lo),pos(hi)]:
                segment(xend,yc-.006,xend,yc+.006,col,1.3,z=3)
            fig.add_artist(Line2D([pos(v["mean"])],[yc],marker=marker,markersize=7.6,markeredgewidth=0,
                                  color=col,transform=fig.transFigure,zorder=4))
            interval = fmt(lo)+" do "+fmt(hi)
            if study==8 and field=="interval":
                interval+="*"
            label(x,y,interval,12.6,col,False,"right")
        if j<4:
            segment(.032,y-.050,.324,y-.050,soft,.55)
            segment(.648,y-.050,.970,y-.050,soft,.55)
    segment(.032,.192,.970,.192,soft,.85)
    label(.032,.151,"Szary pas obejmuje różnice mniejsze niż 3 p.p. w obie strony. Każde porównanie opiera się na 10 seriach.",12.6,navy)
    label(.032,.105,"Kółka pokazują średnią z przedziałem t lub Welcha. Kwadraty pokazują tę samą średnią z przedziałem z losowania pytań.",12.2,gray)
    label(.032,.059,"* W E08 przedział po liniach jest za wąski, bo sąsiednie serie dzielą dane. Rozstrzygnięcie ma osobne reguły w karcie E08.",12.2,gray)
    fig.savefig(output,dpi=130,metadata={"Title":"Zakwas. Pięć porównań","Software":"Zakwas"})
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("image",type=Path)
    args=p.parse_args()
    draw(args.folder,args.image)

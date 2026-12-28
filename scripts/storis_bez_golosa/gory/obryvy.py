"""Обрывы, 27.12.2026: 5 роликов разной длины из съёмки с очков, без звука и без надписей (правила см. gory.py).
python3 obryvy.py 6 — собрать один. Номер машины в куске с дороги замазан, координаты ниже."""
import sys,gory
from gory import O1,O2,O3,tr
P,DOR3="20261227_163013_07a36320","20261227_161039"
FILES=[O1,O2,O3,P,DOR3]
# номер белой машины в кадре 1080x1920: секунда файла, центр x, y
NOM=[(5,350,940),(5.5,360,960),(6,365,960),(6.5,367,964),(7,364,974),(7.5,325,992),(8,291,1006),(8.5,275,1010),(9,250,1015),(9.5,212,1010),(10,204,989),(10.5,220,974),(11,254,962),(11.5,300,950)]
def vyr(k,s):
    e=str(NOM[-1][k])
    for a,b in reversed(list(zip(NOM,NOM[1:]))): e=f"if(lt(t,{b[0]-s:.3f}),{a[k]}+({b[k]-a[k]})*(t-{a[0]-s:.3f})/{b[0]-a[0]},{e})"
    return e
_run=gory.run; RATE="10M"
def run(*a): _run(*[RATE if x=="12M" else "14M" if x=="18M" else x for x in a])
gory.run=run
def kus(f,s,d,out):
    src="v/"+f+".mp4"; vf="crop='min(iw,ih*9/16)':ih,scale=1080:1920:flags=lanczos,setsar=1"
    if "b67" in tr(src): vf+=",zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,eq=contrast=1.14:saturation=1.3:gamma=0.94"
    vf+=",fps=30,format=yuv420p"
    if f==DOR3:
        x,y=vyr(1,s),vyr(2,s)
        vf=f"[0:v]{vf},split[a][b];[b]crop=116:56:'{x}-58':'{y}-28',boxblur=14:3:7:3[n];[a][n]overlay=x='{x}-58':y='{y}-28'[o]"
        run("-ss",s,"-t",d,"-i",src,"-an","-filter_complex",vf,"-map","[o]","-c:v","libx264","-preset","veryfast","-crf",12,out)
    else: run("-ss",s,"-t",d,"-i",src,"-an","-vf",vf,"-c:v","libx264","-preset","veryfast","-crf",12,out)
gory.kus=kus
R={
 # 6. Обрыв, потом зовёт рукой на дороге, потом минута по скалам
 6:([(O1,73.4,11.4),(DOR3,5.3,5.5),(O3,75.5,9),(P,18.2,4.6),(O3,96,8),(O1,10.9,16.6),(O1,49.5,9.7),(O1,88.2,6.4),(O1,62,10),(P,5,6.6),(O2,.1,3.5)],(0,7.1,None)),
 7:([(O1,79.6,5.4),(P,4,7.6),(O1,62,6.5),(O1,13,6),(O2,.1,3.5)],(0,1.0,None)),
 8:([(O1,53.9,5.3),(O3,75.5,9.3),(P,18.2,9),(O3,97,10.5),(O1,22,12),(O1,88.2,6.4),(O1,14,7)],(0,3.4,None)),
 9:([(DOR3,5.3,5.5),(O1,64,23),(P,5,6.6),(O2,.1,3.5)],(0,3.2,None)),
 10:([(O1,48,46.6)],(0,34.6,None)),
 # 11. «Иди за мной» короче минуты, для YouTube: длиннее минуты с чужой песней могут заблокировать
 11:([(O1,73.4,11.4),(DOR3,5.3,5.5),(O3,75.5,9),(P,18.2,4.6),(O1,10.9,10),(O1,88.2,6.4),(P,5,6.6),(O2,.1,3.5)],(0,7.1,None)),
}
if __name__=="__main__":
    n=int(sys.argv[1]); RATE="7M" if n==6 else RATE
    gory.sbor(R[n][0],[],f"rolik{n}.mp4",R[n][1])

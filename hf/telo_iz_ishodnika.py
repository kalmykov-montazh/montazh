# Тело склейки прямо из исходника: целые фразы, границы по тишине, паузы ужимаем, скорость 1.2
import json, subprocess, sys, numpy as np
A="/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/"
SRC={97:"2025/10/20251023_143733_1",98:"2025/10/20251018_115330_1",99:"2025/09/20250914_154553_1",100:"2025/12/20251214_222450_1",
101:"2026/09/20260929_191224_1",102:"2026/01/20260103_184119_1",103:"2026/07/20260707_115108_1",104:"2026/04/20260406_164928_1",
105:"2026/06/20260604_200154_1",106:"2026/01/20260125_182436_1"}
# куски: (первое слово, последнее слово) по номерам слов распознавания исходника; число с точкой — время вручную
PLAN={
97:[(31,109),(178,200)],
98:[(0,17),(18,26),(27,100),(117,135),(136,144,71.52),(154,174)],
99:[(15,29),(30,49),(50,68),(69,80),(81,86)],
100:[(32,115,48.3),(54.0,218)],
101:[(17,48),(49,53),(59,67),(68,94),(41.3,133)],
102:[(38,56),(57,93),(94,107),(108,145),(146,172)],
103:[(26,37),(25.45,48),(49,71,39.5),(49.2,128)],
104:[(28,102),(123,178)],
105:[(26,56),(73,84),(85,147),(148,192),(218,240)],
106:[(0,46),(47,73),(83,96),(97,134),(135,154),(170,182)],
}
TM=('zscale=t=linear:npl=250,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=2,'
    'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.06:saturation=1.15,')
FR=0.01
def pcm(f):
    raw=subprocess.check_output(["ffmpeg","-v","error","-i",f,"-vn","-ac","1","-ar","16000","-f","s16le","-"])
    x=np.frombuffer(raw,np.int16).astype(np.float32)/32768
    n=int(len(x)/160); fr=x[:n*160].reshape(-1,160)
    return 20*np.log10(np.sqrt((fr**2).mean(1))+1e-9)
def build(n, out, dry=False):
    W=json.load(open(f"aud/src{n}.json")); db=pcm(f"aud/src{n}.wav"); T=len(db)*FR
    floor=np.percentile(db,8); TH=max(-48.0, floor+10)   # порог тишины
    sil=db<TH; SP=np.percentile(db,75)-16
    def quiet_run(t, direction, maxgo):
        # ищем от t в сторону direction начало участка тишины длиной >=0.07 с
        i=int(t/FR); steps=int(maxgo/FR)
        for k in range(steps):
            j=i+direction*k
            if j<0 or j+7>=len(sil): break
            if direction>0 and sil[j:j+7].all(): return j*FR
            if direction<0 and sil[j-6:j+1].all(): return j*FR
        return None
    segs=[]
    P=[]
    for it in PLAN[n]:
        a,b=it[0],it[1]; E=it[2] if len(it)>2 else None
        if E is not None: P.append((a,b,E)); continue
        if P and len(P[-1])==2 and not isinstance(a,float) and a==P[-1][1]+1: P[-1]=(P[-1][0],b)
        else: P.append((a,b))
    for pp in P:
        a,b=pp[0],pp[1]; E=pp[2] if len(pp)>2 else None
        if isinstance(a,float): s0=a
        else:
            s=W[a]["s"]; pe=W[a-1]["e"] if a>0 else 0
            q=quiet_run(s+0.15, -1, 0.7)           # тишина перед первым словом
            s0=(q-0.06) if q is not None else s-0.12
            s0=max(s0, pe-0.05 if a>0 else 0, 0)
        e=W[b]["e"]; ns=W[b+1]["s"] if b+1<len(W) else T
        q=quiet_run(e-0.12, +1, 0.9)               # конец звука последнего слова
        e1=(q+0.08) if q is not None else e+0.15
        e1=min(e1, T)
        if E is not None: e1=E
        # подрезаем тишину по краям: от настоящего начала речи (громче SP) назад по мягкому звуку не дальше 0,25 с
        i=int(s0/FR)
        while i<int(e1/FR) and db[i]<SP: i+=1
        k=i
        while k>int(s0/FR) and db[max(0,k-7):k].max()>=TH and i-k<30: k-=1
        s0=max(s0,k*FR-0.05)
        i=int(e1/FR)-1
        while i>int(s0/FR) and db[i]<SP: i-=1
        k=i
        while k<int(e1/FR)-1 and db[k+1:k+8].max()>=TH and k-i<40: k+=1
        e1=min(e1,k*FR+0.08)
        if segs and s0<segs[-1][1]: s0=segs[-1][1]
        segs.append([s0,e1])
    # внутри кусков ужимаем паузы > 0.32 с до 0.22 с
    keep=[]
    for s0,e1 in segs:
        i0,i1=int(s0/FR),int(e1/FR); cur=s0; j=i0
        while j<i1:
            if sil[j]:
                k=j
                while k<i1 and sil[k]: k+=1
                L=(k-j)*FR
                if L>0.32 and j>i0 and k<i1:
                    keep.append([cur, j*FR+0.11]); cur=k*FR-0.11
                j=k
            else: j+=1
        keep.append([cur,e1])
    keep=[[round(a,3),round(b,3)] for a,b in keep if b-a>0.03]
    tot=sum(b-a for a,b in keep)
    print(n, "кусков", len(segs), "отрезков", len(keep), f"длина {tot:.1f} с → {tot/1.2:.1f} с", "порог", round(TH,1))
    for s0,e1 in segs: print(f"   {s0:.2f}–{e1:.2f}")
    if dry: return keep
    src=A+SRC[n]+".mp4"
    trc=subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=color_transfer","-of","csv=p=0",src]).decode().strip()
    tm=TM if trc in("arib-std-b67","smpte2084") else ""
    import os
    os.makedirs("seg",exist_ok=True); lst=[]
    for i,(a,b) in enumerate(keep):
        L=b-a; f=f"seg/{n}_{i:03d}.mkv"
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{a:.3f}","-t",f"{L:.3f}","-i",src,
            "-vf",f"setpts=(PTS-STARTPTS)/1.2,{tm}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p",
            "-af",f"aresample=48000,afade=t=in:d=0.012,afade=t=out:st={max(0,L-0.015):.3f}:d=0.015,atempo=1.2",
            "-c:v","libx264","-preset","veryfast","-crf","14","-c:a","pcm_s16le",f],check=True)
        lst.append(f)
    open(f"seg/{n}.txt","w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in lst))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"seg/{n}.txt","-c:v","libx264","-preset","veryfast","-crf","15",
                    "-c:a","aac","-b:a","256k","-movflags","+faststart",out],check=True)
    for x in lst: os.remove(x)
    json.dump(keep,open(f"keep{n}.json","w"))
if __name__=="__main__":
    dry = "dry" in sys.argv
    for n in [int(x) for x in sys.argv[1:] if x.isdigit()]:
        build(n, f"body/{n}.mp4", dry)

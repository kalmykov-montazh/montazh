# Тело из сырой записи: кусок [a,b], длинные паузы ужимаем ТОЛЬКО в полной тишине, 1.2x, HLG→SDR. python3 fromraw.py raw.mp4 a b out.mp4
import sys,subprocess,numpy as np,os
sys.path.insert(0,'/home/claude/p2'); import rezy
import json
src,R,out=sys.argv[1],json.loads(sys.argv[2]),sys.argv[3]
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vn','-ac','1','-ar','16000',f'/tmp/fr{os.getpid()}.wav'],check=True)
_,db=rezy.load(f'/tmp/fr{os.getpid()}.wav')
import os as _o
TH=float(_o.environ.get('TH') or min(-40,max(-56,float(np.percentile(np.convolve(db,np.ones(5)/5,'same'),10))+4))); print('порог',round(TH,1)); MAXP=0.45; KEEP=0.30
def amin(a,b):
    i0,i1=max(0,int(a*100)),min(len(db)-1,int(b*100)); return (i0+int(np.argmin(db[i0:i1+1])))/100
# СНАЧАЛА ПАУЗЫ ПО ГРОМКОСТИ РЕЧИ (18.12.2026): фон мигает вокруг TH, и длинная пауза оставалась кусками. Пауза = на 26 дБ тише речи, ≥0.65 с → 0.40 (0.25 после слова, 0.15 до)
_sm=np.convolve(db,np.ones(5)/5,'same'); TH2=float(np.percentile(_sm,95))-26; _R=[]; _cnt=0
# НАЧАЛО РОЛИКА (18.12.2026): вдохи и шорохи перед первым словом держали до 1,7 с тишины. Ищем первый настоящий голос и отступаем назад до его тихого начала
_p=float(np.percentile(_sm,95)); _v=np.where(np.convolve((db>_p-14).astype(int),np.ones(14),'same')>=10)[0]; _v=_v[_v>=int(R[0][0]*100)]
KOR=R[0][1]-R[0][0]<.25  # первый кусок — один слог или слово из другого места записи: его начало не трогаем (22.12.2026, склейка 118)
if len(_v) and not KOR and _v[0]/100-R[0][0]>.3:
    _b=int(_v[0]); _lim=max(int(R[0][0]*100),_b-30)
    while _b>_lim and _sm[_b]>_p-30: _b-=1
    print('начало: подрезал',round(_b/100-.10-R[0][0],2)); R[0][0]=max(R[0][0],_b/100-.10); NACH=1
else: NACH=0
# КРАЯ КУСКОВ (18.12.2026): тишина по обе стороны склейки складывалась в паузу до 2 с. Между кусками оставляем 0.35 после речи и 0.15 до неё
_sp=np.convolve((_sm>=TH2+6).astype(int),np.ones(7),'same')>=7
for _k,rr in enumerate(R):
    _z=np.where(_sp[int(rr[0]*100):int(rr[1]*100)])[0]
    if not len(_z): continue
    if _k>0 and _z[0]>22: rr[0]=rr[0]+_z[0]/100-.18; rr.append(0) if len(rr)<3 else None; print('край: начало куска',_k,'+',round(_z[0]/100-.18,2)) ; rr.append('L') if len(rr)==3 else None
    _t=int(rr[1]*100)-int(rr[0]*100)
    _e=np.where(_sp[:int(rr[1]*100)])[0][-1]/100
    if _k<len(R)-1 and not (len(rr)>2 and rr[2]) and rr[1]-_e>.38: print('край: конец куска',_k,'-',round(rr[1]-_e-.3,2)); rr[1]=_e+.3; rr[2:3]=[1]
for rr in R:
    i,j1=int(rr[0]*100),min(int(rr[1]*100),len(_sm)); c0=rr[0]; f0=1 if len(rr)>3 else 0; i00=i
    while i<j1:
        if _sm[i]<TH2:
            j=i
            while j<j1 and _sm[j]<TH2: j+=1
            if j-i>=65 and j<j1:
                if i>i00+5: _R.append([c0,i/100+.25,1,f0])
                c0=j/100-.15; f0=1; _cnt+=1
            i=j
        else: i+=1
    _R.append([c0,rr[1],1 if len(rr)>2 and rr[2] else 0,f0])
R=_R; print('паузы по речи: порог',round(TH2,1),'ужато',_cnt)
keep=[]
for rr in R:
    s0,e0=rr[0],rr[1]
    a=s0 if rr[3] or ((NACH or KOR) and rr is R[0]) else amin(s0-0.2,s0+0.02); b=e0 if rr[2] else amin(e0-0.45,e0+0.03)
    i0,i1=int(a*100),int(b*100); cur=a; i=i0
    while i<i1:
        if db[i]<TH:
            j=i
            while j<i1 and db[j]<TH: j+=1
            L=(j-i)/100
            if L>MAXP and i>i0 and j<i1:
                keep.append([cur,i/100+KEEP/2]); cur=j/100-KEEP/2
            i=j
        else: i+=1
    keep.append([cur,b])
# обрезать тишину в самом начале и в самом конце тела до 0.15/0.2 с
sp=np.where(np.convolve(db>-40,np.ones(4),'same')>=3)[0]
sp2=np.where(np.convolve(db>-40,np.ones(30),'same')>=18)[0]
fs=[x-15 for x in sp2 if x/100>=keep[0][0]+0.15]; ls=[x for x in sp if x/100<=keep[-1][1]]
if fs and not NACH and not KOR:
    keep[0][0]=max(keep[0][0],fs[0]/100-0.15)
    while len(keep)>1 and keep[0][1]-keep[0][0]<0.1: keep.pop(0); keep[0][0]=max(keep[0][0],fs[0]/100-0.15)
if ls:
    lim=ls[-1]/100+0.20
    if R[-1][2]: lim=max(lim,R[-1][1])
    keep=[k for k in keep if k[0]<lim-0.05]; keep[-1][1]=min(keep[-1][1],lim)
print('кусков',len(keep),'длина',round(sum(y-x for x,y in keep),2))
tm='zscale=t=linear:npl=250,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=2,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.06:saturation=1.15,'
trc=subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=color_transfer','-of','csv=p=0',src]).decode().strip().strip(',').strip()
_cc='selectivecolor=reds=0.16 -0.06 -0.06 0:yellows=0.04 0 -0.06 0,colorbalance=rm=-0.03:bm=0.03,eq=saturation=0.92:gamma=1.06,' if _o.environ.get('CC') else ''  # CC=1 — убрать красноту лица
tm=tm+_cc if trc in('arib-std-b67','smpte2084') else _cc
sys.path.insert(0,'/home/claude/p3'); from shumodav import chistka
DF=chistka(src,f'/tmp/df{os.getpid()}.wav',float(os.environ.get('DF_LIMIT','12'))); open(out+'.df','w').write('1' if DF else '0'); open(out+'.vd','w').write('убраны' if DF and float(os.environ.get('DF_LIMIT','12'))>=12 and os.environ.get('VDOHI','1')!='0' and 'vdohi_wav' in open('/home/claude/p3/shumodav.py').read() else 'не убраны (шумное место или выключено)' if DF else 'НЕ УБРАНЫ'); print('шумодав','да' if DF else 'НЕТ')
GRM=lambda x,y: next((g[2] for g in json.loads(os.environ.get('GROM') or '[]') if min(y,g[1])-max(x,g[0])>.5*(y-x)),0)  # grom в описании: [[начало, конец, дБ]] в секундах сырой — тихую фразу громче (22.12.2026)
TEMP=float(os.environ.get('TEMP_R') or 1.2)  # поле temp в описании: интервью и разговор вдвоём 1.0 (27.12.2026)
os.makedirs('/tmp/frseg'+str(os.getpid())+'',exist_ok=True); lst=[]
for k,(x,y) in enumerate(keep):
    f=f'/tmp/frseg{os.getpid()}/{k:03d}.mkv'; L=y-x
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{x:.3f}','-t',f'{L:.3f}','-i',src]+(['-ss',f'{x:.3f}','-t',f'{L:.3f}','-i',DF,'-map','0:v','-map','1:a'] if DF else [])+['-vf',f'setpts=(PTS-STARTPTS)/{TEMP},fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,{tm}format=yuv420p',
        '-af',f'aresample=48000,volume={GRM(x,y)}dB,afade=t=in:d=0.02,afade=t=out:st={max(0,L-0.015):.3f}:d=0.015,atempo={TEMP}','-c:v','libx264','-preset','veryfast','-crf','14','-c:a','pcm_s16le','-threads','2',f],check=True)
    lst.append(f)
open('/tmp/frseg'+str(os.getpid())+'/l.txt','w').write(''.join(f"file '{x}'\n" for x in lst))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/frseg'+str(os.getpid())+'/l.txt','-c:v','libx264','-preset','veryfast','-crf','15','-c:a','aac','-b:a','256k',out],check=True)
for x in lst: os.remove(x)

import shutil; shutil.rmtree(f'/tmp/frseg{os.getpid()}',ignore_errors=True); [os.remove(q) for q in(f'/tmp/df{os.getpid()}.wav',f'/tmp/fr{os.getpid()}.wav') if os.path.exists(q)]

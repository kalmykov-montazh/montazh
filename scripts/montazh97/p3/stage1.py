# Сборка звука, тела и слов для склейки (формат 98). python3 stage1.py v97
import json, subprocess, sys, wave, numpy as np, re
sys.path.insert(0,'/home/claude/p2'); import rezy
d=sys.argv[1]; IN=json.load(open(f'{d}/in.json'))
def run(*a): subprocess.run(list(a),check=True)
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).decode())
def wc(f):
    D=json.load(open(f)); return [{'w':s['text'].strip(),'s':s['offsets']['from']/1000,'e':s['offsets']['to']/1000} for s in D['transcription'] if s['text'].strip()]
# --- хук
if 'hook_seg' in IN: h0,h1=IN["hook_seg"]
else:
    hw=wc(f'{d}/hook_wc.json'); a,db=rezy.load(f'{d}/hook.wav'); fl=float(np.percentile(db,8))
    s,_=rezy.start_cut(f'{d}/hook.wav',db,fl,hw[0]['s'],[hw[0]['w'].strip('.,'),hw[1]['w'].strip('.,')])
    e,te=rezy.end_cut(f'{d}/hook.wav',db,fl,hw[-1]['e']-0.15,[hw[-1]['w'].strip('.,')])
    h0=max(0,(s if s is not None else hw[0]['s']-0.1)); h1=e if e is not None else hw[-1]['e']+0.1
    print('хук',h0,h1,te)
# --- концовка: от первого слова до «сайте»
if 'end_seg' in IN: e0,e1=IN['end_seg']
else:
    ew=wc(f'{d}/end_wc.json'); a,db=rezy.load(f'{d}/end.wav'); fl=float(np.percentile(db,8))
    k=max(i for i,x in enumerate(ew) if x['w'].lower().startswith('сайт'))
    e0=max(0,ew[0]['s']-0.08)
    nx=ew[k+1]['s'] if k+1<len(ew) else ew[k]['e']+0.3
    i0,i1=int(ew[k]['e']*100),int(nx*100)
    e1=(i0+int(np.argmin(db[i0:i1+1])))/100 if i1>i0 else ew[k]['e']+0.05
    print('концовка',e0,e1)
IN['hook_seg']=[h0,h1]; IN['end_seg']=[e0,e1]; json.dump(IN,open(f'{d}/in.json','w'),ensure_ascii=False,indent=1)
body=json.load(open(f'{d}/segs_body.json'))
if 'body_fix' in IN:
    for i,v in IN['body_fix'].items(): body[int(i)]=v
assert all(x is not None for s in body for x in s), body
json.dump({'hook':[h0,h1],'body':body,'end':[e0,e1]},open(f'{d}/segs.json','w'))
# --- комнатный фон: самое тихое место основы
import os
WO=os.environ.get('WO')
if not WO: run('ffmpeg','-v','error','-y','-i',f'{d}/osnova.mp4','-vn','-ac','1','-ar','48000',f'{d}/o48.wav')
w=wave.open(f'{d}/osn.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32).copy()
RL=0.14; hh=80; n=len(x)//hh; x[-3200:]=20000; r=np.sqrt((x[:n*hh].reshape(-1,hh)**2).mean(1)); r[r<1]=1e9; kk=int(RL*16000/hh); mx=np.lib.stride_tricks.sliding_window_view(r,kk).max(1); rt=float(np.argmin(mx))*hh/16000; print('фон паузы',round(rt,2),'с, уровень',round(20*np.log10(mx.min()/32768),1),'дБ')
if not WO:
    ww=wave.open(f'{d}/o48.wav'); y=np.frombuffer(ww.readframes(ww.getnframes()),np.int16); q=y[int(rt*48000):int((rt+RL)*48000)]; q=np.tile(np.concatenate([q,q[::-1]]),8)
    gw=wave.open(f'{d}/fon.wav','wb'); gw.setnchannels(1); gw.setsampwidth(2); gw.setframerate(48000); gw.writeframes(q.tobytes()); gw.close()
win=np.convolve(r,np.ones(6),'valid'); rt=float(np.argmin(win))/10

def lufs(src,a=None,b=None,tempo=False):
    cmd=['ffmpeg','-hide_banner','-nostats']+(['-ss',str(a),'-to',str(b)] if a is not None else [])+['-i',src,'-vn','-af',('atempo=1.2,' if tempo else '')+'highpass=f=70,ebur128','-f','null','-']
    r=subprocess.run(cmd,capture_output=True,text=True).stderr
    import re as _re
    m=_re.findall(r'I:\s+(-?[\d.]+) LUFS',r); return float(m[-1]) if m else -20.0
TGT=-16.0
NH=IN.get('nohook'); GH=0 if NH else TGT-lufs(f'{d}/hook.mp4',h0,h1,True); GB=TGT-lufs(f'{d}/o48.wav'); GE=TGT-lufs(f'{d}/end.mp4',e0,e1,True)
print('громкость: хук',round(GH,1),'тело',round(GB,1),'концовка',round(GE,1))
G=0.10; f=[]; labs=[] if NH else ['[h]']
if not NH: f.append(f"[1:a]atrim={h0}:{h1},asetpts=PTS-STARTPTS,atempo=1.2,volume={GH:.2f}dB,aformat=sample_rates=48000:channel_layouts=mono,afade=t=in:d=0.01,afade=t=out:st={(h1-h0)/1.2-0.03:.3f}:d=0.03[h]")
gi=[0]
def gap(dd):
    gi[0]+=1; f.append(f"[4:a]atrim=0:{dd},asetpts=PTS-STARTPTS,volume={GB:.2f}dB,aformat=sample_rates=48000:channel_layouts=mono[g{gi[0]}]"); labs.append(f'[g{gi[0]}]')
if not NH: gap(0.12)
for i,(a,b) in enumerate(body):
    f.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,volume={GB:.2f}dB,aformat=sample_rates=48000:channel_layouts=mono,afade=t=in:d=0.02,afade=t=out:st={b-a-0.025:.3f}:d=0.025[b{i}]"); labs.append(f'[b{i}]')
    if i<len(body)-1: gap(G)
gap(IN.get('end_gap',0.12))
ED=(e1-e0)/1.2
f.append(f"[3:a]atrim={e0}:{e1},asetpts=PTS-STARTPTS,atempo=1.2,volume={GE:.2f}dB,aformat=sample_rates=48000:channel_layouts=mono,afade=t=in:d=0.02,afade=t=out:st={ED-0.10:.3f}:d=0.10[en]"); labs.append('[en]')
f.append(''.join(labs)+f"concat=n={len(labs)}:v=0:a=1,highpass=f=70{"" if IN.get("df") else ",afftdn=nr=10:nf=-55"},loudnorm=I=-14:TP=-1.5:LRA=9[out]")
if not WO: run('ffmpeg','-v','error','-y','-i',f'{d}/osnova.mp4','-i',f'{d}/hook.mp4','-i',f'{d}/o48.wav','-i',f'{d}/end.mp4','-i',f'{d}/fon.wav','-filter_complex',';'.join(f),'-map','[out]','-ar','48000',f'{d}/audio.wav')
HD=(h1-h0)/1.2; T0=0.0 if NH else HD+0.12
BL=sum(b-a for a,b in body)+G*(len(body)-1)
FE=os.path.exists(f'{d}/endraw.mkv'); TAIL=0.25 if FE else 0.6  # с лицом в концовке ролик кончается на нём, без заставки (22.12.2026)
TE=T0+BL+IN.get('end_gap',0.12); TT=TE+ED+TAIL
# --- тело кусками (экономно по памяти), паузы стоп-кадром, тёплый LUT 35%
def mklut(k):  # тёплый цвет сразу нужной силы одной таблицей (быстрее, чем split+blend)
    if not k: return ''
    o=f'/tmp/warm_{k}.cube'
    if not os.path.exists(o):
        L=open('/home/claude/repo/hf/luts/warm.cube').read().split('\n'); R=[l for l in L if l and (l[0].isdigit() or l[0]=='-')]; n=round(len(R)**(1/3)); out=[l for l in L if l.startswith('LUT_3D')]
        for i,l in enumerate(R):
            v=list(map(float,l.split())); idn=(i%n/(n-1),i//n%n/(n-1),i//n//n/(n-1)); out.append(' '.join(f'{k*a+(1-k)*b:.6f}' for a,b in zip(v,idn)))
        open(o,'w').write('\n'.join(out)+'\n')
    return f',lut3d={o}'
if not WO and not os.environ.get('NOBODY'):
    parts=[]; CV=''
    if IN.get('cvet'):  # красная (HDR) запись телефона — лицо к тону обычной записи (02.01.2027)
        sys.path.insert(0,'/home/claude/repo/scripts/montazh97/p3'); import cvet; CV=cvet.dlya(f'{d}/osnova.mp4',mklut(IN.get('lut',0.35)),d)
    for i,(a,b) in enumerate(body):
        pad=f",tpad=stop_mode=clone:stop_duration={G}" if i<len(body)-1 else ""
        o=f'{d}/_b{i}.mp4'; parts.append(os.path.abspath(o))
        run('ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',f'{d}/osnova.mp4','-filter_complex',f"[0:v]setpts=PTS-STARTPTS{pad}{mklut(IN.get('lut',0.35))}{CV},deband,fps=30[vo]",'-map','[vo]','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-threads','2',o)
    if FE:
        o=f'{d}/_be.mp4'; parts.append(os.path.abspath(o)); run('ffmpeg','-v','error','-y','-i',f'{d}/endraw.mkv','-vf',f"null{mklut(IN.get('lut',0.35))}{CV},deband,fps=30",'-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-threads','2',o); print('концовка: лицо в кадре')
    open(f'{d}/_b.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
    run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{d}/_b.txt','-c','copy',f'{d}/body.mp4')
# --- слова для субтитров: правильный текст (in.json texts) по времени слов whisper.cpp
import difflib
def nrm(w): return re.sub(r'[^а-яёa-z0-9]','',w.lower().replace('ё','е'))
import os
OW=[x for x in wc(f'{d}/osn_wc2.json' if os.path.exists(f'{d}/osn_wc2.json') else f'{d}/osn_wc.json') if nrm(x['w'])]
if IN.get('ow') and len(body)==1: OW=[{'w':w,'s':body[0][0]+s_,'e':body[0][0]+e_} for w,s_,e_ in IN['ow']]; print('время слов: точное из описания',len(OW))  # ow — [слово, начало, конец] от начала тела, по GigaAM с готового ролика (22.12.2026): субтитры точно по голосу
out=[]; hw=[] if NH else IN['hook_text'].split(); tot=sum(len(w)+1 for w in hw); t=0.05; span=HD-0.15
for w_ in hw:
    dd=span*(len(w_)+1)/tot; out.append({'w':w_,'s':round(t,2),'e':round(t+dd,2),'hook':1}); t+=dd
if hw and (IN.get('owh') or os.path.exists(f'{d}/hook_w.json')):  # хук по голосу: совпавшие слова берут своё время, остальные делят промежуток
    HW=[[x[0],x[1]*1.2+h0] for x in IN['owh']] if IN.get('owh') else [x for x in json.load(open(f'{d}/hook_w.json')) if nrm(x[0])]; at=[None]*len(hw)
    for blk in difflib.SequenceMatcher(None,[nrm(x[0])[:4] for x in HW],[nrm(w)[:4] for w in hw],autojunk=False).get_matching_blocks():
        for q in range(blk.size): at[blk.b+q]=(HW[blk.a+q][1]-h0)/1.2
    if sum(x is not None for x in at)>=len(hw)*.6:
        if at[0] is None: at[0]=0.05
        at=[None if x is None else min(max(.05,x),HD-.2) for x in at]; at.append(HD-.1); last=0
        for q in range(1,len(at)):  # только вперёд
            if at[q] is not None and at[q]<at[last]+.04*(q-last): at[q]=None if q<len(at)-1 else at[q]
            if at[q] is None: continue
            L_=[len(w)+1 for w in hw[last:q]]; c=at[last]; s_=at[q]-at[last]
            for z in range(last,q): at[z]=c; c+=s_*L_[z-last]/sum(L_)
            last=q
        for q in range(len(hw)): out[q]['s']=round(at[q],2); out[q]['e']=round(at[q+1],2)
        print('хук по голосу: слов',sum(1 for x in at if x is not None)-1)
off=T0
for k,(a,b) in enumerate(body):
    src=[x for x in OW if a-0.05<=x['s']+0.03<=b]
    tw=IN['texts'][k].split()
    sm=difflib.SequenceMatcher(None,[nrm(x['w'])[:5] for x in src],[nrm(w)[:5] for w in tw],autojunk=False)
    tm=[None]*len(tw)
    for blk in sm.get_matching_blocks():
        for q in range(blk.size): tm[blk.b+q]=(src[blk.a+q]['s'],src[blk.a+q]['e'])
    # концы куска
    if tm[0] is None: tm[0]=(a,a+0.3)
    if tm[-1] is None: tm[-1]=(max(a,b-0.4),b)
    q=0
    while q<len(tw):
        if tm[q] is None:
            r=q
            while tm[r] is None: r+=1
            t0_=tm[q-1][1]; t1_=tm[r][0]; L=sum(len(tw[z])+1 for z in range(q,r)); c=t0_
            for z in range(q,r):
                dz=(t1_-t0_)*(len(tw[z])+1)/max(L,1); tm[z]=(c,c+dz); c+=dz
            q=r
        q+=1
    # СЛОВО НЕ МЕЛЬКАЕТ (22.12.2026, замечание Astra: «не» и «второе» видно 1–4 кадра): короткому слову добираем время у соседей
    for _ in range(2):
        for z,w_ in enumerate(tw):
            need=min(.34,.12+.03*len(nrm(w_))); lack=need-(tm[z][1]-tm[z][0])
            if lack<=0 or not nrm(w_): continue
            for y in (z-1,z+1):
                if lack<=0 or not 0<=y<len(tw): continue
                sp_=(tm[y][1]-tm[y][0])-min(.34,.12+.03*len(nrm(tw[y]))); g_=min(lack,max(0,sp_),.18)
                if g_<=0: continue
                if y<z and abs(tm[y][1]-tm[z][0])<.03: tm[y]=(tm[y][0],tm[y][1]-g_); tm[z]=(tm[z][0]-g_,tm[z][1]); lack-=g_
                elif y>z and abs(tm[y][0]-tm[z][1])<.03: tm[y]=(tm[y][0]+g_,tm[y][1]); tm[z]=(tm[z][0],tm[z][1]+g_); lack-=g_
    for z,w_ in enumerate(tw):
        s0,e0=tm[z]; s0=min(max(s0,a),b); e0=min(max(e0,s0+0.05),b)
        out.append({'w':w_,'s':round(off+s0-a,2),'e':round(off+e0-a,2)})
    off+=(b-a)+(G if k<len(body)-1 else 0)
if FE and IN.get('end_text') and os.path.exists(f'{d}/end_w.json'):  # субтитры в концовке, раз лицо в кадре
    ew=IN['end_text'].split(); EW=[x for x in json.load(open(f'{d}/end_w.json')) if nrm(x[0])]; at=[None]*len(ew)
    for blk in difflib.SequenceMatcher(None,[nrm(x[0])[:4] for x in EW],[nrm(w)[:4] for w in ew],autojunk=False).get_matching_blocks():
        for q in range(blk.size): at[blk.b+q]=max(0,(EW[blk.a+q][1]-e0)/1.2)
    if at[0] is None: at[0]=0.02
    at.append(ED-.05); last=0
    for q in range(1,len(at)):
        if at[q] is not None and at[q]<at[last]+.05*(q-last) and q<len(at)-1: at[q]=None
        if at[q] is None: continue
        L_=[len(w)+1 for w in ew[last:q]]; c=at[last]; s_=at[q]-at[last]
        for z in range(last,q): at[z]=c; c+=s_*L_[z-last]/sum(L_)
        last=q
    for q,w_ in enumerate(ew): out.append({'w':w_,'s':round(TE+at[q],2),'e':round(TE+at[q+1],2),'konc':1})
json.dump(out,open(f'{d}/words_final.json','w'),ensure_ascii=False)
_da=dur(f'{d}/audio.wav'); assert abs(_da-(TT-TAIL))<0.12,('ЗВУК НЕ СОШЁЛСЯ',_da,TT-TAIL)
json.dump({'face_end':int(FE),'body_start':round(T0,3),'end_start':round(TE,3),'total':round(TT,3),'audio':dur(f'{d}/audio.wav'),'body':dur(f'{d}/body.mp4')},open(f'{d}/times.json','w'))
print(open(f'{d}/times.json').read())
print(len(out),'слов')

# job.py spec.json N — готовит p3/vN: хук, концовка, in.json с точными резами
import json,sys,os,subprocess,shutil,glob,numpy as np
sys.path.insert(0,'/home/claude/p2'); import rezy
S=json.load(open('/home/claude/spec.json')); n=sys.argv[1]; s=S[n]; v=f'/home/claude/p3/v{n}'; os.makedirs(v,exist_ok=True)
H='/mnt/user-data/uploads/Монтаж!/Брокер/Хуки'
def one(p): 
    g=glob.glob(p); assert len(g)==1,(p,g); return g[0]
def sh(*a): subprocess.run(list(a),check=True)
NH=s.get('nohook')  # обычный ролик: свой живой хук с лицом, голосового хука нет
if NH: shutil.copy(one(f"{H}/Концовки/КОНЦОВКА {s['ending']} *.mp4"),f'{v}/hook.mp4')
else: shutil.copy(one(f"{H}/ХУК {n} *.mp4"),f'{v}/hook.mp4')
shutil.copy(one(f"{H}/Концовки/КОНЦОВКА {s['ending']} *.mp4"),f'{v}/end.mp4')
if s.get('end_raw'):  # концовка его же голосом из этой записи: [начало, конец] в секундах сырой, голос чистим, лица нет (22.12.2026)
    a_,b_=s['end_raw']; R_='/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/'+s['raw']+'.mp4'; os.remove(f'{v}/end.mp4')
    sh('ffmpeg','-v','error','-y','-ss',str(max(0,a_-1)),'-to',str(b_+1),'-i',R_,'-vn','-ac','1','-ar','48000',f'{v}/er.wav')
    sys.path.insert(0,'/home/claude/p3'); from shumodav import chistka
    q_=chistka(f'{v}/er.wav',f'{v}/er_c.wav',12.0) or f'{v}/er.wav'
    sh('ffmpeg','-v','error','-y','-ss',str(min(1,a_)),'-t',str(round(b_-a_,3)),'-i',q_,'-f','lavfi','-i','color=black:s=64x64:r=5','-shortest','-map','1:v','-map','0:a','-c:v','libx264','-c:a','aac','-b:a','256k',f'{v}/end.mp4')
    if NH: shutil.copy(f'{v}/end.mp4',f'{v}/hook.mp4')
# ШУМ (Евгений 23.12.2026: сырые приходят нечищеные): тело всегда чистит fromraw.py. Хук и концовка — отдельные записи: меряем фон, шумный чистим тем же DeepFilterNet, чистый второй раз не трогаем
def shum(f):
    q=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768; h=np.array([20*np.log10(np.sqrt((q[i:i+320]**2).mean())+1e-6) for i in range(0,len(q)-320,320)])
    return float(np.percentile(h,85)-np.percentile(h,5)),float(np.percentile(h,5))
for k in(('hook','end') if not NH else ('end',)):
    r_,f_=shum(f'{v}/{k}.mp4')
    if r_<42:
        sys.path.insert(0,'/home/claude/p3'); from shumodav import chistka
        c_=chistka(f'{v}/{k}.mp4',f'{v}/{k}_chist.wav',12.0)
        if c_:
            os.chmod(f'{v}/{k}.mp4',0o644); sh('ffmpeg','-v','error','-y','-i',f'{v}/{k}.mp4','-i',c_,'-map','0:v?','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k',f'{v}/{k}_c.mp4'); os.replace(f'{v}/{k}_c.mp4',f'{v}/{k}.mp4')
        print('шум:',k,'фон',round(f_),'дБ, почищен' if c_ else 'дБ, ПОЧИСТИТЬ НЕ ВЫШЛО', '-> фон',round(shum(f'{v}/{k}.mp4')[1]))
    else:
        print('шум:',k,'фон',round(f_),'дБ, уже чистый')
        # ВДОХИ (Евгений 23.12.2026): фон чистый, но вдохи в записи остались — убираем их отдельно, слова не трогаем
        try:
            sys.path.insert(0,'/home/claude/p3'); from shumodav import vdohi_wav
            os.chmod(f'{v}/{k}.mp4',0o644); sh('ffmpeg','-v','error','-y','-i',f'{v}/{k}.mp4','-vn','-c:a','pcm_s16le',f'{v}/{k}_vd.wav'); vdohi_wav(f'{v}/{k}_vd.wav')
            sh('ffmpeg','-v','error','-y','-i',f'{v}/{k}.mp4','-i',f'{v}/{k}_vd.wav','-map','0:v?','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k',f'{v}/{k}_c.mp4'); os.replace(f'{v}/{k}_c.mp4',f'{v}/{k}.mp4')
        except Exception as q: print('вдохи:',k,'НЕ УБРАНЫ',str(q)[:150])
for k in('hook','end'):
    os.chmod(f'{v}/{k}.mp4',0o644); sh('ffmpeg','-v','error','-y','-i',f'{v}/{k}.mp4','-vn','-ac','1','-ar','16000',f'{v}/{k}.wav')
def ship(f,a):  # первый звук — тихий шипящий (С, Ш, Х): сдвигаем начало к нему, иначе «Снимаете» превращается в «нимаете» (18.12.2026)
    q=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af','highpass=f=3500','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
    h=np.array([20*np.log10(np.sqrt((q[i:i+160]**2).mean())+1e-9) for i in range(0,len(q)-160,160)]); i0=int(round(a*100)); z=[i for i in range(max(0,i0-25),i0) if h[i]>-60]
    r=min(a,max(0,z[0]/100-.02)) if len(z)>=4 else a
    return r
def sp(f):
    _,d=rezy.load(f); g=np.where(np.convolve(d>-42,np.ones(5),'same')>=3)[0]; return d,g[0]/100,g[-1]/100
d,a,b=sp(f'{v}/hook.wav'); a=ship(f'{v}/hook.wav',a); hs=[float(round(max(0,a-.06),2)),float(round(min(len(d)/100,b+.1),2))]
hs=s.get('hs',hs)  # точный рез хука из spec
d,a,b=sp(f'{v}/end.wav'); a=ship(f'{v}/end.wav',a)
sh('python3','/home/claude/words.py',f'{v}/end.wav')
if not NH: sh('python3','/home/claude/words.py',f'{v}/hook.wav')  # время слов хука: субтитры хука идут за голосом, а не ровным шагом (22.12.2026, замечание Astra)
W=json.load(open(f'{v}/end_w.json')); ki=([i for i,x in enumerate(W) if x[0].lower().startswith('сайт')] or [len(W)-1])[-1]; k=W[ki]
nx=W[ki+1][1]+.1 if ki+1<len(W) else k[2]+.4
sm=np.convolve(d,np.ones(5)/5,'same'); i0=int((k[1]+.2)*100); i1=max(i0+5,min(len(d)-1,int(nx*100))); i=i0+int(np.argmin(sm[i0:i1]))
es=[float(round(max(0,a-.06),2)),round(i/100,2)]
# Евгений 22.12.2026 19:15 и 19:17, ГЛАВНЕЕ: «ссылка в шапке профиля» НЕ СРЕЗАТЬ НИКОГДА. Концовку берём целиком, до конца речи в файле. Раньше здесь резали на слове «сайте»
_e=len(d)-1
while _e>0 and d[_e]<-46: _e-=1
es[1]=round(min(len(d)/100,max(b,_e/100)+.12),2)
if s.get('end_raw'): es=[0.0,round(s['end_raw'][1]-s['end_raw'][0]-.02,2)]
# Евгений 22.12.2026 19:39, ГЛАВНЕЕ: концовка сказана подряд за последней фразой — склейка без добавленной тишины, пауза ровно как в записи
_g=s['end_raw'][0]-s['cuts'][-1][1] if s.get('end_raw') and s.get('cuts') else 9
EG=round(max(.01,_g/1.2),3) if -.3<=_g<.6 else .3
J={'hook_text':s['hook'],'texts':[s['text']],'hook_title':s['title'],'hook_sub':s['sub'],'key':s['key'],'images':sorted(set(s['hi']+[x[1] for x in s['br'] if x[1].split(':')[0] not in('num','srok','vs','bars','list','vopros','png','beg','skr')])),'hook_imgs':s['hi'],'broll':s['br'],'sait':s['end'][1],'end':s['end']+['Ссылка в шапке профиля'],'hook_seg':hs,'end_seg':es,'sait_img':f"plashki/{s['pl']}.png",'end_gap':EG}  # концовка сказана подряд за последней фразой: пауза как в записи, без провала
for q in('sait_at','sait_dur','lut','cvet','end_pl','kadr','zag','zag_t','ow','owh','end_text','bez_lica','obshiy_plan'):
    if q in s: J[q]=s[q]
if NH: J['nohook']=1; J['hook_seg']=[0.0,0.0]; J['hook_text']=''
J['df']=int(open(f'/home/claude/p3/o{n}.mp4.df').read()) if os.path.exists(f'/home/claude/p3/o{n}.mp4.df') else 0
if s.get('end_raw') and s.get('end_face',1):  # ЛИЦО В КОНЦОВКЕ (22.12.2026 23:45): картинка из той же записи, губы и голос вместе; запас 0,25 с после последнего слова
    a_,b_=s['end_raw']; ld=min(a_,EG*1.2+.01*1.2); e_=dict(os.environ); e_.pop('CC',None)
    if s.get('cc'): e_['CC']='1'
    subprocess.run(['python3','/home/claude/p3/end_vid.py',R_,str(round(a_-ld,3)),str(round(ld+es[1]-es[0]+.36,3)),f'{v}/endraw.mkv'],check=True,env=e_)
elif os.path.exists(f'{v}/endraw.mkv'): os.remove(f'{v}/endraw.mkv')
print('шум: тело почищено DeepFilterNet' if J['df'] else 'шум: тело ЧЕРЕЗ ЗАПАСНОЙ afftdn')
print('вдохи: тело',open(f'/home/claude/p3/o{n}.mp4.vd').read() if os.path.exists(f'/home/claude/p3/o{n}.mp4.vd') else 'НЕ УБРАНЫ')
json.dump(J,open(f'{v}/in.json','w'),ensure_ascii=False,indent=1)
print(n,'хук',hs,rezy.tr(f'{v}/hook.wav',*hs),'| конц',es,rezy.tr(f'{v}/end.wav',*es))

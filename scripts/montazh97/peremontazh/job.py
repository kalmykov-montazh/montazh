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
for k in('hook','end'):
    os.chmod(f'{v}/{k}.mp4',0o644); sh('ffmpeg','-v','error','-y','-i',f'{v}/{k}.mp4','-vn','-ac','1','-ar','16000',f'{v}/{k}.wav')
def sp(f):
    _,d=rezy.load(f); g=np.where(np.convolve(d>-42,np.ones(5),'same')>=3)[0]; return d,g[0]/100,g[-1]/100
d,a,b=sp(f'{v}/hook.wav'); hs=[float(round(max(0,a-.06),2)),float(round(min(len(d)/100,b+.1),2))]
hs=s.get('hs',hs)  # точный рез хука из spec
d,a,_=sp(f'{v}/end.wav')
sh('python3','/home/claude/words.py',f'{v}/end.wav')
W=json.load(open(f'{v}/end_w.json')); ki=[i for i,x in enumerate(W) if x[0].lower().startswith('сайт')][-1]; k=W[ki]
nx=W[ki+1][1]+.1 if ki+1<len(W) else k[2]+.4
sm=np.convolve(d,np.ones(5)/5,'same'); i0=int((k[1]+.2)*100); i1=max(i0+5,min(len(d)-1,int(nx*100))); i=i0+int(np.argmin(sm[i0:i1]))
es=[float(round(max(0,a-.06),2)),round(i/100,2)]
J={'hook_text':s['hook'],'texts':[s['text']],'hook_title':s['title'],'hook_sub':s['sub'],'key':s['key'],'images':sorted(set(s['hi']+[x[1] for x in s['br'] if x[1].split(':')[0] not in('num','srok','vs','bars','list','vopros')])),'hook_imgs':s['hi'],'broll':s['br'],'sait':s['end'][1],'end':s['end']+['Ссылка в шапке профиля'],'hook_seg':hs,'end_seg':es,'sait_img':f"plashki/{s['pl']}.png",'end_gap':0.3}
for q in('sait_at','sait_dur','plt','lut'):
    if q in s: J[q]=s[q]
if NH: J['nohook']=1; J['hook_seg']=[0.0,0.0]; J['hook_text']=''
J['df']=int(open(f'/home/claude/p3/o{n}.mp4.df').read()) if os.path.exists(f'/home/claude/p3/o{n}.mp4.df') else 0
json.dump(J,open(f'{v}/in.json','w'),ensure_ascii=False,indent=1)
print(n,'хук',hs,rezy.tr(f'{v}/hook.wav',*hs),'| конц',es,rezy.tr(f'{v}/end.wav',*es))

import json,sys,os,shutil,subprocess
from PIL import Image
D='/mnt/user-data/uploads/Downloads'
n=sys.argv[1]; v=f'v{n}'
c=json.load(open(f'{v}/cfg.json'))
keys=list(c['images'])
SRC={k:f'/home/claude/bank/{k}.png' for k in keys}; pl=os.path.basename(c['sait']['img'])[:-4]
need=[SRC[k] for k in keys]+[f'/home/claude/covers/cover_{n}.png']
miss=[x for x in need if not os.path.exists(x)]
if miss: print('нет файлов',miss); sys.exit(2)
os.makedirs(f'{v}/img3',exist_ok=True)
for k in keys: shutil.copy(SRC[k],f'{v}/img3/{k}.png'); c['images'][k]=f'{v}/img3/{k}.png'
pp=f'/home/claude/p4/plashki/plashka_new_{pl}.png'
if False:  # белые плашки plashka12 отменены 19.12.2026
    pp=f'/tmp/pl_{n}.png'; subprocess.run(['python3','/home/claude/p4/plashka12.py',*json.load(open(f'{v}/in.json'))['plt'],pp],check=True)
if os.path.exists(pp): shutil.copy(pp,f'{v}/img3/plashka.png'); c['sait']['img2']=f'{v}/img3/plashka.png'
else: c['sait']['dur']=0.0; c['sait']['t']=-10
Image.open(need[-1]).convert('RGB').resize((1080,1920),Image.LANCZOS).save(f'{v}/oblozhka.jpg',quality=93)
import numpy as np
TIHO=-4.0
if c['sait']['dur']>0:
    a=subprocess.run(['ffmpeg','-v','error','-i',c['audio'],'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    x=np.frombuffer(a,np.int16).astype(float)/32768; fr=160
    db=np.array([20*np.log10(np.sqrt((x[i:i+fr]**2).mean())+1e-9) for i in range(0,len(x)-fr,fr)])
    t0=c['sait']['t']; best=None
    _lo=max([t0-2.5]+[b+0.15 for a_,b,_ in c['broll'] if a_<t0]); _hi=min([t0+2.0]+[a_-c['sait']['dur']-0.15 for a_,b,_ in c['broll'] if a_>=t0])  # не на хвост карточки (18.12.2026)
    for i in range(int(_lo*100),max(int(_hi*100),int(_lo*100)+1)):
        if i<0 or i+70>len(db): continue
        m=db[i+28:i+68].mean()+abs(i/100-t0)*1.5  # 19.12.2026: самое громкое место звука (дзынь) должно попасть в паузу речи, а не на слово
        if best is None or m<best[0]: best=(m,i)
    c['sait']['t']=round(best[1]/100+0.08,2); print('плашка в паузе',t0,'->',c['sait']['t'],round(best[0],1))
    TIHO=-4.0 if best[0]>-42 else -1.5  # паузы не нашлось — звук тише, чтобы слова не тонули (замечание Мус)
c['out']=f'{v}/out.mp4'; c['oblozhka']=f'{v}/oblozhka.jpg'; json.dump(c,open(f'{v}/cfg3.json','w'),ensure_ascii=False)
subprocess.run(['python3','compose4.py',f'{v}/cfg3.json'],check=True)
import re as _re
def _lufs(f,a,b):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-ss',str(a),'-to',str(b),'-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    m=_re.findall(r'I:\s+(-?[\d.]+) LUFS',r); return float(m[-1]) if m else -16.0
gb=_lufs(f'{v}/out.mp4',c['body_start'],c['end_start']); ge=_lufs(f'{v}/out.mp4',c['end_start'],c['total']-0.3)
eg=min(4.0,max(0.0,gb-ge-0.5)); print('концовка +',round(eg,1),'дБ')
ts=max(0,c['sait']['t']-0.18) if c['sait']['dur']>0 else 0
wh=f"[1:a]volume={TIHO}dB,adelay={int(ts*1000)}:all=1,aresample=48000[w];" if c['sait']['dur']>0 else ""
mix=f"[0:a]volume={10**(eg/20):.3f}:enable='gte(t,{c['end_start']})'[v0];"+wh+("[v0][w]amix=inputs=2:duration=first:normalize=0[a]" if wh else "[v0]anull[a]")
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{v}/out.mp4','-i','/home/claude/p4/vzhih.wav','-filter_complex',mix,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k',f'{v}/out_w.mp4'],check=True)
os.replace(f'{v}/out_w.mp4',f'{v}/out.mp4')
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{v}/out.mp4','-c','copy','-movflags','+faststart',f'{v}/final.mp4'],check=True)
_g='/home/claude/repo/scripts/montazh97/p3/gromko.py'
if os.path.exists(_g): subprocess.run([sys.executable,_g,f'{v}/final.mp4'],check=True)  # −14 LUFS, пик до −1
print('готово',n)

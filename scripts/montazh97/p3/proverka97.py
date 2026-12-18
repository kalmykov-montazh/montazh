# python3 proverka97.py N — автопроверка готовой склейки (раздел 10 правил): громкость частей, тишина в начале, паузы, ошибки, кадры, текст
import sys,json,subprocess,re,os,numpy as np
sys.path.insert(0,'/home/claude/p3'); import rezy
n=sys.argv[1]; v=f'/home/claude/p3/v{n}'; f=f'{v}/final.mp4'; c=json.load(open(f'{v}/cfg.json'))
bs,es,T=c['body_start'],c['end_start'],c['total']
def lufs(a,b):
    r=subprocess.run(['ffmpeg','-hide_banner','-ss',str(a),'-to',str(b),'-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
L=[lufs(0,bs),lufs(bs,es),lufs(es,T)]; print('LUFS хук/тело/концовка',L, 'ОК' if max(L)-min(L)<=1.5 else 'ПЛОХО разница')
subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ac','1','-ar','16000','/tmp/pv.wav'],check=True)
_,db=rezy.load('/tmp/pv.wav'); sp=np.convolve(db>-40,np.ones(10),'same')>=6; s0=np.argmax(sp)/100
print('речь с',s0,'ОК' if s0<=0.3 else 'ПЛОХО тишина в начале')
idx=np.where(sp)[0]; gaps=np.diff(idx)/100; mg=gaps.max(); at=idx[np.argmax(gaps)]/100
print('макс пауза',round(mg,2),'на',at,'ОК' if mg<=0.75 else 'ПЛОХО')
e=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','null','-'],capture_output=True,text=True).stderr.strip()
print('ошибки декодирования', 'нет' if not e else e[:300])
print('размер МБ',round(os.path.getsize(f)/1e6,1),'длина',T)
ts=[0.05,1.5,bs-1,bs+1]+list(np.linspace(bs+3,es-1,6))+[es+0.5,T-0.5]
os.makedirs(f'{v}/kadry',exist_ok=True)
for i,t in enumerate(ts): subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-vf','scale=270:480',f'{v}/kadry/{i:02d}.jpg'])
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{v}/kadry/%02d.jpg','-vf','tile=6x2',f'{v}/kadry_list.jpg'])
print('кадры',f'{v}/kadry_list.jpg', [round(x,1) for x in ts])
# низ кадра: текст не должен упираться в нижний край (обрезанная строка субтитров)
import cv2
cap=cv2.VideoCapture(f); fps=cap.get(5) or 30; bad=[]
for t in np.arange(bs+0.3,es,0.5):
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,fr=cap.read()
    if not ok: continue
    strip=fr[-30:,:,:]; hsv=cv2.cvtColor(strip,cv2.COLOR_BGR2HSV)
    yel=((hsv[...,0]>20)&(hsv[...,0]<35)&(hsv[...,1]>150)&(hsv[...,2]>200)).mean()
    if yel>0.01: bad.append(round(float(t),1))
print('текст у нижнего края', 'нет ОК' if not bad else f'ПЛОХО на {bad[:10]}')

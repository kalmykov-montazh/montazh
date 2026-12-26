# iz_longa_doz.py <конфиг.json> — шортс из кусков ГОТОВОГО лонга и ДОЗАПИСИ (26.12.2026). Как iz_longa.py, но куски двух видов:
# ["L",a,b] — секунды готового лонга; ["w",a,b] / ["b",a,b] — секунды звука дозаписи (OBS, экран), скорость 1,2 даёт программа.
# {"papka":"/home/claude/sh/s02","long":"/home/claude/vse","doz":"/home/claude/doz","kuski":[["w",23.3,30.9],["L",105.2,176.5],...]}
# В папке doz: b.wav, w.wav (звук OBS), rec/{b,w}.json (слова), otd/{b,w0..w3}.mp4 (камера после otd.py), otd/{b,w}cam.wav (звук камеры для сверки)
import sys,os,json,subprocess,numpy as np,soundfile as sf,cv2
C=json.load(open(sys.argv[1]));V=C['long'];O=C['papka'];Z=C['doz'];os.makedirs(O,exist_ok=True);os.chdir(V);sys.path.insert(0,V)
sys.path.append(os.path.dirname(os.path.realpath(sys.argv[0])));import rez_tiho
for _q in rez_tiho.proverit(C):sys.exit('СЛОВО СРЕЗАНО '+_q)
R=json.load(open('rez.json'));B0=json.load(open('tl.json'))['body']
def syr(t):
    t=(t-B0)*1.2
    for a,b in R['body']:
        if t<b-a:return a+t
        t-=b-a
    return R['body'][-1][1]
def lufs(f):
    import re
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
def golos(k):    # тихую запись поднять, шумодав, скорость 1,2, обработка голоса как у лонга; громкость ровно как у лонга
    f=f'{Z}/{k}_g.wav'
    if not os.path.exists(f):
        subprocess.run(f'ffmpeg -v error -y -i {Z}/{k}.wav -af "volume={-20-lufs(f"{Z}/{k}.wav"):.1f}dB,alimiter=limit=0.9:level=disabled" -ar 48000 {Z}/{k}_n.wav && {os.path.expanduser("~/.cache/deep-filter-0.5.6")} -o {Z}/df {Z}/{k}_n.wav',shell=True,check=True)
        subprocess.run(f'ffmpeg -v error -y -i {Z}/df/{k}_n.wav -af "atempo=1.2,highpass=f=75,equalizer=f=3000:t=o:w=1.5:g=2.5,equalizer=f=250:t=o:w=1:g=-1.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=2" -ar 48000 -ac 1 {f}',shell=True,check=True)
    return sf.read(f,dtype='float32')[0]
_sd={}
def sdvig(k):    # на сколько секунд камера начала позже звука OBS
    if k not in _sd:
        x=sf.read(f'{Z}/otd/{k}cam.wav')[0];y=sf.read(f'{Z}/{k}16.wav')[0]
        n=1<<int(np.ceil(np.log2(len(x)+len(y))));c=np.fft.irfft(np.fft.rfft(y,n)*np.conj(np.fft.rfft(x,n)),n);i=int(np.argmax(c));i-=n if i>n//2 else 0;_sd[k]=i/16000
        print('камера',k,'позже звука на',round(_sd[k],3),'с')
    return _sd[k]
x,sr=sf.read('g2.wav',dtype='float32');A=[];N=[];kp=[]
ref=None
Ls=[q for q in C['kuski'] if q[0]=='L']
sf.write('/tmp/_l.wav',np.concatenate([x[int(a*sr):int(b*sr)] for _,a,b in Ls]),sr);ref=lufs('/tmp/_l.wav')
for k,a,b in C['kuski']:
    if k=='L':n=round((b-a)*30);y=x[int(a*sr):int(a*sr)+int(n*sr/30)].copy()
    else:
        n=round((b-a)/1.2*30);g=golos(k);s=int(a/1.2*sr);y=g[s:s+int(n*sr/30)].copy()
        sf.write('/tmp/_d.wav',np.concatenate([y]*2),sr);y*=10**((ref-lufs('/tmp/_d.wav'))/20)
    N.append((k,a,n));r=int(.01*sr);y[:r]*=np.linspace(0,1,r);y[-r:]*=np.linspace(1,0,r);A.append(y)
sf.write(f'{O}/L_clean.wav',np.clip(np.concatenate(A),-.99,.99),sr,subtype='PCM_16')
import slova as S
LW=S.m(S.H);W=[];o=0
for k,a,n in N:
    src=LW if k=='L' else [[w[0],a+(w[1]-a)/1.2,a+(w[2]-a)/1.2] for w in json.load(open(f'{Z}/rec/{k}.json'))['w']]
    W+=[[w,round(max(0,p-a)+o,3),round(min(n/30,q-a)+o,3)] for w,p,q in src if (q>a+.05 and p>a-1.5 and p<a+n/30-.12 if k!='L' else a<=(p+q)/2<=a+n/30)];kp.append(round(o,3));o+=n/30
json.dump(W,open(f'{O}/slova.json','w'),ensure_ascii=False);json.dump(kp+[round(o,3)],open(f'{O}/styki.json','w'))
if len(sys.argv)<3:
    import film_kadr as F
    q={k:([F.Src(f'{Z}/otd/b.mp4',0)] if k=='b' else [F.Src(f'{Z}/otd/w{i}.mp4',i*80) for i in range(4)]) for k in {z[0] for z in N}-{'L'}}
    e=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1388x778 -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -g 15 -pix_fmt yuv420p {O}/cam.mp4'.split(),stdin=subprocess.PIPE)
    for k,a,n in N:
        for i in range(n):
            if k=='L':im=F.kadr(syr(a+i/30))
            else:
                t=a+i/30*1.2-sdvig(k);p=q[k][0 if k=='b' else min(3,int(t//80))];im=p.get(int(round((t-p.a)*30)))
            e.stdin.write(im.tobytes())
    e.stdin.close();e.wait()
print('длина',round(o,2),'стыки',kp);print(' '.join(f'{w}[{p:.2f}]' for w,p,_ in W))

# iz_longa.py <конфиг.json> — кусок ГОТОВОГО лонга для вертикального шортса (25.12.2026): лицо из обработанной камеры + чистый голос лонга, уже на скорости 1,2.
# {"papka":"/home/claude/sh/p08","long":"/home/claude/vse","kuski":[[371.6,428.6]]} — секунды ГОТОВОГО лонга. На выходе cam.mp4 (1388×778), L_clean.wav, slova.json — всё в секундах нового куска.
import sys,os,json,subprocess,numpy as np,soundfile as sf
C=json.load(open(sys.argv[1]));V=C['long'];O=C['papka'];os.makedirs(O,exist_ok=True);os.chdir(V);sys.path.insert(0,V)
sys.path.append(os.path.dirname(os.path.realpath(sys.argv[0])));import rez_tiho
for _q in rez_tiho.proverit(C):sys.exit('СЛОВО СРЕЗАНО '+_q)
R=json.load(open('rez.json'));TL=json.load(open('tl.json'));B0=TL['body']
def syr(t):
    t=(t-B0)*1.2
    for a,b in R['body']:
        if t<b-a:return a+t
        t-=b-a
    return R['body'][-1][1]
x,sr=sf.read('g2.wav',dtype='float32');A=[];N=[]
for a,b in C['kuski']:n=round((b-a)*30);N.append((a,n));y=x[int(a*sr):int(a*sr)+int(n*sr/30)].copy();r=int(.01*sr);y[:r]*=np.linspace(0,1,r);y[-r:]*=np.linspace(1,0,r);A.append(y)
sf.write(f'{O}/L_clean.wav',np.concatenate(A),sr,subtype='PCM_16')
import slova as S
W=[];o=0
for a,n in N:
    W+=[[w,round(max(0,p-a)+o,3),round(min(n/30,q-a)+o,3)] for w,p,q in S.m(S.H) if a-.05<=(p+q)/2<=a+n/30+.05];o+=n/30
json.dump(W,open(f'{O}/slova.json','w'),ensure_ascii=False)
if len(sys.argv)<3:
    import cv2
    import film_kadr as F
    e=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1388x778 -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -g 15 -pix_fmt yuv420p {O}/cam.mp4'.split(),stdin=subprocess.PIPE)
    for a,n in N:
        for i in range(n):e.stdin.write(F.kadr(syr(a+i/30)).tobytes())
    e.stdin.close();e.wait()
print('кадров',sum(n for _,n in N),'слов',len(W));print(' '.join(f'{w}[{p:.2f}]' for w,p,_ in W))

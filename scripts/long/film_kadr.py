import cv2
class Src:
    def __init__(s,f,a):s.f,s.a,s.c,s.n,s.im=f,a,cv2.VideoCapture(f),-1,None;s.N=int(s.c.get(7))
    def get(s,k):
        k=min(max(k,0),s.N-1)
        if k<s.n or k>s.n+90:s.c.set(1,k);s.n=k-1
        while s.n<k:
            ok,x=s.c.read();s.n+=1
            if ok:s.im=x
        return s.im
S=[(11,104,Src('../full/o1.mp4',11)),(104,196,Src('../full/o2.mp4',104)),(196,258.9,Src('../full/o6.mp4',196)),(258.9,481.5,Src('../full/o4.mp4',258)),(481.5,999,Src('../full/o5.mp4',480))];S3=Src('../full/o3.mp4',236);SB=[Src(f'../chast2/otd/t{i:02d}.mp4',i*100) for i in range(21)];EK=Src('ekran2.mp4',0)
HUK=[0]
def kadr(s):                       # s — время по звуку, камера раньше на кадр
    if s>=10000:
        s-=10000+2/30;q=SB[min(20,int(s//100))];return q.get(int(round((s-q.a)*30)))
    s-=1/30;q=S3 if HUK[0] and s>236 else next(v for a,b,v in S if a<=s<b);return q.get(int(round((s-q.a)*30)))

# кадр камеры лонга «Окупасы 2027» по времени сырой записи: камера раньше звука на 2 кадра. Для narezka_longa/iz_longa.py
import cv2,glob
class Src:
    def __init__(s,f,a):s.f,s.a,s.c,s.n,s.im=f,a,cv2.VideoCapture(f),-1,None;s.N=int(s.c.get(7))
    def get(s,k):
        k=min(max(k,0),s.N-1)
        if k<s.n or k>s.n+90:s.c.set(1,k);s.n=k-1
        while s.n<k:
            ok,x=s.c.read();s.n+=1
            if ok:s.im=x
        return s.im
SB=[Src(f'/home/claude/okl/otd_n/k{i*100}.mp4',i*100) for i in range(8)]
def kadr(s):
    s=max(0,s-2/30);q=SB[min(7,int(s//100))];return q.get(int(round((s-q.a)*30)))

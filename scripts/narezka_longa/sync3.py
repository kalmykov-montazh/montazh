# точный сдвиг: окошко камеры на экране против записи камеры. python3 sync3.py экран камера
import cv2,sys,numpy as np
def rd(f,wd,box=None,n=10**9,fpsout=10):
    c=cv2.VideoCapture(f); fps=c.get(5); st=fps/fpsout; k=0; nx=0; o=[]; H=int(c.get(4)*wd/c.get(3))
    while c.grab():
        if k>=nx-1e-6: g=cv2.cvtColor(cv2.resize(c.retrieve()[1],(wd,H),interpolation=cv2.INTER_AREA),6); o.append(g); nx+=st
        k+=1
    return o
S=rd(sys.argv[1],1280); C=rd(sys.argv[2],1280)
det=lambda g:(lambda d:max(d,key=lambda q:q[2]*q[3]) if d is not None else None)(cv2.FaceDetectorYN.create('/home/claude/tools/yunet.onnx','',(g.shape[1],g.shape[0]),0.6).detect(cv2.cvtColor(g,8))[1])
ms=np.median([r for r in map(det,S[::20]) if r is not None],0); mc=np.median([r for r in map(det,C[::20]) if r is not None],0); k=ms[2]/mc[2]
# уточнить масштаб по фону
best=(-1,)
bg=np.median(np.array(S[::15]),0).astype(np.uint8); bc=np.median(np.array(C[::15]),0).astype(np.uint8)
for s in np.arange(k*.9,k*1.1,.004):
    t=cv2.resize(bc[60:400,480:1000],None,fx=s,fy=s,interpolation=cv2.INTER_AREA); r=cv2.matchTemplate(bg,t,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(r)
    if v>best[0]: best=(v,s,p)
v,s,p=best; print('масштаб',round(v,3),round(s,3),p)
h0,h1,w0,w1=60,620,300,980; H,W=int((h1-h0)*s),int((w1-w0)*s); x=int(p[0]-180*s); y=p[1]; H=min(H,S[0].shape[0]-y); 
q=lambda g:cv2.resize(g,(68,max(8,int(68*H/W)))).astype(np.float32).ravel()
A=np.array([q(g[y:y+H,x:x+W]) for g in S]); B=np.array([q(g[h0:h0+int(H/s),w0:w1]) for g in C]); A-=np.median(A,0);B-=np.median(B,0)
A/=np.linalg.norm(A,axis=1,keepdims=True)+1e-6;B/=np.linalg.norm(B,axis=1,keepdims=True)+1e-6; D=A@B.T; R=[]
for L in range(-len(B)+80,len(A)-80): R.append((float(np.diagonal(D,-L).mean()),L/10))
for r in sorted(R)[::-1][:4]: print('совпадение %.3f  камера 0 = экран %.1f'%r)

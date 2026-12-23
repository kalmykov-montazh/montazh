# shov.py вход выход — убрать полосу-шов у верхнего края (Muse дотягивает небо до 9:16) и привести к 1080x1920
import sys,cv2,numpy as np
a=cv2.imdecode(np.fromfile(sys.argv[1],np.uint8),1).astype(np.float32); h_,w_=a.shape[:2]
if h_/w_>16/9+.01: q_=h_-round(w_*16/9); a=a[int(q_*.45):int(q_*.45)+round(w_*16/9)]   # к 9:16
r=a[:260].mean(1); d=np.abs(np.diff(r,axis=0)).sum(1); k=int(d.argmax())
dc=(a[k+3:k+9].mean(0)-a[k-8:k-2].mean(0)); rovno=np.abs(dc-np.median(dc,0)).mean()<12   # шов ровный по всей ширине; край мазка — нет
if d[k]>6 and rovno and not sys.argv[1].endswith('.png'):
    up=cv2.blur(a[k-12:k-1].mean(0)[None],(151,1))[0]; dn=cv2.blur(a[k+3:k+14].mean(0)[None],(151,1))[0]
    a[:k+1]+=(dn-up)[None]; z=a[k-3:k+4].copy(); a[k-3:k+4]=cv2.GaussianBlur(a[k-10:k+11],(1,9),3)[7:14]; print('шов убран, строка',k)
cv2.imwrite(sys.argv[2],cv2.resize(np.clip(a,0,255).astype(np.uint8),(1080,1920),interpolation=cv2.INTER_AREA),[1,95])

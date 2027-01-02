# cvet.py — цвет лица к одобренному виду (02.01.2027: 13 роликов вышли с бледным лицом, 6 с красным, записи телефона были двух видов, обычные и HDR)
# Норма = обычная запись телефона с тёплым LUT 35%: L 58, a 17, b 22,5 (Lab). Поле "cvet":1 в описании — для красных (HDR) записей, ставится ПОСЛЕ тёплого LUT. Поле cc — только для красных записей 2025 года, обычной записи оно делает лицо белым.
# python3 cvet.py видео [видео…] — только измерить: «норма», «БЛЕДНОЕ», «КРАСНОЕ», «ТЁМНОЕ»
import sys,cv2,numpy as np
NORM=(58.,17.,22.5)
def lab(c): return cv2.cvtColor(np.asarray(c,'float32'),cv2.COLOR_BGR2LAB)
def koja(i):   # медиана кожи лица в кадре BGR uint8
    i=cv2.resize(i,(540,round(i.shape[0]*540/i.shape[1]))); h,w=i.shape[:2]; L=lab(i/255.)
    z=np.zeros((h,w),bool); z[int(h*.28):int(h*.66),int(w*.2):int(w*.8)]=1; hue=np.degrees(np.arctan2(L[:,:,2],L[:,:,1]))
    m=(z&(L[:,:,1]>5)&(hue>5)&(hue<80)&(L[:,:,0]>35)&(L[:,:,0]<88)).astype('uint8'); n,lb,s,_=cv2.connectedComponentsWithStats(cv2.erode(m,np.ones((5,5),'uint8')))
    if n<2: return None
    k=1+int(np.argmax(s[1:,4])); return np.median(L[lb==k],0) if s[k,4]>h*w*.02 else None
def zamer(f,t0=3,n=12):
    c=cv2.VideoCapture(f); N=int(c.get(7)); P=[]
    for j in np.linspace(min(t0*30,N*.1),N*.85,n): 
        c.set(1,int(j)); ok,i=c.read(); k=koja(i) if ok else None
        if k is not None: P.append(k)
    return np.median(P,0) if len(P)>=3 else None
def otvet(k):
    if k is None: return 'лицо не нашлось'
    L,a,b=k; C=float(np.hypot(a,b)); return 'ТЁМНОЕ' if L<46 else 'КРАСНОЕ' if C>32 or a>20 else 'БЛЕДНОЕ' if a<11.3 else 'норма'
def skin_w(a,b):   # насколько это цвет кожи: оттенок около 55°, не серое
    hue=np.degrees(np.arctan2(b,a)); C=np.hypot(a,b); return np.exp(-(np.clip(np.abs(hue-54)-11,0,None)/11)**2)*np.clip((C-5)/8,0,1)
def popravka(k,stena=2.5):   # функция Lab->Lab: серое чуть от зелени, кожа к норме, остальное почти не трогаем
    L0,a0,b0=map(float,k); a1=a0+stena; C0=np.hypot(a1,b0); h0=np.arctan2(b0,a1); C1=np.hypot(*NORM[1:]); h1=np.arctan2(NORM[2],NORM[1]); obs=.45*min(1,C1/C0)+.55 if C0>C1 else 1; g=np.log(NORM[0]/100)/np.log(L0/100); g=1+(g-1)*.8
    def f(Q):
        L,a,b=Q[...,0],Q[...,1]+stena*np.clip(Q[...,0]/25,0,1)*np.clip((100-Q[...,0])/15,0,1),Q[...,2]; w=skin_w(a,b); C=np.hypot(a,b); h=np.arctan2(b,a)
        C=C*(w*C1/C0+(1-w)*obs); h=h+w*(h1-h0); L=100*np.power(np.clip(L,0,100)/100,g); return np.stack([L,C*np.cos(h),C*np.sin(h)],-1).astype('float32')
    return f
def kub(k,o,n=33):
    x=np.linspace(0,1,n); B,G,R=np.meshgrid(x,x,x,indexing='ij'); im=np.stack([B,G,R],-1).reshape(1,-1,3).astype('float32'); q=popravka(k)(lab(im)); v=np.clip(cv2.cvtColor(q,cv2.COLOR_LAB2BGR),0,1).reshape(-1,3)
    open(o,'w').write(f'LUT_3D_SIZE {n}\n'+'\n'.join(f'{c:.6f} {b:.6f} {a:.6f}' for a,b,c in v)+'\n')
def dlya(osn,warm,d):   # stage1: замер тела после тёплого LUT, при поле cvet — строка фильтра
    import subprocess,os
    t=f'{d}/_cvet.mp4'; subprocess.run(['ffmpeg','-v','error','-y','-nostdin','-i',osn,'-vf',f"fps=1/3,scale=540:-2{warm},format=yuv420p",'-an','-r','30',t],check=True); k=zamer(t,0); os.remove(t); print('цвет лица до поправки:',otvet(k),None if k is None else [round(float(x),1) for x in k])
    if k is None: return ''
    o=f'{d}/cvet.cube'; kub(k,o); return f',lut3d={o}'
if __name__=='__main__':
    for f in sys.argv[1:]:
        k=zamer(f); print('ЦВЕТ ЛИЦА',f,otvet(k),None if k is None else [round(float(x),1) for x in k])

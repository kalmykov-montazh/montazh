import cv2,numpy as np
order=[3,1,6,2,5,4,8,7]   # гостиная, стол, спальня, комод, комната, кухня, душ, балкон
gam={3:1.32,1:1.30,6:1.22,2:1.25,5:1.22,4:1.12,8:1.22,7:1.35}
rng=np.random.default_rng(90)
for n,k in enumerate(order,1):
    a=cv2.imread(f'up/{k}.jpg');H,W=a.shape[:2]
    if False:
        m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array([(int(W*x),int(H*y)) for x,y in [(.152,.455),(.245,.455),(.245,.52),(.222,.563),(.178,.563),(.152,.52)]])],255)
        sm=cv2.resize(a,(W//4,H//4));sm=cv2.inpaint(sm,cv2.resize(m,(W//4,H//4),interpolation=0),5,cv2.INPAINT_NS)
        f=cv2.GaussianBlur(m,(0,0),5)[...,None]/255.;a=(a*(1-f)+cv2.resize(sm,(W,H),interpolation=cv2.INTER_CUBIC)*f).astype(np.uint8)
    ang=(0.35 if n%2 else -0.35);M=cv2.getRotationMatrix2D((W/2,H/2),ang,1.035)
    a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC)
    c=int(W*.012),int(H*.012);a=a[c[1]:H-c[1],c[0]:W-c[0]]
    lab=cv2.cvtColor(a,cv2.COLOR_BGR2LAB);L=lab[...,0]
    lo,hi=np.percentile(L,[.5,99.6]);x=np.clip((np.arange(256)-lo)/(hi-lo),0,1)
    L=cv2.LUT(L,(255*x**(1/gam[k])).astype(np.uint8))
    L2=cv2.createCLAHE(1.3,(6,6)).apply(L);lab[...,0]=cv2.addWeighted(L,.6,L2,.4,0)
    a=cv2.cvtColor(lab,cv2.COLOR_LAB2BGR)
    hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);hsv[...,1]=cv2.LUT(hsv[...,1],np.clip(np.arange(256)*1.12,0,255).astype(np.uint8));a=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
    cv2.imwrite(f'tmp/{n}.png',a,[16,1])
    w=1600;b=cv2.resize(a,(w,round(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA if a.shape[1]>w else cv2.INTER_CUBIC)
    g=rng.normal(0,1.6,b.shape[:2])[...,None];b=np.clip(b+g,0,255).astype(np.uint8)
    cv2.imwrite(f'out/фото_{n:02d}.jpg'.encode().decode(),b,[1,90]);print(n,k,b.shape)

import sys;sys.path.insert(0,'.')
import film as F,cv2
def list_(ts,out,n=5,w=480):
    L=[]
    for t in ts:
        im=cv2.resize(F.fr(t),(w,w*9//16),interpolation=cv2.INTER_AREA);cv2.putText(im,f'{t:.1f}',(6,18),0,.5,(0,255,255),1);L.append(im)
    while len(L)%n:L.append(L[0]*0)
    cv2.imwrite(out,cv2.vconcat([cv2.hconcat(L[i:i+n]) for i in range(0,len(L),n)]),[1,88])
E=[(a,b,i,k) for a,b,i,k in F.E if i>=5]
ts=[min(a+1.45,b-.25) for a,b,i,k in E]
h=len(ts)//2
list_(ts[:h],'k1.jpg');list_(ts[h:],'k2.jpg')

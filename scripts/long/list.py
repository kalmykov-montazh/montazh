import film as F,kartochki as K,cv2,sys
a,b=int(sys.argv[1]),int(sys.argv[2]);S=[e for e in F.E if e[3][1]>=10000 or e[3][0]=='e'];L=[]
T=[]
for x,y,i,k in S:
    d=y-x
    if k[0]=='e':T+=[x+q for q in ([d*.5] if d<4 else [d*.2,d*.75] if d<14 else [d*.12,d*.4,d*.65,d*.9])]
    elif k[0]=='sv':T+=[y-.4]
    else:T.append(x+min(1.5,d*.7))
print(len(T))
for t in T[a:b]:
    im=cv2.resize(F.fr(t),(480,270),interpolation=cv2.INTER_AREA);cv2.putText(im,f'{t:.1f}',(4,264),0,.5,(0,255,255),1);L.append(im)
while len(L)%5:L.append(L[0]*0)
cv2.imwrite(sys.argv[3],cv2.vconcat([cv2.hconcat(L[i:i+5]) for i in range(0,len(L),5)]),[1,88])

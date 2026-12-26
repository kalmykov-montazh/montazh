import film as F,cv2,sys
T=[1.5,4.5,6.2,8,12,15.5,16.7,17.3]
for x,y,i,k in F.E:
    d=y-x;T.append(x+min(1.6,d*.75))
    if k[0] in('sv','sp'):T.append(y-.4)
    if k[0]=='t' and k[4]:T.append(x+.9)
T+=[F.TOT-25,F.TOT-15,F.TOT-5];T+=[F.BODY+F.K.T(a)+.7 for a,b in F.K.BELL];T.sort()
n=int(sys.argv[1]);print(len(T))
for p in range(n):
    L=[]
    for t in T[p*30:(p+1)*30]:
        im=cv2.resize(F.fr(t),(480,270),interpolation=cv2.INTER_AREA);cv2.putText(im,f'{t:.1f}',(4,264),0,.5,(0,255,255),1);L.append(im)
    if not L:break
    while len(L)%5:L.append(L[0]*0)
    cv2.imwrite(f'l{p}.jpg',cv2.vconcat([cv2.hconcat(L[i:i+5]) for i in range(0,len(L),5)]),[1,85])

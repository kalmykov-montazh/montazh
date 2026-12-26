import cv2,numpy as np,glob
T=sorted(glob.glob('/tmp/claude-tool-results/*/'))[0]
M=dict(kalk='jesivb',dacha='ve03ko',policiya='n7btrf',reestr='sw1uxj',obyav='at577y',signalka='sppk05',semya_okno='h5g4oj',svet_voda='mmrt4g',yaschik='cv1n3j',dok_tel='7zwkj5',sosedi='s05uvc',klyuchi_ruka='0wzk04',sud='6i8rp0',parlament='2uwlon',vzlom='kf9dth',pustaya='aj9ijl')
B=dict(kalk=(32,32,1054,838),dacha=(54,60,1032,846),policiya=(30,28,1056,844),reestr=(46,50,1040,836),obyav=(24,24,1062,848),signalka=(34,32,1052,840),semya_okno=(40,42,1047,828),svet_voda=(32,34,1054,838),yaschik=(42,44,1044,846),dok_tel=(24,34,1062,838),sosedi=(28,32,1058,838),klyuchi_ruka=(52,50,1034,846),sud=(52,60,1033,828),parlament=(40,40,1046,836),vzlom=(35,36,1050,848),pustaya=(41,38,1044,848))
L=[]
for n,k in M.items():
    im=cv2.imread(glob.glob(f'{T}*{k}*')[0]);x0,y0,x1,y1=B[n];im=im[y0:y1,x0:x1].copy();im=cv2.resize(im,(1300,round(1300*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_CUBIC)
    c=(40,30,200) if n in('obyav','vzlom') else (92,196,250);cv2.rectangle(im,(0,0),(im.shape[1]-1,im.shape[0]-1),c,5)
    cv2.imwrite(f'/home/claude/montazh/scripts/plashki_cifry/foto/{n}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,88])

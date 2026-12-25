# zagl.py <снимок> <имя> x0 y0 x1 y1 : заглавная плашка Muse — срезать её рамку, привести к 1400x700, нарисовать нашу золотую рамку
import sys,cv2,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../plashki_cifry'));import cifry
im=cv2.imread(sys.argv[1]);x0,y0,x1,y1=map(int,sys.argv[3:7]);im=im[y0:y1,x0:x1];h,w=im.shape[:2]
if w>2*h:d=(w-2*h)//2;im=im[:,int(d*.6):int(d*.6)+2*h]
else:d=h-w//2;im=im[d//2:d//2+w//2]
im=cv2.resize(im,(1400,700),interpolation=cv2.INTER_AREA if w>1400 else cv2.INTER_CUBIC);m,e=cifry.ramka(1400,700,48,9);im=cifry.kraska(im,cifry.metall(1400,700,False),e)
cv2.imwrite(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'../plashki_cifry/zagolovki/{sys.argv[2]}.webp'),im,[cv2.IMWRITE_WEBP_QUALITY,92])

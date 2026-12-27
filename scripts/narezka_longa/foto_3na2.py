# foto.py <снимок> <имя> x0 y0 x1 y1: фото 3:2 -> plashki_cifry/foto (сверху фото, низ плавно в чёрный)
import cv2,sys,numpy as np
im=cv2.imread(sys.argv[1]);x0,y0,x1,y1=map(int,sys.argv[3:7]);im=im[y0:y1,x0:x1];h=round(1262*im.shape[0]/im.shape[1]);im=cv2.resize(im,(1262,h),interpolation=cv2.INTER_CUBIC)
k=np.ones(h);k[-90:]=np.linspace(1,0,90)
o=np.zeros((1355,1262,3),np.uint8);o[:h]=(im*k[:,None,None]).astype(np.uint8)
cv2.imwrite(f'/home/claude/montazh/scripts/plashki_cifry/foto/{sys.argv[2]}.webp',o,[cv2.IMWRITE_WEBP_QUALITY,92])

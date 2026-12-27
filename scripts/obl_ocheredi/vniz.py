# vniz.py код N : опустить картинку на N точек, сверху дорастить чистым небом
import cv2,sys,numpy as np
n,k=sys.argv[1],int(sys.argv[2]);p=f'nov/{n}.png';im=cv2.imread(p);h,w=im.shape[:2]
t=cv2.resize(im[2:42],(w,k+40),interpolation=cv2.INTER_CUBIC)  # небо растянуть, без отражений
o=np.vstack([t,im[42:]])[:h];cv2.imwrite(p,o)

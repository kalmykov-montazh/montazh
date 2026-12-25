# chist.py <снимок> <куда> : убрать скруглённые углы снимка окна просмотра
import sys,cv2,numpy as np
im=cv2.imread(sys.argv[1]);h,w=im.shape[:2];m=np.full((h,w),255,np.uint8);r=22
cv2.rectangle(m,(r,2),(w-r,h-3),0,-1);cv2.rectangle(m,(2,r),(w-3,h-r),0,-1)
for x in(r+1,w-r-2):
    for y in(r+1,h-r-2):cv2.circle(m,(x,y),r-1,0,-1)
cv2.imwrite(sys.argv[2],cv2.inpaint(im,m,4,cv2.INPAINT_TELEA));print(w,h)

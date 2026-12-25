import film as F,cv2,numpy as np
L=[]
for t in(20.8,101,150,330,560,805,1123,1880):
    im=F.fr(t);L.append(cv2.resize(im[63:1008],(232,114),interpolation=cv2.INTER_AREA))
np.save('lenta.npy',np.array(L))

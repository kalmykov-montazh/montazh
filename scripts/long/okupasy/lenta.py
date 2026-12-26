import film as F,cv2,numpy as np
L=[]
for t in(24.5,83,105,152,215,300,415,470):
    im=F.fr(t);L.append(cv2.resize(im[63:1008],(232,114),interpolation=cv2.INTER_AREA))
np.save('lenta.npy',np.array(L))

# shirina.py <картинки>: ширина лица к высоте лоб-подбородок (сетка 468 точек). Больше = лицо шире
import sys,cv2,glob,numpy as np
from ai_edge_litert.interpreter import Interpreter as I
g=lambda n:glob.glob('/tmp/wh/**/'+n,recursive=True)[0]
def net(f):
    i=I(g(f));i.allocate_tensors();return i
L=net('face_landmark.tflite');C=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
def pts(im,x,y,s):
    M=np.float32([[192/s,0,-(x-s/2)*192/s],[0,192/s,-(y-s/2)*192/s]]);c=cv2.warpAffine(im,M,(192,192))[:,:,::-1].astype(np.float32)/255
    L.set_tensor(L.get_input_details()[0]['index'],c[None]);L.invoke()
    o=[L.get_tensor(d['index']) for d in L.get_output_details()];p=[a for a in o if a.size==1404][0].reshape(-1,3)[:,:2]*s/192+[x-s/2,y-s/2]
    return p,max(float(a.ravel()[0]) for a in o if a.size==1)
for f in sys.argv[1:]:
    im=cv2.imdecode(np.fromfile(f,np.uint8),1);G=cv2.cvtColor(im,6);b=C.detectMultiScale(G,1.05,5,minSize=(110,110));best=None
    for x,y,w,h in b:
        p,s=pts(im,x+w/2,y+h/2,w*1.5)
        for _ in range(3): a,z=p.min(0),p.max(0);q=(a+z)/2;p,s=pts(im,q[0],q[1],max(z-a)*1.5)
        if best is None or s>best[1]: best=(p,s)
    if best is None: print(f,'не найдено');continue
    p,s=best;d=lambda a,b:np.linalg.norm(p[a]-p[b]);h=d(10,152)
    print(f"{f.split('/')[-1]:18} скулы/высота {d(234,454)/h:.3f}  челюсть/высота {d(172,397)/h:.3f}  челюсть/глаза {d(172,397)/d(33,263):.3f}  уверенность {s:.2f}")

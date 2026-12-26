# ЧИСТЫЙ ФОН (Евгений 26.12.2026 17:02): комната как снята, БЕЗ размытия и БЕЗ вырезания фигуры. Одна правка на весь кадр: чуть светлее, чуть теплее, края слегка темнее.
# otd.py <от> <до> <выход> <вход 1388x778 30 к/с>. Вызов прежний, работает в разы быстрее. Размытие сюда не возвращать.
import cv2,numpy as np,sys,subprocess
cv2.setNumThreads(1);W,H=1388,778
x=np.arange(256)/255.;x=np.clip(x**.87,0,1);x=np.clip(x+.05*np.sin(2*np.pi*(x-.5))*.5,0,1)            # светлее, контраст мягко
LUT=np.stack([np.clip(x*255*k,0,255) for k in(.925,.995,1.05)],-1).round().astype(np.uint8)[None]        # B,G,R: теплее
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r=np.sqrt(((xx-620)/900)**2+((yy-400)/560)**2)
KR=cv2.merge([(255*(1-.22*np.clip((r-.45)/.75,0,1)**1.6)).astype(np.uint8)]*3)                       # края слегка темнее, лицо не трогает
def chisto(im):return cv2.multiply(cv2.LUT(im,LUT),KR,scale=1/255)
if __name__=='__main__':
    a,b,out,SRCF=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3],sys.argv[4]
    c=cv2.VideoCapture(SRCF);c.set(cv2.CAP_PROP_POS_FRAMES,int(a*30));n=0
    ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p {out}'.split(),stdin=subprocess.PIPE)
    for _ in range(int((b-a)*30)):
        k,im=c.read()
        if not k:break
        ff.stdin.write(chisto(im).tobytes());n+=1
    ff.stdin.close();ff.wait();print('готово',out,n)

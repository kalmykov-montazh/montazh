# obl_sobrat.py <куда.png> <4 снимка четвертей> : обложка Muse 1080x1920, снятая из окна просмотра повёрнутой на 90° (верх-лево, верх-право, низ-лево, низ-право). Убирает шов в небе сверху.
import sys,cv2,numpy as np
q=[cv2.resize(cv2.imread(x),(960,540)) for x in sys.argv[2:6]];im=cv2.rotate(cv2.vconcat([cv2.hconcat(q[:2]),cv2.hconcat(q[2:])]),cv2.ROTATE_90_CLOCKWISE).astype(np.float32)
r=np.median(im[60:290],1);d=np.abs(r[4:]-r[:-4]).sum(1);k=int(d.argmax())+62
g=np.abs((im[k+4]-im[k-4])-np.median(im[k+4]-im[k-4],0)).mean()
if 3<d.max()<20 and g<6:   # сила больше 20 — это рама или карниз, не шов
    a,b=im[k-14:k-5].mean(0),im[k+6:k+15].mean(0);sm=cv2.blur((b-a)[None],(201,1))[0];w=np.clip((np.arange(k)-(k-140))/140,0,1)[:,None,None]
    im[:k]+=sm[None]*w;im[k-5:k+6]=np.linspace(im[k-6],im[k+6],11);print('шов сглажен, строка',k,'сила',round(float(d.max()),1))
cv2.imwrite(sys.argv[1],np.clip(im,0,255).astype(np.uint8))

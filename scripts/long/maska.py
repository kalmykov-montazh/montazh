# закрывает строку с именем поставщика отелей на записи экрана; ищет её в каждом кадре
import cv2,numpy as np,subprocess,json
V='/home/claude/chast2/ekran/ekran.mp4'
c=cv2.VideoCapture(V);c.set(1,600*30);_,im=c.read()
T=cv2.cvtColor(im[392:414,372:640],cv2.COLOR_BGR2GRAY)          # значок и «Поиск от Kalmykov Group»
cv2.imwrite('tpl.png',im[380:445,340:1480])
c.set(1,0);N=int(c.get(7));O=[]
ff=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -an -c:v libx264 -preset veryfast -crf 16 -g 60 -pix_fmt yuv420p ekran.mp4'.split(),stdin=subprocess.PIPE)
R=[(385,770),(1580,1602),(1684,1785)]
for n in range(N):
    k,im=c.read()
    if not k:break
    t=n/30
    if any(a<=t<b for a,b in R):
        g=cv2.cvtColor(im[40:1068,364:652],cv2.COLOR_BGR2GRAY);r=cv2.matchTemplate(g,T,cv2.TM_CCOEFF_NORMED);_,m,_,p=cv2.minMaxLoc(r)
        O.append((n,round(float(m),2),p[1]+40))
        if m>.5:
            y=p[1]+40;a,b=max(60,y-12),min(1068,y+42);im[a:b,362:1592]=(247,243,240)
    ff.stdin.write(im.tobytes())
ff.stdin.close();ff.wait();json.dump(O,open('maska.json','w'));print(N,len(O))

# obl_v_rolik.py код … : меняет первые 4 кадра готового ролика на обложку GPT, звук не трогает. Надпись выше 235 точек — не берёт, обложку перерисовать
import sys,cv2,numpy as np,subprocess,os,shutil
for n in sys.argv[1:]:
    d='/home/claude/sh/'+n; im=cv2.imread(f'/home/claude/obl/gpt/{n}.png'); h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    m=((h[:,:,0]<8)|(h[:,:,0]>172))&(h[:,:,1]>200)&(h[:,:,2]>150); r=m[:900,150:930].mean(1); y=next(i for i in range(880) if (r[i:i+20]>.5).all())
    s=0; assert y>=235,('надпись высоко, перерисовать обложку',n,y)
    if s: im=cv2.copyMakeBorder(im,s,0,0,0,cv2.BORDER_REFLECT)[:1920]
    if not os.path.exists(d+'/bez_gpt.mp4'): os.link(d+'/final.mp4',d+'/bez_gpt.mp4')
    cv2.imwrite(d+'/cover.png',im); cv2.imwrite(d+'/oblozhka.jpg',im,[1,94])
    subprocess.run(['ffmpeg','-y','-v','error','-i',d+'/bez_gpt.mp4','-i',d+'/cover.png','-filter_complex',"[0:v][1:v]overlay=enable='lt(n,4)',format=yuv420p[v]",'-map','[v]','-map','0:a','-c:a','copy','-c:v','libx264','-preset','medium','-crf','17','-maxrate','12000k','-bufsize','24000k','-x264-params','aq-mode=3','-movflags','+faststart',d+'/nov.mp4'],check=True)
    os.replace(d+'/nov.mp4',d+'/final.mp4'); print(n,'верх надписи был',y,'сдвиг',s)

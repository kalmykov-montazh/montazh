# obl.py код … : обложка «ФОРМАТ ГРИШИ» первыми 4 кадрами готового ролика и обложка.jpg, звук не трогает. Верх чёрточек выше 250 точек не берёт (срежет сетка Instagram)
import sys,cv2,numpy as np,subprocess,os,shutil
for n in sys.argv[1:]:
    d='/home/claude/sh/'+n; im=cv2.imread(f'/home/claude/obl/gpt/{n}.png'); h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    H,S,V=cv2.split(h); m=((S>190)&(V>120)&((H<8)|(H>172)|((H>20)&(H<32))|((H>108)&(H<124)))).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,25),np.uint8)); y=int(np.argmax(m[:900,40:1040].sum(1)>30)); s=0
    if y<250: print('ВНИМАНИЕ: верх чёрточек',y,'сверить глазами',n)
    if not os.path.exists(d+'/bez_gpt.mp4'): os.link(d+'/final.mp4',d+'/bez_gpt.mp4')
    cv2.imwrite(d+'/cover.png',im); cv2.imwrite(d+'/oblozhka.jpg',im,[1,94])
    subprocess.run(['ffmpeg','-y','-v','error','-i',d+'/bez_gpt.mp4','-i',d+'/cover.png','-filter_complex',"[0:v][1:v]overlay=enable='lt(n,4)',format=yuv420p[v]",'-map','[v]','-map','0:a','-c:a','copy','-c:v','libx264','-preset','medium','-crf','17','-maxrate','12000k','-bufsize','24000k','-x264-params','aq-mode=3','-movflags','+faststart',d+'/nov.mp4'],check=True)
    os.replace(d+'/nov.mp4',d+'/final.mp4'); print(n,'верх надписи был',y,'сдвиг',s)

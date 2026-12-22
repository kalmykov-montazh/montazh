import sys,glob,os,numpy as np
from PIL import Image,ImageDraw
from collections import deque
for f in sorted(glob.glob('raw_*.png')):
    n=os.path.basename(f)[4:-4]
    im=Image.open(f).convert('RGB'); a=np.asarray(im).astype(int); w,h=im.size
    if n=='206_1': box=(6,8,w-6,h-8)
    else:
        g=(a[:,:,0]-a[:,:,2]>70)&(a[:,:,0]>120)  # золото рамки
        cols=np.where(g[h//3:2*h//3].mean(0)>.75)[0]; rows=np.where(g[:,w//3:2*w//3].mean(1)>.75)[0]
        if len(cols)<2 or len(rows)<2: print('нет рамки',n,len(cols),len(rows)); box=(0,0,w,h)
        else: box=(cols[0]-1,rows[0]-1,cols[-1]+2,rows[-1]+2)
    c=im.crop(box); m=Image.new('L',(c.width*2,c.height*2),0); r=int(min(c.size)*.075); ImageDraw.Draw(m).rounded_rectangle((2,2,c.width*2-3,c.height*2-3),r*2,fill=255); c=c.convert('RGBA'); c.putalpha(m.resize(c.size)); c.save(f'/home/claude/bank/{n}.png'); print(n,box,c.size)

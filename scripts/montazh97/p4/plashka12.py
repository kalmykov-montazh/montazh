import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
from collections import deque
base=Image.open('/home/claude/p4/p12_crop.png').convert('RGB'); a=np.array(base).astype(int)
bg=np.array([221,221,221]); diff=np.abs(a-bg).sum(2)
h,w=diff.shape; mask=np.zeros((h,w),bool); q=deque()
for x in range(w):
    for y in (0,h-1): q.append((y,x))
for y in range(h):
    for x in (0,w-1): q.append((y,x))
while q:
    y,x=q.popleft()
    if 0<=y<h and 0<=x<w and not mask[y,x] and diff[y,x]<40:
        mask[y,x]=True; q.extend([(y+1,x),(y-1,x),(y,x+1),(y,x-1)])
alpha=np.where(mask,0,255).astype(np.uint8)
im=Image.fromarray(np.dstack([np.array(base),alpha]).astype(np.uint8),'RGBA')
cream=tuple(np.median(a[60:75,120:400].reshape(-1,3),0).astype(int))
d=ImageDraw.Draw(im); d.rectangle((78,72,1018,250),fill=cream+(255,))
F1='/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'; F2='/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
def fit(t,path,size,maxw):
    while True:
        f=ImageFont.truetype(path,size)
        if d.textlength(t,font=f)<=maxw or size<30: return f
        size-=2
l1,l2,out=sys.argv[1],sys.argv[2],sys.argv[3]
f1=fit(l1,F1,92,930); f2=fit(l2,F2,54,900)
b1=d.textbbox((0,0),l1,font=f1); b2=d.textbbox((0,0),l2,font=f2)
h1=b1[3]-b1[1]; h2=b2[3]-b2[1]; gap=22
y0=78+max(0,(166-(h1+gap+h2))//2)
d.text((92,y0-b1[1]),l1,font=f1,fill=(12,14,22,255))
d.text((94,y0+h1+gap-b2[1]),l2,font=f2,fill=(20,22,30,255))
im.save(out)

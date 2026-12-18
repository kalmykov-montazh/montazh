# getcov.py N файл — обложка в covers с проверкой, что не повтор
import sys,hashlib,glob,os
from PIL import Image
n,f=sys.argv[1:3]; h=lambda p:hashlib.md5(Image.open(p).convert('RGB').tobytes()).hexdigest()
m=h(f); d=[p for p in glob.glob('/home/claude/covers/*.png') if h(p)==m and not p.endswith(f'_{n}.png')]
if d: print('ПОВТОР!',n,d); sys.exit(1)
im=Image.open(f).convert('RGB'); im.save(f'/home/claude/covers/cover_{n}.png'); print('обложка',n,im.size)

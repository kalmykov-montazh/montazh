# karty_mus.py файл.json — карточки Мус в bank/<имя>.png (обрезка по рамке, ширина 1240) и лист w/karty.jpg
import sys,glob,os,subprocess
from PIL import Image
sys.path.insert(0,'/home/claude'); subprocess.run(['python3','/home/claude/repo/scripts/plashki_muse/obrez.py',sys.argv[1],'/home/claude/w/kn'],check=True)
import json; N=list(json.load(open(sys.argv[1])))
W=Image.new('RGB',(1300,540*((len(N)+1)//2)//2+20),(230,228,220))
for i,n in enumerate(N):
    c=Image.open(f'/home/claude/w/kn/{n}.png'); c=c.resize((1240,round(c.height*1240/c.width)),Image.LANCZOS); c.save(f'/home/claude/bank/{n}.png'); t=c.resize((630,round(c.height*630/1240))); W.paste(t,(10+i%2*645,10+i//2*268),t)
W.save('/home/claude/w/karty.jpg',quality=90)

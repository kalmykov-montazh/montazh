# znak_shorts.py <картинка> <готовая.png> [x y] : обложка шортса 1080x1920, справа вверху строкой KG и KALMYKOV GROUP (как на лонге). По умолчанию правый край 1046, верх 246 — ниже среза сетки Instagram
import sys,subprocess,os
from PIL import Image,ImageDraw,ImageFilter
SA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sait/icon-512.png')
im=Image.open(sys.argv[1]).convert('RGB').resize((1080,1920),Image.LANCZOS) if Image.open(sys.argv[1]).size!=(1080,1920) else Image.open(sys.argv[1]).convert('RGB')
K,W,H,G=118,372,78,10; X=int(sys.argv[3]) if len(sys.argv)>3 else 1046-K-G-W; Y=int(sys.argv[4]) if len(sys.argv)>4 else 246
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="210"><rect x="9" y="9" width="982" height="192" rx="52" fill="#0a0a0d" stroke="#C9A24B" stroke-width="16"/><text x="500" y="136" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="88" fill="#fff" textLength="880" lengthAdjust="spacingAndGlyphs">KALMYKOV <tspan fill="#FFD23F">GROUP</tspan></text></svg>'
open('/tmp/zs.svg','w').write(svg);subprocess.run(['rsvg-convert','/tmp/zs.svg','-o','/tmp/zs.png'],check=True)
k=Image.open(SA).convert('RGB').resize((K,K),Image.LANCZOS);m=Image.new('L',(504,504),0);ImageDraw.Draw(m).rounded_rectangle((0,0,503,503),126,fill=255);m=m.resize((K,K),Image.LANCZOS)
t=Image.open('/tmp/zs.png').resize((W,H),Image.LANCZOS);ty=Y+(K-H)//2;tx=X+K+G
sh=Image.new('L',im.size,0);sh.paste(m,(X+4,Y+6));sh.paste(t.split()[3],(tx+4,ty+6),t.split()[3]);sh=sh.filter(ImageFilter.GaussianBlur(7)).point(lambda v:int(v*.7))
im.paste((8,14,28),(0,0),sh);im.paste(k,(X,Y),m);im.paste(t,(tx,ty),t);im.save(sys.argv[2])

# znak.py <картинка> <готовая.jpg> : обложка лонга 1280x720, справа вверху KG и под ним KALMYKOV GROUP белым с тенью (стиль 25.12.2026)
import sys,subprocess,os
from PIL import Image,ImageOps,ImageDraw,ImageFilter
R=os.path.dirname(os.path.abspath(__file__));SA='/home/claude/montazh/sait/icon-512.png'
if not os.path.exists(SA):SA='sait/icon-512.png'
im=ImageOps.fit(Image.open(sys.argv[1]).convert('RGB'),(1280,720),Image.LANCZOS)
svg='<svg xmlns="http://www.w3.org/2000/svg" width="960" height="160"><text x="480" y="104" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="82" fill="#fff" textLength="880" lengthAdjust="spacingAndGlyphs">KALMYKOV <tspan fill="#FFD23F">GROUP</tspan></text></svg>'
open('/tmp/z.svg','w').write(svg);subprocess.run(['rsvg-convert','/tmp/z.svg','-o','/tmp/z.png'],check=True)
K=126;X=1280-28-240;cx=X+120;Y=20
k=Image.open(SA).convert('RGB').resize((K,K),Image.LANCZOS);m=Image.new('L',(504,504),0);ImageDraw.Draw(m).rounded_rectangle((0,0,503,503),126,fill=255);m=m.resize((K,K),Image.LANCZOS)
t=Image.open('/tmp/z.png').resize((264,44),Image.LANCZOS)
sh=Image.new('L',im.size,0);sh.paste(m,(cx-K//2+3,Y+5));sh.paste(t.split()[3],(cx-132+2,Y+K+2),t.split()[3]);sh=sh.filter(ImageFilter.GaussianBlur(5)).point(lambda v:min(255,int(v*1.15)))
im.paste((8,14,28),(0,0),sh);im.paste(k,(cx-K//2,Y),m);im.paste(t,(cx-132,Y+K),t);im.save(sys.argv[2],quality=93)

# znak.py <картинка> <готовая.jpg> : обложка лонга 1280x720, справа вверху KG и под ним KALMYKOV GROUP белым с тенью (стиль 25.12.2026)
import sys,subprocess,os
from PIL import Image,ImageOps,ImageDraw,ImageFilter
R=os.path.dirname(os.path.abspath(__file__));SA='/home/claude/montazh/sait/icon-512.png'
if not os.path.exists(SA):SA='sait/icon-512.png'
im=ImageOps.fit(Image.open(sys.argv[1]).convert('RGB'),(1280,720),Image.LANCZOS)
W=250;H=52  # название в рамке, как у KG: чёрная плашка, золотой кант (Евгений 25.12.2026 17:46)
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="208"><rect x="9" y="9" width="982" height="190" rx="52" fill="#0a0a0d" stroke="#C9A24B" stroke-width="18"/><text x="500" y="134" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="86" fill="#fff" textLength="880" lengthAdjust="spacingAndGlyphs">KALMYKOV <tspan fill="#FFD23F">GROUP</tspan></text></svg>'
open('/tmp/z.svg','w').write(svg);subprocess.run(['rsvg-convert','/tmp/z.svg','-o','/tmp/z.png'],check=True)
K=116;cx=1280-24-W//2;Y=18;G=7
k=Image.open(SA).convert('RGB').resize((K,K),Image.LANCZOS);m=Image.new('L',(504,504),0);ImageDraw.Draw(m).rounded_rectangle((0,0,503,503),126,fill=255);m=m.resize((K,K),Image.LANCZOS)
t=Image.open('/tmp/z.png').resize((W,H),Image.LANCZOS)
sh=Image.new('L',im.size,0);sh.paste(m,(cx-K//2+3,Y+5));sh.paste(t.split()[3],(cx-W//2+3,Y+K+G+4),t.split()[3]);sh=sh.filter(ImageFilter.GaussianBlur(5)).point(lambda v:int(v*.75))
im.paste((8,14,28),(0,0),sh);im.paste(k,(cx-K//2,Y),m);im.paste(t,(cx-W//2,Y+K+G),t);im.save(sys.argv[2],quality=93)

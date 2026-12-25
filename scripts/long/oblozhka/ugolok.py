# ugolok.py <картинка> <готовая.jpg> : обложка лонга 1280x720 + одинаковый уголок «флаг Испании + KALMYKOV GROUP» слева вверху
import sys,subprocess
from PIL import Image,ImageOps
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="760" height="136">
<rect x="3" y="3" width="754" height="130" rx="26" fill="#0a0a0d" stroke="#D6B15C" stroke-width="5"/>
<clipPath id="f"><rect x="26" y="31" width="112" height="74" rx="8"/></clipPath>
<g clip-path="url(#f)"><rect x="26" y="31" width="112" height="74" fill="#C60B1E"/><rect x="26" y="49.5" width="112" height="37" fill="#FFC400"/></g>
<text x="162" y="87" font-family="Montserrat" font-weight="900" font-size="53" fill="#fff" textLength="568" lengthAdjust="spacingAndGlyphs">KALMYKOV <tspan fill="#F0C75E">GROUP</tspan></text></svg>'''
open('u.svg','w').write(svg);subprocess.run(['rsvg-convert','u.svg','-o','u.png'],check=True)
im=ImageOps.fit(Image.open(sys.argv[1]).convert('RGB'),(1280,720),Image.LANCZOS)
u=Image.open('u.png');w=400;u=u.resize((w,round(w*136/760)),Image.LANCZOS);im.paste(u,(26,22),u);k=Image.open('sait/icon-512.png').convert('RGBA').resize((124,124),Image.LANCZOS)  # KG справа вверху
from PIL import ImageDraw
m=Image.new('L',(496,496),0);ImageDraw.Draw(m).rounded_rectangle((0,0,495,495),124,fill=255);m=m.resize((124,124),Image.LANCZOS);im.paste(k.convert('RGB'),(1280-124-26,22),m);im.save(sys.argv[2],quality=93)

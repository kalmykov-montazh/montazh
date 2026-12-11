from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
R = os.environ.get('REPO', os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); F9=f'{R}/hf/pustaya2/fonts/montserrat-900.ttf'; F8=f'{R}/hf/pustaya2/fonts/montserrat-800.ttf'
GOLD=(201,162,75,255); YEL=(255,204,0,255); WH=(255,255,255,255); GR=(185,190,200,255)
def shadow(card, box, r):
    sh=Image.new('RGBA',card.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle(box,r,fill=(0,0,0,160)); return Image.alpha_composite(card, sh.filter(ImageFilter.GaussianBlur(20)))
def frame(d, box, r):
    d.rounded_rectangle(box, r, fill=GOLD); x0,y0,x1,y1=box; d.rounded_rectangle((x0+5,y0+5,x1-5,y1-5), r-3, fill=(13,15,22,248))
def pill(d, x, y, t, f):
    w=int(d.textlength(t,font=f))+52; d.rounded_rectangle((x,y,x+w,y+f.size+30),(f.size+30)//2,fill=YEL); d.text((x+26,y+13),t,font=f,fill=(15,15,15,255))
kg=Image.open(f'{R}/hf/kg.png').convert('RGBA')
# A: большая карточка на пустом слайде «Всё по переезду»
P=30; W,H=1180,400; c=Image.new('RGBA',(W+2*P,H+2*P),(0,0,0,0)); c=shadow(c,(P,P+16,P+W,P+H+16),32); d=ImageDraw.Draw(c); frame(d,(P,P,P+W,P+H),32)
k=kg.resize((96,96),Image.LANCZOS); c.paste(k,(P+44,P+44),k)
d.text((P+160,P+50),'kalmykovgroup.com',font=ImageFont.truetype(F9,74),fill=GOLD)
d.text((P+46,P+170),'Юристы по ВНЖ, аренда, ипотека, растаможка',font=ImageFont.truetype(F9,42),fill=WH)
d.text((P+46,P+230),'Проверенные люди, написать в один клик',font=ImageFont.truetype(F8,34),fill=GR)
pill(d,P+46,P+296,'Ссылка в описании',ImageFont.truetype(F9,36)); c.save('endA.png'); print('A',c.size)
# B: нижняя полоса на крупном плане до конца
W,H=1420,150; c=Image.new('RGBA',(W+2*P,H+2*P),(0,0,0,0)); c=shadow(c,(P,P+14,P+W,P+H+14),30); d=ImageDraw.Draw(c); frame(d,(P,P,P+W,P+H),30)
k=kg.resize((86,86),Image.LANCZOS); c.paste(k,(P+34,P+32),k)
d.text((P+140,P+34),'kalmykovgroup.com',font=ImageFont.truetype(F9,66),fill=GOLD)
pill(d,P+930,P+40,'Ссылка в описании',ImageFont.truetype(F9,30)); c.save('endB.png'); print('B',c.size)

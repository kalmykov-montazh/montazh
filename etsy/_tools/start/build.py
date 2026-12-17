from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
d='/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('D',d+'DejaVuSans.ttf')); pdfmetrics.registerFont(TTFont('DB',d+'DejaVuSans-Bold.ttf'))
NAVY=HexColor('#1F2A44'); GOLD=HexColor('#C9A227'); CREAM=HexColor('#F6F0E6'); GREEN=HexColor('#2F5D50'); TXT=HexColor('#333333')
c=canvas.Canvas('START-HERE-Kalmykov-Group.pdf',pagesize=A4); W,H=A4
for block in open('text.md').read().strip().split('\n\n'):
    L=block.strip().split('\n'); title=L[0].split('—')[1].strip(); intro=L[1]; items=L[2:9]; tail=L[9:]
    c.setFillColor(CREAM); c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(GREEN); c.setFont('DB',10); c.drawCentredString(W/2,H-50,'SPAIN LIFE TOOLKIT · KALMYKOV GROUP')
    c.setStrokeColor(GOLD); c.setLineWidth(2); c.line(W/2-60,H-60,W/2+60,H-60)
    c.setFillColor(NAVY); c.setFont('DB',30); c.drawCentredString(W/2,H-102,title)
    y=H-140; c.setFont('D',11.5); c.setFillColor(TXT); c.drawString(52,y,intro); y-=30
    for it in items:
        num,rest=it.split('. ',1); head,body=rest.split('. ',1)
        c.setFillColor(GOLD); c.circle(62,y+4,10,fill=1,stroke=0); c.setFillColor(HexColor('#FFFFFF')); c.setFont('DB',11); c.drawCentredString(62,y,num)
        c.setFillColor(NAVY); c.setFont('DB',12.5); c.drawString(82,y,head); y-=17
        c.setFillColor(TXT); c.setFont('D',10.5)
        for l in simpleSplit(body,'D',10.5,W-82-50): c.drawString(82,y,l); y-=14
        y-=11
    c.setStrokeColor(GOLD); c.setLineWidth(0.8); c.line(52,y+4,W-52,y+4); y-=14
    for i,t in enumerate(tail):
        f,s,col=(('D',10,TXT),('DB',10,GREEN),('D',8.5,HexColor('#666666')))[min(i,2)]
        c.setFont(f,s); c.setFillColor(col)
        for l in simpleSplit(t,f,s,W-104): c.drawString(52,y,l); y-=13
        y-=4
    print(title,'bottom y',round(y))
    c.showPage()
c.save()

import io
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import Color, white
d='/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('D',d+'DejaVuSans.ttf')); pdfmetrics.registerFont(TTFont('DB',d+'DejaVuSans-Bold.ttf'))
TXT=Color(0.117647,0.141176,0.188235); RED=Color(0.701961,0.070588,0.180392)
W,H=595.2756,841.8898; X=63; WID=538.6-63; FS=10.8; LEAD=16.0
import pymupdf
ORIG='/home/claude/etsy/bundles/Guia-Arraigo-2027-Kalmykov-Group.pdf'
REG={1:[(147,205)],2:[(579,589),(604,646)],3:[(137,234)],5:[(448,459)]}
doc=pymupdf.open(ORIG)
for n,rs in REG.items():
    for t,b in rs:
        doc[n].add_redact_annot(pymupdf.Rect(58,t-1,560,b+2),fill=(1,1,1))
    doc[n].apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE)
doc.save('/tmp/arraigo_red.pdf')
SRC='/tmp/arraigo_red.pdf'
def cover(c,top,bottom):  # pdfplumber tops
    c.setFillColor(white); c.rect(58,H-bottom-3,W-58-40,bottom-top+5,fill=1,stroke=0)
def para(c,text,top,maxlines):
    lines=simpleSplit(text,'D',FS,WID)
    assert len(lines)<=maxlines,(len(lines),maxlines,text[:40])
    c.setFillColor(TXT); c.setFont('D',FS)
    y=H-top-8.3
    for l in lines: c.drawString(X,y,l); y-=LEAD
    return len(lines)
def bullet(c,text,top,x=65):
    c.setFillColor(RED); c.setFont('DB',10); c.drawString(x,H-top-8.3,'•')
    c.setFillColor(TXT); c.setFont('D',FS); c.drawString(x+14,H-top-8.3,text)
pages={}
def pg(n):
    if n not in pages:
        b=io.BytesIO(); pages[n]=(b,canvas.Canvas(b,pagesize=(W,H)))
    return pages[n][1]
# page 2: intro paragraph about the regulation
c=pg(1); cover(c,147,205)
para(c,"Desde el 20 de mayo de 2025 rige el nuevo Reglamento de Extranjería (Real Decreto 1155/2024), reformado en abril de 2026 por el Real Decreto 316/2026. Con la reforma no puedes pedir un arraigo si ya tienes una autorización de estancia o residencia, o un trámite abierto para conseguirla, renovarla o modificarla.",147,4)
# page 3: socioformativo
c=pg(2); cover(c,579,589)
bullet(c,"Informe de integración social y no tener antecedentes penales",579)
cover(c,604,646)
para(c,"Mientras te formas puedes trabajar por cuenta ajena hasta 30 horas a la semana. El tiempo que pasaste como solicitante de protección internacional puede no contar para los 2 años, así que revisa tu caso con un abogado antes de presentar.",604,3)
# page 4: arraigo familiar
c=pg(3); cover(c,137,234)
n=para(c,"Con el nuevo Reglamento el arraigo familiar quedó para dos casos ligados a ciudadanos de la UE, del Espacio Económico Europeo o de Suiza. Lo pide el padre, la madre o el tutor de un menor de esos países que vive en España, o la persona que cuida a un familiar europeo con discapacidad. No exige tiempo mínimo en España y dura 5 años.",137,5)
para(c,"Si tu familia es española, te corresponde otro trámite, el de familiar de español.",137+n*LEAD+7,1)
# page 6: sources
c=pg(5); cover(c,448,459)
bullet(c,"Real Decreto 316/2026 e Instrucciones SEM 1/2025 y SEM 2/2025",448)
r=PdfReader(SRC); w=PdfWriter()
for i,p in enumerate(r.pages):
    if i in pages:
        b,c=pages[i]; c.save(); b.seek(0); p.merge_page(PdfReader(b).pages[0])
    w.add_page(p)
w.add_metadata({'/Title':'Arraigo 2027','/Author':'Kalmykov Group'})
w.write('Guia-Arraigo-2027-Kalmykov-Group.pdf'); print('ok')

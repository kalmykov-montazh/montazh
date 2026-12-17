import io, pymupdf
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import Color
d='/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('D',d+'DejaVuSans.ttf')); pdfmetrics.registerFont(TTFont('DB',d+'DejaVuSans-Bold.ttf'))
TXT=Color(0.117647,0.141176,0.188235)
W,H=595.2756,841.8898
def fix(src,dst,edits,title):
    doc=pymupdf.open(src)
    for (pn,top,bot,_,_,_) in edits:
        doc[pn].add_redact_annot(pymupdf.Rect(58,top-1,560,bot+2),fill=(1,1,1))
    for pn in {e[0] for e in edits}: doc[pn].apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE)
    doc.save('/tmp/red.pdf')
    r=PdfReader('/tmp/red.pdf'); w=PdfWriter(); ov={}
    for (pn,top,bot,font,size,text) in edits:
        if pn not in ov: b=io.BytesIO(); ov[pn]=(b,canvas.Canvas(b,pagesize=(W,H)))
        c=ov[pn][1]; c.setFillColor(TXT); c.setFont(font,size)
        assert pdfmetrics.stringWidth(text,font,size)<=538-63, text
        c.drawString(63,H-top-size*0.77,text)
    for i,p in enumerate(r.pages):
        if i in ov: b,c=ov[i]; c.save(); b.seek(0); p.merge_page(PdfReader(b).pages[0])
        w.add_page(p)
    w.add_metadata({'/Title':title,'/Author':'Kalmykov Group'}); w.write(dst)
B='/home/claude/etsy/bundles/'
fix(B+'Guia-Nacionalidad-espanola-en-2-anos-Kalmykov-Group.pdf','Guia-Nacionalidad-espanola-en-2-anos-Kalmykov-Group.pdf',[
 (2,315,328,'DB',13,'CCSE, casi todos tienen que hacerlo'),
 (2,769,779,'D',10.8,'marzo. El DELE no caduca, y el certificado del CCSE vale 4 años desde que apruebas.')],'Nacionalidad 2027')
fix(B+'Chuleta-CCSE-2027-Kalmykov-Group.pdf','Chuleta-CCSE-2027-Kalmykov-Group.pdf',[
 (1,515,525,'D',10.8,'manual nuevo. Cuando apruebas, el certificado del CCSE vale 4 años.')],'Chuleta CCSE 2027')
print('ok')

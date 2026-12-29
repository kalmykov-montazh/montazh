"""Сборка PDF-гайда Kalmykov Group из текста (стиль красной серии).

python3 kg_build.py <папка товара>/src  <выходной.pdf>  [--foot "Kalmykov Group · kalmykovgroup.com/es"]

В папке src: text.md (разметка ниже) и cover.png (обложка, первая страница целиком).
Разметка text.md:
  # Заголовок раздела (красный, 17)
  ## Подзаголовок (тёмный, 13)
  - пункт списка
  1. нумерованный пункт
  [qr] Подпись | маленький текст | https://адрес   (подряд идущие qr строятся по два в ряд)
  [table] Колонка1 | Колонка2 | ...   затем строки  [row] a | b | ...
  ячейка _ — пустая клетка, чтобы вписать ответ от руки
  [cols] 1,3,2   ширины колонок следующей таблицы (доли), необязательно
  [box] Заголовок рамки   затем абзацы, в конце [/box] (образец письма, пример)
  [img] файл.jpg | 60   картинка из src, ширина в процентах строки, по центру
  [need] 200   если на странице осталось меньше 200 точек, начать новую
  [pagebreak]
  остальное — абзацы (пустая строка между абзацами).
"""
import sys, os, re, argparse
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import Color, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, KeepTogether, CondPageBreak, Image, NextPageTemplate)
from reportlab.lib.styles import ParagraphStyle
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing

F = '/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('DejaVuSans', F + 'DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', F + 'DejaVuSans-Bold.ttf'))
pdfmetrics.registerFontFamily('DejaVuSans', normal='DejaVuSans', bold='DejaVuSans-Bold', italic='DejaVuSans', boldItalic='DejaVuSans-Bold')  # иначе **жирный** не виден
TXT = Color(0.1176, 0.1412, 0.1882); RED = Color(0.702, 0.0706, 0.1804)
GOLD = Color(0.949, 0.7176, 0.0196); GREY = Color(0.502, 0.502, 0.502)
BODY = ParagraphStyle('b', fontName='DejaVuSans', fontSize=10.8, leading=16, textColor=TXT, spaceAfter=7)
H1 = ParagraphStyle('h1', fontName='DejaVuSans-Bold', fontSize=17, leading=21, textColor=RED, spaceBefore=8, spaceAfter=9, keepWithNext=1)
H2 = ParagraphStyle('h2', fontName='DejaVuSans-Bold', fontSize=13, leading=17, textColor=TXT, spaceBefore=6, spaceAfter=7, keepWithNext=1)
BUL = ParagraphStyle('bl', parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=3, bulletFontName='DejaVuSans-Bold', bulletFontSize=10, bulletColor=RED)
NUM = ParagraphStyle('nm', parent=BUL, leftIndent=18, bulletFontSize=10.8)
SMALLB = ParagraphStyle('sb', fontName='DejaVuSans-Bold', fontSize=8.5, leading=11, textColor=TXT)
SMALL = ParagraphStyle('s', fontName='DejaVuSans', fontSize=8.5, leading=11, textColor=GREY)
CELL = ParagraphStyle('c', fontName='DejaVuSans', fontSize=9.5, leading=12.5, textColor=TXT)
CELLH = ParagraphStyle('ch', fontName='DejaVuSans-Bold', fontSize=9.5, leading=12.5, textColor=white)


def esc(s):
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)


def qr_cell(title, sub, url):
    w = QrCodeWidget(url); b = w.getBounds(); size = 70
    d = Drawing(size, size, transform=[size / (b[2] - b[0]), 0, 0, size / (b[3] - b[1]), 0, 0]); d.add(w)
    t = Table([[d, [Paragraph(esc(title), SMALLB), Paragraph(esc(sub), SMALL)]]], colWidths=[78, 155])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
    return t


def build(src, out, foot):
    W, H = A4; M = 62.7
    lines = open(os.path.join(src, 'text.md'), encoding='utf-8').read().split('\n')
    story = []
    cover = next((os.path.join(src, c) for c in ('cover.jpg', 'cover.png') if os.path.exists(os.path.join(src, c))), '')
    if cover:
        from PIL import Image as PI
        iw, ih = PI.open(cover).size; cw = W - 2 * 56.7
        story.extend([Image(cover, width=cw, height=cw * ih / iw), NextPageTemplate("body"), PageBreak()])
    qrs = []; table = None; cols = None; box = None

    def flush_qr():
        nonlocal qrs
        for i in range(0, len(qrs), 2):
            row = qrs[i:i + 2] + ([''] if len(qrs[i:i + 2]) == 1 else [])
            t = Table([row], colWidths=[(W - 2 * M) / 2] * 2)
            t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('BOTTOMPADDING', (0, 0), (-1, -1), 10)]))
            story.append(t)
        qrs = []

    def flush_table():
        nonlocal table, cols
        if table:
            n = len(table[0]); d = cols or [1] * n; cols = None
            cws = [(W - 2 * M) * x / sum(d) for x in d]
            data = [[Paragraph(esc(c), CELLH) for c in table[0]]] + [[Spacer(1, 17) if c == '_' else Paragraph(esc(c), CELL) for c in r] for r in table[1:]]
            t = Table(data, colWidths=cws, repeatRows=1)
            t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), RED), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                                   ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, Color(0.97, 0.95, 0.9)]),
                                   ('LINEBELOW', (0, 0), (-1, -1), 0.3, Color(0.85, 0.85, 0.85)),
                                   ('TOPPADDING', (0, 0), (-1, -1), 4), ('BOTTOMPADDING', (0, 0), (-1, -1), 4)]))
            if any('_' in r for r in table[1:]): t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.5, Color(0.6, 0.6, 0.6))]))
            story.extend([KeepTogether([t]) if len(data) <= 9 else t, Spacer(1, 9)])
        table = None

    for raw in lines:
        s = raw.strip()
        if not s.startswith('[qr]') and qrs: flush_qr()
        if not s.startswith('[row]') and not s.startswith('[table]') and table: flush_table()
        if not s: continue
        if s.startswith('[qr]'):
            qrs.append(qr_cell(*[x.strip() for x in s[4:].split('|')]))
        elif s.startswith('[table]'):
            table = [[x.strip() for x in s[7:].split('|')]]
        elif s.startswith('[row]'):
            table.append([x.strip() for x in s[5:].split('|')])
        elif s.startswith('[cols]'):
            cols = [float(x) for x in s[6:].split(',')]
        elif s.startswith('[box]'):
            box = len(story); story.extend([Paragraph(esc(s[5:].strip()), SMALLB), Spacer(1, 5)])
        elif s == '[/box]':
            inner = story[box:]; del story[box:]; box = None
            t = Table([[inner]], colWidths=[W - 2 * M])
            t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), Color(0.985, 0.965, 0.91)), ('LINEBEFORE', (0, 0), (0, -1), 3, GOLD),
                                   ('LEFTPADDING', (0, 0), (-1, -1), 14), ('RIGHTPADDING', (0, 0), (-1, -1), 12),
                                   ('TOPPADDING', (0, 0), (-1, -1), 8), ('BOTTOMPADDING', (0, 0), (-1, -1), 4)]))
            story.extend([KeepTogether([t]), Spacer(1, 9)])
        elif s.startswith('[img]'):
            fn, pc = [x.strip() for x in (s[5:] + '|60').split('|')[:2]]
            from PIL import Image as PI
            iw, ih = PI.open(os.path.join(src, fn)).size; wi = (W - 2 * M) * float(pc) / 100
            story.extend([Image(os.path.join(src, fn), width=wi, height=wi * ih / iw), Spacer(1, 9)])
        elif s.startswith('[need]'):
            story.append(CondPageBreak(float(s[6:])))
        elif s == '[pagebreak]':
            story.append(PageBreak())
        elif s.startswith('## '):
            story.append(Paragraph(esc(s[3:]), H2))
        elif s.startswith('# '):
            story.append(Paragraph(esc(s[2:]), H1))
        elif s.startswith('- '):
            story.append(Paragraph(esc(s[2:]), BUL, bulletText='•'))
        elif re.match(r'^\d+\. ', s):
            n, txt = s.split('. ', 1)
            story.append(Paragraph(esc(txt), NUM, bulletText=f'{n}.'))
        else:
            if story and isinstance(story[-1], Paragraph) and story[-1].style.name in ('bl', 'nm'):
                story.append(Spacer(1, 5))
            story.append(Paragraph(esc(s), BODY))
    flush_qr(); flush_table()

    def body_page(c, doc):
        c.saveState(); c.setFillColor(GOLD); c.rect(0, H - 17, W, 17, stroke=0, fill=1)
        c.setFont('DejaVuSans', 8.5); c.setFillColor(GREY)
        c.drawString(56.7, 26, foot); c.drawRightString(W - 56.7, 26, str(doc.page)); c.restoreState()

    doc = BaseDocTemplate(out, pagesize=A4, title=os.path.basename(out)[:-4], author='Kalmykov Group')
    full = Frame(56.7, 0, W - 2 * 56.7, H - 57, 0, 0, 0, 0, id='full')
    body = Frame(M, 55, W - 2 * M, H - 55 - 52, 0, 0, 0, 0, id='body')
    tpls = [PageTemplate('body', [body], onPage=body_page)]
    if cover: tpls.insert(0, PageTemplate('cover', [full]))
    doc.addPageTemplates(tpls)
    doc.build(story)


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('out')
    a.add_argument('--foot', default='Kalmykov Group · kalmykovgroup.com/es')
    o = a.parse_args(); build(o.src, o.out, o.foot)
    print('ok', o.out)

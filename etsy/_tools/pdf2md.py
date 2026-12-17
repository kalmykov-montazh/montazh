"""Достаёт из PDF красной серии (ReportLab, DejaVu) текст в разметке для kg_build.py.
# H1 (жирный 17), ## H2 (жирный 13), - пункт, 1. нумерованный, обычный текст = абзац.
Обложка (картинка на 1 стр.) сохраняется рядом как cover.jpg."""
import sys, pdfplumber, pymupdf, re, os
src, out = sys.argv[1], sys.argv[2]
d = pymupdf.open(src)
img = d[0].get_images()
if img:
    pix = pymupdf.Pixmap(d, img[0][0]); 
    if pix.n > 3: pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    pix.save(os.path.join(os.path.dirname(out), 'cover.png'))
L = []
with pdfplumber.open(src) as p:
    for pg in p.pages[1:]:
        for l in pg.extract_text_lines():
            c = l['chars'][0]; f = c['fontname']; s = round(c['size'], 1); t = l['text'].strip()
            if s < 9 or l['top'] < 20: continue  # футер/верх
            L.append((f, s, round(l['x0'], 1), l['top'], l['bottom'], t, pg.page_number))
md = []; cur = None; prev_bottom = None; prev_page = None
def flush():
    global cur
    if cur: md.append(cur)
    cur = None
for f, s, x, top, bot, t, pn in L:
    gap = (top - prev_bottom) if (prev_bottom is not None and pn == prev_page) else 99
    prev_bottom, prev_page = bot, pn
    if 'Bold' in f and s >= 16: flush(); md.append('# ' + t); continue
    if 'Bold' in f and s >= 12.5: flush(); md.append('## ' + t); continue
    if t.startswith('•'):
        flush(); cur = '- ' + t[1:].strip(); continue
    m = re.match(r'^(\d+)\.\s+(.*)', t)
    if m and 'Bold' in f and s <= 10.5:
        flush(); cur = f'{m.group(1)}. ' + m.group(2); continue
    if cur and (cur.startswith('- ') or re.match(r'^\d+\. ', cur)) and x > 66 and gap < 8:
        cur += ' ' + t; continue
    if cur and not cur.startswith(('- ',)) and not re.match(r'^\d+\. ', cur) and gap < 8:
        cur += ' ' + t; continue
    flush(); cur = t
flush()
open(out, 'w').write('\n\n'.join(md) + '\n')
print(out, len(md))

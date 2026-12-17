"""Точечная замена текста в готовом PDF (для гайдов, у которых нет исходника-скрипта).
Ищет точную фразу на странице, стирает её (фон и рисунки не трогает) и пишет новую тем же шрифтом,
размером и цветом. Шрифты: DejaVuSans / DejaVuSans-Bold (как в наших гайдах).

from pdf_sub import sub_all
sub_all('in.pdf', 'out.pdf', [(подсказка_страницы или None, 'старый текст', 'новый текст', номер_совпадения=0), ...])
"""
import pymupdf

F = '/usr/share/fonts/truetype/dejavu/'


def _span_at(page, rect):
    rect = pymupdf.Rect(rect.x0, rect.y0 + 2, rect.x1, rect.y1 - 2)  # не цеплять соседнюю строку
    best = None
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                r = pymupdf.Rect(s['bbox'])
                if r.intersects(rect) and s['text'].strip():
                    if best is None or r.x0 <= best['bbox'][0]:
                        best = s
    return best


def sub_all(src, dst, edits):
    doc = pymupdf.open(src)
    todo = []
    for hint, old, new, *rest in edits:
        k = rest[0] if rest else 0
        found = False
        for page in doc:
            if hint and hint not in page.get_text():
                continue
            rs = page.search_for(old)
            if len(rs) > k:
                r = rs[k]; s = _span_at(page, r)
                todo.append((page.number, r, s, new)); found = True
                break
        if not found:
            raise SystemExit(f'НЕ НАЙДЕНО: {old!r}')
    for pn, r, s, new in todo:
        page = doc[pn]
        page.add_redact_annot(r, fill=None)
    for pn in sorted({t[0] for t in todo}):
        doc[pn].apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE, text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    for pn, r, s, new in todo:
        page = doc[pn]
        bold = 'Bold' in s['font']
        fname = 'djb' if bold else 'dj'
        page.insert_font(fontname=fname, fontfile=F + ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'))
        c = s['color']; col = ((c >> 16) & 255) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255
        page.insert_text((r.x0, s['origin'][1]), new, fontname=fname, fontsize=s['size'], color=col)
    doc.save(dst, garbage=3, deflate=True)
    return len(todo)

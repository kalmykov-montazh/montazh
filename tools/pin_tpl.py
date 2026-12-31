# 18.12.2026: три шаблона пинов по образцам ChatGPT (чат «Стратегия Pinterest»), фото всегда настоящие:
#   route()     — маршрут: фото сверху, тёмно-синий низ, золотые «Day 1…»
#   checklist() — светлый чек-лист с галочками и золотой кнопкой
#   answer()    — ответ на вопрос: цветная шапка с заголовком, фото, тёмный низ с подсказкой
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
FONT = str(Path(__file__).resolve().parent.parent / 'fonts' / 'manrope-var.ttf')
W, H, M = 1000, 1500, 66
NAVY, GOLD, LIGHT, LINE, GREY, WARM, WHITE = '#101F3B', '#D6B15C', '#F3F5F8', '#D8DDE5', '#43516B', '#E9A36F', '#FFFFFF'
SITE = 'kalmykovgroup.com'

def font(size, w=700):
    f = ImageFont.truetype(FONT, size); f.set_variation_by_axes([w]); return f

def wrap_raw(d, text, f, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def wrap(d, text, f, width):
    lines = best = wrap_raw(d, text, f, width)
    for k in range(1, 12):                  # ровняем строки, чтобы в конце не висело одно слово
        if len(lines) < 2 or len(best[-1].split()) > 1: break
        n = wrap_raw(d, text, f, width * (1 - .04 * k))
        if len(n) != len(lines): break
        best = n
    return best

def fit(d, text, size, small, width, maxl):
    while True:
        f = font(size); ls = wrap(d, text, f, width)
        if (len(ls) <= maxl and max(d.textlength(l, font=f) for l in ls) <= width) or size <= small: return f, ls, size
        size -= 4

def photo(im, src, box, center=(.5, .4)):
    x, y, w, h = box
    im.paste(ImageOps.fit(ImageOps.exif_transpose(Image.open(src)).convert('RGB'), (w, h), Image.LANCZOS, centering=center), (x, y))

def site(d, y, fill):
    f = font(34); d.text(((W - d.textlength(SITE, font=f)) / 2, y), SITE, font=f, fill=fill)

def route(src, t1, t2, sub, rows, center=(.5, .4)):
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    rows = rows[:4]; rh = 92 if len(rows) < 4 else 84
    f1, l1, s1 = fit(d, t1, 118, 70, W - 2 * M, 1); f2, l2, s2 = fit(d, t2, 106, 60, W - 2 * M, 1)
    low = 40 + s1 + 18 + s2 + 22 + 74 + rh * len(rows) + 108
    ph = H - low; photo(im, src, (0, 0, W, ph), center)
    d.rectangle([M, ph + 34, M + 84, ph + 41], fill=GOLD)
    y = ph + 44; d.text((M, y), l1[0], font=f1, fill=WHITE); y += s1 + 6
    d.text((M, y), l2[0], font=f2, fill=GOLD); y += s2 + 28
    fs, ls, _ = fit(d, sub, 48, 32, W - 2 * M, 1); fs.set_variation_by_axes([400]); d.text((M, y), ls[0], font=fs, fill=WHITE); y += 74
    fb = font(50); wl = max(d.textlength(a, font=fb) for a, _ in rows) + 40
    for a, b in rows:
        d.line([M, y, W - M, y], fill=GREY, width=2)
        d.text((M, y + (rh - 66) // 2), a, font=fb, fill=GOLD)
        fr, lr, sr = fit(d, b, 50, 34, W - 2 * M - wl, 1); d.text((M + wl, y + (rh - 66) // 2 + (50 - sr) // 2), lr[0], font=fr, fill=WHITE)
        y += rh
    d.line([M, y, W - M, y], fill=GREY, width=2); site(d, y + 28, WHITE)
    return im

def checklist(src, title, items, button, center=(.5, .4)):
    im = Image.new('RGB', (W, H), LIGHT); d = ImageDraw.Draw(im)
    photo(im, src, (0, 0, W, 350), center); d.rectangle([0, 350, W, 358], fill=GOLD)
    f, ls, s = fit(d, title, 92, 60, W - 2 * M, 2)
    y = 392
    for l in ls: d.text((M, y), l, font=f, fill=NAVY); y += int(s * 1.14)
    y += 34; items = items[:5]; rh = min(112, (1228 - y) // len(items)); fi = font(50)
    for i, t in enumerate(items):
        if i: d.line([M, y, W - M, y], fill=LINE, width=3)
        cy = y + rh // 2; d.rounded_rectangle([M, cy - 29, M + 58, cy + 29], 12, fill=NAVY)
        d.line([M + 14, cy + 1, M + 25, cy + 13, M + 45, cy - 12], fill=GOLD, width=7, joint='curve')
        fr, lr, sr = fit(d, t, 50, 34, W - 2 * M - 92, 1); d.text((M + 92, cy - int(sr * .68)), lr[0], font=fr, fill=NAVY); y += rh
    d.rounded_rectangle([64, 1256, W - 64, 1386], 14, fill=GOLD)
    fb, lb, sb = fit(d, button, 55, 36, W - 220, 1)
    d.text(((W - d.textlength(lb[0], font=fb)) / 2, 1321 - int(sb * .68)), lb[0], font=fb, fill=NAVY); site(d, 1416, NAVY)
    return im

def answer(src, title, sub, badge='', color=WARM, center=(.5, .4)):
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    f, ls, s = fit(d, title, 92, 58, W - 2 * M, 3)
    lh = int(s * 1.16); top = 50 + lh * len(ls) + (104 if badge else 0) + 44
    fs, sl, ss = fit(d, sub, 56, 40, W - 2 * M, 2)
    low = 56 + int(ss * 1.22) * len(sl) + 120
    d.rectangle([0, 0, W, top], fill=color); y = 46
    for l in ls: d.text((M, y), l, font=f, fill=NAVY); y += lh
    if badge:
        fb = font(41); w = d.textlength(badge, font=fb); y += 22
        d.rounded_rectangle([M - 2, y, M + w + 90, y + 76], 12, fill=NAVY); d.text((M + 44, y + 9), badge, font=fb, fill=WHITE)
    photo(im, src, (0, top, W, H - top - low), center)
    y = H - low; d.rectangle([M, y + 28, M + 78, y + 35], fill=color); y += 46
    for l in sl: d.text((M, y), l, font=fs, fill=WHITE); y += int(ss * 1.22)
    d.line([M, y + 18, W - M, y + 18], fill=GREY, width=2); site(d, y + 42, WHITE)
    return im

# 31.12.2026 (Евгений «запускаем» 18:13): ещё три вида. Они же лучшие по обходу Pinterest: план по дням, фото во весь пин, цены списком
def plan(src, title, sub, days, center=(.5, .5)):
    """days = [('Day 1', 'Old town', 'Mercado Central, La Lonja, …'), …] до 5 блоков"""
    im = Image.new('RGB', (W, H), LIGHT); d = ImageDraw.Draw(im)
    days = days[:5]; ph = 470 if len(days) < 4 else 330
    photo(im, src, (0, 0, W, ph), center)
    f, ls, s = fit(d, title, 86, 56, W - 2 * M, 2); fs, sl, ss = fit(d, sub, 40, 30, W - 2 * M, 1)
    low = ph + 40 + int(s * 1.14) * len(ls) + ss + 44
    d.rectangle([0, ph, W, low], fill=NAVY); y = ph + 26
    for l in ls: d.text((M, y), l, font=f, fill=WHITE); y += int(s * 1.14)
    d.text((M, y + 8), sl[0], font=fs, fill=GOLD)
    y = low; bh = (H - 88 - y) // len(days)
    for i, (a, b, c) in enumerate(days):
        if i: d.line([M, y, W - M, y], fill=LINE, width=3)
        size = 40
        while True:
            ft = font(size, 500); tl = wrap(d, c, ft, W - 2 * M)
            if 74 + len(tl) * int(size * 1.3) <= bh - 26 or size <= 26: break
            size -= 1
        block = 74 + len(tl) * int(size * 1.3); yy = y + (bh - block) // 2 - 2
        fb = font(34); w = d.textlength(a, font=fb)
        d.rounded_rectangle([M, yy + 4, M + w + 36, yy + 58], 12, fill=GOLD); d.text((M + 18, yy + 7), a, font=fb, fill=NAVY)
        fr, lr, sr = fit(d, b, 46, 32, W - 2 * M - w - 62, 1); d.text((M + w + 62, yy + 2 + (46 - sr) // 2), lr[0], font=fr, fill=NAVY)
        yy += 74
        for l in tl: d.text((M, yy), l, font=ft, fill=GREY); yy += int(size * 1.3)
        y += bh
    d.rectangle([0, H - 88, W, H], fill=NAVY); site(d, H - 68, WHITE)
    return im

def big(src, title, kicker='', center=(.5, .5)):
    """Фото во весь пин, внизу 1–3 крупные строки"""
    im = Image.new('RGB', (W, H), NAVY); photo(im, src, (0, 0, W, H), center); d = ImageDraw.Draw(im)
    f, ls, s = fit(d, title, 112, 68, W - 2 * M, 3); lh = int(s * 1.12)
    top = H - 120 - lh * len(ls) - (70 if kicker else 0)
    m = Image.new('L', (1, H), 0); a0 = max(0, top - 330)
    for y in range(a0, H): m.putpixel((0, y), min(225, int(235 * ((y - a0) / max(1, top - a0)) ** 1.25)))
    im = Image.composite(Image.new('RGB', (W, H), NAVY), im, m.resize((W, H))); d = ImageDraw.Draw(im); y = top
    if kicker:
        fk, kl, _ = fit(d, kicker, 46, 32, W - 2 * M, 1); d.text((M, y), kl[0], font=fk, fill=GOLD); y += 70
    for l in ls: d.text((M, y), l, font=f, fill=WHITE); y += lh
    d.text((M, H - 78), SITE, font=font(34), fill=WHITE)
    return im

def prices(src, title, rows, total=None, note='', center=(.5, .5)):
    """rows = [('Milk, 1 litre', '€0.83'), …] до 8 строк, total = ('Whole basket', '€25.98')"""
    im = Image.new('RGB', (W, H), LIGHT); d = ImageDraw.Draw(im); rows = rows[:8]
    f, ls, s = fit(d, title, 82, 54, W - 2 * M, 2)
    ph = min(720, max(380, H - 88 - 64 - (118 if total else 0) - 104 * len(rows) - int(s * 1.14) * len(ls) - 58))   # мало строк — больше фото
    photo(im, src, (0, 0, W, ph), center); d.rectangle([0, ph, W, ph + 8], fill=GOLD); y = ph + 32
    for l in ls: d.text((M, y), l, font=f, fill=NAVY); y += int(s * 1.14)
    y += 18; end = H - 88 - (56 if note else 14) - (118 if total else 0); rh = min(106, (end - y) // len(rows))
    for i, (a, b) in enumerate(rows):
        if i: d.line([M, y, W - M, y], fill=LINE, width=3)
        fb = font(46, 800); w = d.textlength(b, font=fb); cy = y + rh // 2
        fr, lr, sr = fit(d, a, 44, 30, W - 2 * M - w - 30, 1); fr.set_variation_by_axes([600])
        d.text((M, cy - int(sr * .68)), lr[0], font=fr, fill=NAVY); d.text((W - M - w, cy - 31), b, font=fb, fill=NAVY); y += rh
    if total:
        y += 10; d.rounded_rectangle([M - 20, y, W - M + 20, y + 98], 14, fill=GOLD); ft = font(50); w = d.textlength(total[1], font=ft)
        d.text((M + 6, y + 15), total[0], font=ft, fill=NAVY); d.text((W - M - 6 - w, y + 15), total[1], font=ft, fill=NAVY)
    if note:
        fn, nl, _ = fit(d, note, 30, 24, W - 2 * M, 1); fn.set_variation_by_axes([500]); d.text((M, H - 88 - 48), nl[0], font=fn, fill=GREY)
    d.rectangle([0, H - 88, W, H], fill=NAVY); site(d, H - 68, WHITE)
    return im

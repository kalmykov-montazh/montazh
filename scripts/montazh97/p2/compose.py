# Склейка нового формата (17.12.2026): хук из картинок GPT на весь экран, тело с лицом,
# вставки по теме, один стиль субтитров, окошко сайта в песочном стиле, концовка с логотипом KG.
import json, subprocess, sys, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
CFG = json.load(open(sys.argv[1]))
FONT9 = "/home/claude/repo/fonts/montserrat-900.ttf"
FONT8 = "/home/claude/repo/fonts/montserrat-800.ttf"
GOLD = (214, 177, 92)
NAVY = (20, 38, 63)
SAND1, SAND2 = (251, 247, 239), (243, 234, 216)

def font(p, s): return ImageFont.truetype(p, s)

def cover(img, w=W, h=H):
    ih, iw = img.shape[:2]; s = max(w / iw, h / ih) * 1.08
    return cv2.resize(img, (int(iw * s) + 2, int(ih * s) + 2), interpolation=cv2.INTER_AREA)

def kenburns(big, p, dx=0.0):
    # p 0..1: масштаб 1.00 -> 1.07 от уже увеличенного кадра, лёгкий сдвиг
    bh, bw = big.shape[:2]
    z = 1.0 + 0.07 * p
    cw = bw / z; ch = cw * H / W
    if ch > bh: ch = bh; cw = ch * W / H
    cx = bw / 2 + dx * (bw - cw) / 2 * (p - 0.5) * 2
    cy = bh / 2
    x0 = int(max(0, min(bw - cw, cx - cw / 2))); y0 = int(max(0, min(bh - ch, cy - ch / 2)))
    crop = big[y0:y0 + int(ch), x0:x0 + int(cw)]
    return cv2.resize(crop, (W, H), interpolation=cv2.INTER_LINEAR)

def rgba_from_pil(im):
    a = np.array(im)  # RGBA
    bgr = a[:, :, [2, 1, 0]].astype(np.float32); al = a[:, :, 3:4].astype(np.float32) / 255.0
    return bgr, al

def blit(frame, layer, x, y, alpha_mul=1.0):
    bgr, al = layer
    h, w = al.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    sb = bgr[y0 - y:y1 - y, x0 - x:x1 - x]; sa = al[y0 - y:y1 - y, x0 - x:x1 - x] * alpha_mul
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (roi * (1 - sa) + sb * sa).astype(np.uint8)

def text_layer(lines, pad=30):
    # lines: [(text_parts=[(str,color)], font, stroke)] -> RGBA PIL, centered lines
    tmp = Image.new("RGBA", (10, 10)); d = ImageDraw.Draw(tmp)
    sizes = []
    for parts, f, st, sh in lines:
        wsum = sum(d.textlength(t, font=f) for t, c in parts); asc, desc = f.getmetrics()
        sizes.append((wsum, asc + desc))
    w = int(max(s[0] for s in sizes)) + pad * 2; h = int(sum(s[1] for s in sizes) * 1.05) + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ds = ImageDraw.Draw(shadow); d = ImageDraw.Draw(im)
    y = pad
    for (parts, f, st, sh), (lw, lh) in zip(lines, sizes):
        x = (w - lw) / 2
        for t, c in parts:
            if sh: ds.text((x + 4, y + 6), t, font=f, fill=(0, 0, 0, 170))
            d.text((x, y), t, font=f, fill=c + (255,), stroke_width=st, stroke_fill=(10, 10, 12, 255))
            x += d.textlength(t, font=f)
        y += int(lh * 1.05)
    if any(l[3] for l in lines):
        shadow = shadow.filter(ImageFilter.GaussianBlur(8)); shadow.alpha_composite(im); im = shadow
    return im

KEY = set(CFG.get("key", []))
def sub_chunks(words):
    ch = []; cur = []
    for x in words:
        cur.append(x)
        txt = " ".join(c["w"] for c in cur)
        if len(cur) >= 3 or len(txt) > 15 or re.search(r"[.,?!]$", x["w"]):
            ch.append(cur); cur = []
    if cur: ch.append(cur)
    out = []
    for i, c in enumerate(ch):
        s = c[0]["s"]; e = ch[i + 1][0]["s"] if i + 1 < len(ch) and ch[i + 1][0]["s"] - c[-1]["e"] < 0.6 else c[-1]["e"] + 0.15
        out.append((s, e, c))
    return out

F_SUB = font(FONT9, 74)
def sub_layer(c):
    parts = []
    global F_SUB
    for i, x in enumerate(c):
        w = x["w"].strip(".,?!«»").replace("ё", "ё")
        col = GOLD if w.lower() in KEY or re.match(r"^\d", w) else (255, 255, 255)
        parts.append((w.upper() + (" " if i < len(c) - 1 else ""), col))
    sz = 74
    while True:
        f = font(FONT9, sz); im = text_layer([(parts, f, 7, True)], pad=24)
        if im.width <= 1010 or sz <= 50: break
        sz -= 4
    return rgba_from_pil(im)

def sand_bg():
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(SAND1[::-1], np.float32); b = np.array(SAND2[::-1], np.float32)
    bg = (a * (1 - y) + b * y) * np.ones((1, W, 1), np.float32)
    # мягкое золотое свечение сверху
    yy, xx = np.mgrid[0:H, 0:W]; g = np.exp(-(((xx - W / 2) / 700) ** 2 + ((yy - 520) / 520) ** 2))[:, :, None]
    bg = bg * (1 - 0.18 * g) + np.array([150, 205, 235], np.float32) * 0.18 * g
    return bg.clip(0, 255).astype(np.uint8)

def load_img(p):
    im = cv2.imread(p); return cover(im)

def main():
    words = json.load(open(CFG["words"]))
    import subs_mix
    PHT = subs_mix.timed(words, KEY)
    MIXY = [1420, 1380, 1460, 1400]
    lay_cache = {}
    sub_cache = {}
    imgs = {k: load_img(v) for k, v in CFG["images"].items()}
    logo = Image.open(CFG["logo"]).convert("RGBA")
    logo_s = rgba_from_pil(logo.resize((96, 96), Image.LANCZOS))
    T_BODY0, T_END0, T_TOTAL = CFG["body_start"], CFG["end_start"], CFG["total"]
    # хук: заголовок
    tsz = 104
    while True:
        hl = text_layer([([(CFG["hook_title"][0], (255, 255, 255)), (CFG["hook_title"][1], GOLD)], font(FONT9, tsz), 0, True)]
                        + [([(ln, (255, 255, 255))], font(FONT8, 50), 0, True) for ln in CFG["hook_sub"]], pad=30)
        if hl.width <= W - 30 or tsz <= 60: break
        tsz -= 4
    hook_title = rgba_from_pil(hl)
    # градиенты затемнения
    grad = np.zeros((H, W, 1), np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    grad_top = np.clip(1 - yy / 0.36, 0, 1) * 0.55
    grad_bot = np.clip((yy - 0.6) / 0.4, 0, 1) * 0.6
    gmul = (1 - np.maximum(grad_top, grad_bot)).astype(np.float32)
    # окошко сайта
    S = CFG["sait"]
    card = Image.new("RGBA", (940, 250), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
    dc.rounded_rectangle((6, 10, 934, 244), 36, fill=(0, 0, 0, 70)); card = card.filter(ImageFilter.GaussianBlur(6)); dc = ImageDraw.Draw(card)
    dc.rounded_rectangle((0, 0, 928, 232), 34, fill=SAND1 + (250,), outline=GOLD + (255,), width=4)
    card.alpha_composite(logo.resize((150, 150), Image.LANCZOS), (34, 41))
    f1 = font(FONT9, 46); f2 = font(FONT8, 27)
    while max(dc.textlength(ln, font=f1) for ln in S["lines"]) > 690 and f1.size > 30: f1 = font(FONT9, f1.size - 2)
    yy0 = 46
    for ln in S["lines"]:
        dc.text((210, yy0), ln, font=f1, fill=NAVY + (255,)); yy0 += 56
    dc.text((210, yy0 + 8), S["small"], font=f2, fill=(150, 112, 40, 255))
    if S.get("img"):
        pim = Image.open(S["img"]).convert("RGBA"); al = np.array(pim)[:, :, 3]
        pim = pim.crop(Image.fromarray((al > 30).astype(np.uint8) * 255).getbbox())
        pw = 960; ph = int(pim.height * pw / pim.width); pim = pim.resize((pw, ph), Image.LANCZOS)
        row = np.array(pim.convert("RGB"))[ph // 2].astype(int).sum(1) > 300
        xs = np.where(row[25:pw // 3])[0] + 25
        runs = np.split(xs, np.where(np.diff(xs) > 3)[0] + 1)
        l = runs[0][0] if len(runs) else int(pw * 0.03); r = next((rr[0] for rr in runs[1:] if rr[0] - l > ph * 0.4), int(l + ph * 0.8))
        d = int((r - l) * 0.80); cx = (l + r) // 2
        lg = logo.resize((d, d), Image.LANCZOS); m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255)
        lg.putalpha(Image.fromarray(np.minimum(np.array(lg.split()[3]), np.array(m))))
        pim.alpha_composite(lg, (cx - d // 2, ph // 2 - d // 2))
        card = pim
    sait_l = rgba_from_pil(card)
    # концовка
    endbg = cv2.resize(cv2.imread(CFG["end_bg"]), (W, H)) if CFG.get("end_bg") else sand_bg()
    E = Image.new("RGBA", (W, H), (0, 0, 0, 0)); de = ImageDraw.Draw(E)
    big = logo.resize((280, 280), Image.LANCZOS); E.alpha_composite(big, ((W - 280) // 2, 380))
    def ctext(y, t, f, col):
        while de.textlength(t, font=f) > W - 80 and f.size > 30: f = font(f.path, f.size - 2)
        w = de.textlength(t, font=f); de.text(((W - w) / 2, y), t, font=f, fill=col + (255,))
    ctext(720, CFG["end"][0], font(FONT8, 50), (90, 84, 72))
    yy1 = 810
    for ln in CFG["end"][1]:
        ctext(yy1, ln, font(FONT9, 66), NAVY); yy1 += 84
    f_site = font(FONT9, 66); sw = de.textlength("kalmykovgroup.com", font=f_site)
    de.rounded_rectangle(((W - sw) / 2 - 44, yy1 + 50, (W + sw) / 2 + 44, yy1 + 160), 55, fill=GOLD + (255,))
    ctext(yy1 + 66, "kalmykovgroup.com", f_site, NAVY)
    ctext(yy1 + 200, CFG["end"][2], font(FONT8, 44), (110, 104, 92))
    end_l = rgba_from_pil(E)

    body = subprocess.Popen(["ffmpeg", "-v", "error", "-i", CFG["body"], "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", CFG["audio"], "-filter_complex", f"[1:a]apad=whole_dur={T_TOTAL}[a]", "-map", "0:v", "-map", "[a]",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-x264-params", "aq-mode=3", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-t", str(T_TOTAL), "-movflags", "+faststart", CFG["out"]], stdin=subprocess.PIPE)
    last_body = None
    nfr = int(round(T_TOTAL * FPS))
    def broll_at(t, lst):
        for (a, b, k) in lst:
            if a - 0.25 <= t <= b + 0.25:
                al = min(1, (t - (a - 0.25)) / 0.25, ((b + 0.25) - t) / 0.25)
                return k, max(0, min(1, al)), (t - a + 0.25) / (b - a + 0.5)
        return None
    for fi in range(nfr):
        t = fi / FPS
        if T_BODY0 - 0.0001 <= t < T_END0 + 0.4:
            if t < T_END0 + 0.4 and (last_body is None or t >= T_BODY0):
                raw = body.stdout.read(W * H * 3)
                if raw and len(raw) == W * H * 3: last_body = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        if t < T_BODY0:
            # хук: картинки на весь экран
            fr = None
            for (a, b, k) in CFG["hook_imgs"]:
                if a <= t < b + 0.25:
                    p = (t - a) / (b - a + 0.25)
                    im = kenburns(imgs[k], min(1, p), dx=0.6)
                    if fr is None: fr = im
                    else:
                        al = min(1, (t - a) / 0.25); fr = cv2.addWeighted(fr, 1 - al, im, al, 0)
            fr = (fr.astype(np.float32) * gmul).astype(np.uint8)
            a_in = min(1, t / 0.35)
            blit(fr, hook_title, (W - hook_title[1].shape[1]) // 2, int(170 + 40 * (1 - a_in)), a_in)
        else:
            fr = last_body.copy() if last_body is not None else np.zeros((H, W, 3), np.uint8)
            if t < T_BODY0 + 0.2 and fi > 0:
                pass
            br = broll_at(t, CFG["broll"])
            if br:
                k, al, p = br
                im = kenburns(imgs[k], max(0, min(1, p)), dx=-0.5)
                im = (im.astype(np.float32) * (1 - grad_bot * 0.8)).astype(np.uint8)
                fr = cv2.addWeighted(fr, 1 - al, im, al, 0)
        # окошко сайта
        sa, sb = S["t"], S["t"] + S["dur"]
        in_sait = sa <= t <= sb
        if in_sait:
            al = min(1, (t - sa) / 0.3, (sb - t) / 0.3)
            blit(fr, sait_l, (W - sait_l[1].shape[1]) // 2, int(150 - 60 * (1 - al)), al)
        # логотип
        if t < T_END0 and not in_sait:
            blit(fr, logo_s, W - 96 - 44, 70)
        # субтитры «микс», как в основном монтаже
        if t < T_END0:
            for i, (s0, e0, ph) in enumerate(PHT):
                if s0 <= t < e0:
                    cur = max([k for k, w in enumerate(ph) if w['s'] <= t] or [0])
                    k2 = (id(ph[0]), cur)
                    if k2 not in lay_cache: lay_cache[k2] = rgba_from_pil(subs_mix.sub_mix(ph, i, cur, KEY))
                    L = lay_cache[k2]
                    blit(fr, L, (W - L[1].shape[1]) // 2, MIXY[i % 4] - L[1].shape[0] // 2)
                    break
        # концовка
        if t >= T_END0:
            al = min(1, (t - T_END0) / 0.3)
            ef = endbg.copy(); bgr, alp = end_l
            ef = (ef.astype(np.float32) * (1 - alp) + bgr * alp).astype(np.uint8)
            if al < 1:
                sc = 0.96 + 0.04 * al
                M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, sc); ef2 = cv2.warpAffine(ef, M, (W, H), borderValue=SAND1[::-1])
                fr = cv2.addWeighted(fr, 1 - al, ef2, al, 0)
            else:
                fr = ef
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait(); body.kill()
    print("ok", CFG["out"])

main()

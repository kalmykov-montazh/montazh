#!/usr/bin/env python3
# Канал «Испания: экономика и цены | Kalmykov Group» (t.me/ispaniya_ekonomika), решение Евгения 28.11.2026.
# Задача Claude «Экономика Испании: посты в канал» кладёт посты в ekonomika/vhod/*.txt (формат — ekonomika/README.md).
# Этот скрипт (его запускает .github/workflows/ekonomika.yml):
#   - новые файлы из ekonomika/vhod → очередь sait/ekonomika/_data.json
#   - к каждому посту своё фото из «Брокер/Посты/Фото» (скачано в папку из аргумента), обрезка 16:9 → sait/ekonomika/img/<slug>.jpg
# Публикует в канал по одному посту с перерывом sait/functions/tg/econ-sync.js (вызов из novosti-sait.yml каждые 20 минут).
import json, re, sys, random, datetime, zoneinfo, subprocess
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
VHOD = ROOT / 'ekonomika' / 'vhod'
OUT = ROOT / 'sait' / 'ekonomika'
DATA = OUT / '_data.json'
USED = OUT / '_foto_used.json'
TZ = zoneinfo.ZoneInfo('Europe/Madrid')
TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',
  ['a','b','v','g','d','e','e','zh','z','i','y','k','l','m','n','o','p','r','s','t','u','f','h','ts','ch','sh','sch','','y','','e','yu','ya']))


def slugify(s):
    s = ''.join(TR.get(c, c) for c in s.lower())
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s[:60].strip('-') or 'post'


def parse(text):
    lines = text.replace('\r\n', '\n').replace('﻿', '').split('\n')
    meta, i = {}, 0
    while i < len(lines) and (lines[i].startswith('@') or not lines[i].strip()):
        if lines[i].startswith('@') and ':' in lines[i]:
            k, v = lines[i][1:].split(':', 1)
            meta[k.strip().lower()] = v.strip()
        i += 1
    body = [l.rstrip() for l in lines[i:]]
    title = body[0].strip() if body else ''
    paras, cur = [], []
    for l in body[1:]:
        if l.strip():
            cur.append(l.strip())
        elif cur:
            paras.append(' '.join(cur)); cur = []
    if cur:
        paras.append(' '.join(cur))
    return meta, title, paras


REMOTE = 'montazh:Брокер/Посты/Фото/'


def pick_photo(listing, used):
    """listing — файл со списком (rclone lsf) «Фото» и «Фото/использованные»; берём фото, которого ещё не было в канале"""
    names = [l.strip() for l in Path(listing).read_text('utf-8').splitlines()
             if l.strip().lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]
    fresh = [n for n in names if n.split('/')[-1] not in used]
    pool = fresh or names
    if not pool:
        return None
    rel = random.choice(pool)
    tmp = Path('/tmp/ek_src' + Path(rel).suffix.lower())
    subprocess.run(['rclone', 'copyto', REMOTE + rel, str(tmp)], check=True, timeout=180)
    return rel, tmp


def wide(src, dst):
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    w, h = im.size
    if w / h > 16 / 9:
        nw = int(h * 16 / 9); l = (w - nw) // 2; im = im.crop((l, 0, l + nw, h))
    else:
        nh = int(w * 9 / 16); t = (h - nh) // 2; im = im.crop((0, t, w, t + nh))
    im = im.resize((1280, 720), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, 'JPEG', quality=86)


def main():
    foto_dir = sys.argv[1] if len(sys.argv) > 1 else ''  # файл со списком фото
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads(DATA.read_text('utf-8')) if DATA.exists() else []
    used = json.loads(USED.read_text('utf-8')) if USED.exists() else []
    have = {it['file'] for it in data}
    now = datetime.datetime.now(TZ)
    added = []
    for f in sorted(VHOD.glob('*.txt')):
        if f.name in have:
            continue
        meta, title, paras = parse(f.read_text('utf-8'))
        if not title or not paras:
            print(f'::warning::пустой пост {f.name}'); continue
        slug = now.strftime('%Y%m%d') + '-' + slugify(title)
        if any(it['slug'] == slug for it in data):
            slug += '-' + now.strftime('%H%M')
        img = ''
        ph = None
        try:
            got = pick_photo(foto_dir, used) if foto_dir else None
            if got:
                ph = got[0].split('/')[-1]
                wide(got[1], OUT / 'img' / f'{slug}.jpg')
                img = f'ekonomika/img/{slug}.jpg'
                used.append(ph)
        except Exception as e:
            print(f'::warning::фото: {e}')
        data.append({
            'file': f.name, 'slug': slug, 'title': title, 'paras': paras,
            'emo': meta.get('значок', '💶'),
            'srochno': meta.get('срочно', '').lower() in ('да', 'yes', '1'),
            'news': meta.get('в_новости', '').lower() in ('да', 'yes', '1'),
            'teaser': meta.get('тизер', ''),
            'ad': meta.get('реклама', ''),
            'img': img, 'photo': ph or '',
            'added': now.isoformat(timespec='minutes'),
        })
        added.append(f'{f.name} → {slug} (фото: {ph or "нет"})')
    data = data[-200:]
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1), 'utf-8')
    USED.write_text(json.dumps(used[-400:], ensure_ascii=False, indent=0), 'utf-8')
    for a in added:
        print(f'::notice::в очереди: {a}')
    if not added:
        print('::notice::новых постов нет')


if __name__ == '__main__':
    main()

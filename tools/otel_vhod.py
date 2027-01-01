#!/usr/bin/env python3
"""29.12.2026 (решение Евгения 03:40): пост «один отель, две цены» во все соцсети и страница kalmykovgroup.com/otel/.
Задача вт и пт кладёт на Диск «Брокер/Посты/Отели вход»: ГГГГ-ММ-ДД.json и картинки ГГГГ-ММ-ДД_kv.jpg, _ig, _tt1, _tt2, _tt3 (scripts/otel_dve_ceny/README.md).
otel.yml каждые 20 минут: 1) python3 tools/otel_vhod.py sait <папка> — страница /otel/ и /otel/ua, sait/otel/_data.json
                          2) python3 tools/otel_vhod.py seti <папка> — Threads, X, Bluesky, LinkedIn, Instagram, TikTok через Blotato в своё время
Отметка «идёт» пишется на Диск ДО отправки: сбой не даёт дублей. Итог — _sostoyanie.json рядом с пакетами, его читает задача."""
import datetime, html, json, os, re, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT = Path(__file__).resolve().parent.parent
D = 'montazh:Брокер/Посты/Отели вход'
API = 'https://backend.blotato.com/v2'
LIM = {'threads': 500, 'twitter': 280, 'bluesky': 300, 'linkedin': 3000, 'instagram': 2200, 'tiktok': 2200}
KART = {'instagram': ['ig'], 'tiktok': ['tt1', 'tt2', 'tt3']}
METKA = {'twitter': 'x', 'bluesky': 'bs', 'linkedin': 'li'}   # где ссылка нажимается прямо в посте
KLYUCH = re.compile(r'^otel-lp[0-9a-f]{3,12}-\d{6}-1$')       # всегда 1 ночь
def teper(): return datetime.datetime.now(ZoneInfo('Europe/Madrid'))
def dlina(t): return sum(4 if ord(c) > 0xFFFF else 1 for c in t)

def oshibki(j, papka=None):
    b = []
    for k in ('data', 'gorod', 'kogda', 'klyuch', 'booking', 'nasha', 'podpis', 'proverka', 'teksty', 'vremya'):
        if not j.get(k): b.append('нет поля ' + k)
    if b: return b
    if not KLYUCH.match(j['klyuch']): b.append('ключ ссылки не на 1 ночь: ' + j['klyuch'])
    if not re.match(r'^\d{4}-\d\d-\d\d$', j['data']): b.append('дата')
    if '1 ночь' not in j['podpis']: b.append('в подписи нет «1 ночь»')
    if not all(isinstance(j[k], int) and 15 <= j[k] <= 2000 for k in ('booking', 'nasha')): b.append('цены не целые числа')
    elif (j['nasha'] >= min(j['booking'], j.get('booking_vhod') or 9999)) != bool(j.get('deshevle_booking')): b.append('мы не дешевле Booking, а пометки deshevle_booking нет (или наоборот)')
    for s, t in j['teksty'].items():
        if s not in LIM: b.append('незнакомая сеть ' + s); continue
        if dlina(t) > LIM[s]: b.append(f'{s}: {dlina(t)} знаков, можно {LIM[s]}')
        if not re.match(r'^\d\d:\d\d$', j['vremya'].get(s, '')): b.append(s + ': нет времени')
        if '1 ночь' not in t: b.append(s + ': нет слов «1 ночь»')
        if re.search(r'всегда дешевле|nuitee|liteapi', t, re.I): b.append(s + ': запрещённые слова')
        if s in METKA and f"kalmykovgroup.com/go/{j['klyuch']}?src={METKA[s]}" not in t: b.append(s + ': нет своей ссылки со счётчиком')
        if s not in METKA and '/go/' in t: b.append(s + ': ссылка здесь не нажимается или режет показы')
    if papka: b += ['нет картинки ' + x for x in ('kv', 'ig', 'tt1', 'tt2', 'tt3') if not (Path(papka) / f"{j['data']}_{x}.jpg").exists()]
    return b

def pakety(papka):
    for f in sorted(Path(papka).glob('20??-??-??.json')):
        try: j = json.loads(f.read_text('utf-8-sig')); b = oshibki(j, papka)
        except Exception as e: j, b = {}, [str(e)[:120]]
        if not b and j['data'] != f.stem: b = ['дата не совпала с именем файла']
        if b: print(f'::warning::СЛОМАН {f.name}: ' + '; '.join(b)); continue
        yield j

# ---------- страница ----------
T = {'ru': dict(lang='ru', url='/otel/', t='Отели из моих постов: цена у меня и на Booking', d='Отели из постов Евгения Калмыкова: один и тот же номер, одни даты, цена за 1 ночь на двоих на Booking и на kalmykovgroup.com. Откройте отель и сверьте сами',
  h='Отели из моих постов', p='Один и тот же номер, одни даты, цена за 1 ночь на двоих. Откройте отель и сверьте сами: цены меняются каждый день', b='Открыть этот отель', bk='на Booking', my='у меня', pr='Цены на', z='Здесь дешевле Booking',
  i='Нужен другой город или другие даты?', ib='Найти отель', ii='Поиск по всему миру, бронь сразу на сайте', gl='На главную'),
 'uk': dict(lang='uk', url='/otel/ua', t='Готелі з моїх постів: ціна в мене і на Booking', d='Готелі з постів Євгена Калмикова: той самий номер, ті самі дати, ціна за 1 ніч на двох на Booking і на kalmykovgroup.com. Відкрийте готель і звірте самі',
  h='Готелі з моїх постів', p='Той самий номер, ті самі дати, ціна за 1 ніч на двох. Відкрийте готель і звірте самі: ціни змінюються щодня', b='Відкрити цей готель', bk='на Booking', my='у мене', pr='Ціни на', z='Тут дешевше Booking',
  i='Потрібне інше місто чи інші дати?', ib='Знайти готель', ii='Пошук по всьому світу, бронювання одразу на сайті', gl='На головну')}
def stranica(dd, l):
    t = T[l]; e = html.escape; uk = l == 'uk'; kart = []
    for j in dd[:6]:
        u = j.get('uk') or {}
        g, k, pd, pv = (u.get('gorod') or j['gorod'], u.get('kogda') or j['kogda'], u.get('podpis') or j['podpis'], u.get('proverka') or j['proverka']) if uk else (j['gorod'], j['kogda'], j['podpis'], j['proverka'])
        kart.append(f'''<a class="ok" data-o href="/go/{j['klyuch']}?src={'stranicaua' if uk else 'stranica'}" rel="nofollow"><img src="/otel/img/{j['data']}.jpg" alt="{e(g)}, {e(k)}: {j['nasha']} € и {j['booking']} €" width="800" height="800" loading="lazy">
<div><h2>{e(g)}, {e(k)}</h2><p class="c"><b>{j['nasha']} €</b> {t['my']}<span>{j['booking']} € {t['bk']}</span></p><p>{e(pd)}</p><p class="m">{(t['z'] + '. ') if j.get('deshevle_booking') else ''}{t['pr']} {e(pv)}</p><i>{t['b']} →</i></div></a>''')
    G = (ROOT / 'sait/index.html').read_text('utf-8'); ga = re.search(r'<!-- GA4.*?</script>\s*<script async[^>]*></script>', G, re.S); ga = ga.group(0) if ga else ''
    # 29.12.2026: шапка, меню и подвал те же, что на всём сайте
    sys.path.insert(0, str(ROOT / 'tools')); import novyy_vid as NV, ga as GA, beacon as BC
    nav, foot = NV.shapka(l if l == 'uk' else 'ru'); om, cm = NV.MENU['uk' if uk else 'ru']; home = '/ua' if uk else '/'
    CSS = f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap"><link rel="stylesheet" href="/kg-article.css?v=3"><link rel="stylesheet" href="/novyy.css?v={NV.CSS_V}">'
    yaz = ''.join(f'<a {"class=on " if (x == "uk") == uk and x in ("ru", "uk") else ""}href="{a}" lang="{x}">{n}</a>' for x, a, n in (('ru', '/otel/', 'RU'), ('uk', '/otel/ua', 'UA'), ('en', '/en/', 'EN'), ('es', '/es/', 'ES')))
    shapka = f'<header class="kg-top"><a class="kg-logo" href="{home}"><u>K<s>G</s></u><span>Kalmykov <i>Group</i></span></a><nav class="kg-nav" aria-label="{om}">{nav}</nav><nav class="langsw">{yaz}</nav><button type="button" id="nvb" aria-expanded="false" data-o="{om}" data-c="{cm}"><i></i><span>{om}</span></button></header>'
    return f'''<!doctype html>
<html lang="{t['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t['t']}</title><meta name="description" content="{t['d']}">
<link rel="canonical" href="https://kalmykovgroup.com{t['url']}"><link rel="alternate" hreflang="ru" href="https://kalmykovgroup.com/otel/"><link rel="alternate" hreflang="uk" href="https://kalmykovgroup.com/otel/ua"><link rel="alternate" hreflang="x-default" href="https://kalmykovgroup.com/otel/">
<meta property="og:title" content="{t['t']}"><meta property="og:description" content="{t['d']}"><meta property="og:image" content="https://kalmykovgroup.com/otel/img/{dd[0]['data']}.jpg"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#FFFCF7">
<style>*{{box-sizing:border-box}}body{{margin:0;background:#FFFCF7;color:#2B2622;font:400 17px/1.45 Inter,Manrope,"Segoe UI",system-ui,sans-serif}}a{{color:inherit;text-decoration:none}}h1,h2,p{{margin:0}}
main{{max-width:1132px;margin:0 auto;padding:26px 16px 50px}}h1{{font-size:clamp(28px,5vw,40px);line-height:1.12;letter-spacing:-.02em}}.p{{margin-top:10px;color:#5C534A;max-width:680px}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:18px;margin:24px 0 34px}}.ok{{display:flex;flex-direction:column;background:#fff;border:1px solid #EADFCD;border-radius:20px;overflow:hidden}}.ok:hover{{border-color:#E5AC27;box-shadow:0 8px 22px rgba(80,55,10,.14)}}.ok img{{display:block;width:100%;height:auto}}.ok div{{padding:16px 18px 18px;display:flex;flex-direction:column;flex:1}}
h2{{font-size:21px;line-height:1.2}}.c{{margin:8px 0 6px}}.c b{{font-size:29px;background:#FFDD55;border-radius:8px;padding:0 8px}}.c span{{display:inline-block;margin-left:10px;color:#5C534A}}.m{{font-size:14.5px;color:#6A6057;margin:4px 0 14px}}.ok i,.n a{{font-style:normal;font-weight:800;background:#F6C34A;border-radius:12px;padding:13px 16px;text-align:center;margin-top:auto}}
.n{{background:#FFF1DE;border-radius:20px;padding:24px;display:flex;flex-wrap:wrap;gap:14px 24px;align-items:center;justify-content:space-between}}.n a{{margin:0;padding:14px 26px}}:focus-visible{{outline:3px solid #B9780A;outline-offset:2px}}</style>
{ga}{CSS}</head><body class="kgs nv">
{shapka}
<main><h1>{t['h']}</h1><p class="p">{t['p']}</p><div class="g">
{chr(10).join(kart)}
</div><div class="n"><div><h2>{t['i']}</h2><p>{t['ii']}</p></div><a data-o href="/go/oteli?src={'siteua' if uk else 'site'}" rel="nofollow">{t['ib']}</a></div></main>
<script>/* счётчик помнит, из какой сети человек пришёл на страницу */(function(){{var s=(new URLSearchParams(location.search).get('src')||'').toLowerCase().replace(/[^a-z0-9]/g,'').slice(0,18);if(s)document.querySelectorAll('a.ok').forEach(function(a){{a.href=a.href.replace(/src=.*/,'src='+s{"+(/ua$/.test(s)?'':'ua')" if uk else ''})}})}})()</script>
<!--nvf--><footer class="nv-foot">{foot}</footer>{NV.JS}<!--/nvf-->{GA.banner()}{BC.VIS}{BC.SNIPPET}</body></html>
'''

def polosa(dd):
    """Полоска наверху главной для тех, кто пришёл из шапки Instagram и TikTok: там ссылка в посте не нажимается"""
    j = dd[0]; u = j.get('uk') or {}; x = {'ru': [f"{j['gorod']}, 1 ночь: {j['nasha']} € у меня, {j['booking']} € на Booking", 'Отели из моих постов →', '/otel/'],
        'uk': [f"{u.get('gorod') or j['gorod']}, 1 ніч: {j['nasha']} € у мене, {j['booking']} € на Booking", 'Готелі з моїх постів →', '/otel/ua']}
    return '/* собирает tools/otel_vhod.py, руками не править */(function(){try{var p=location.pathname.replace(/\\/$/,""),q=(new URLSearchParams(location.search).get("src")||"").toLowerCase(),s=/^\\/ig(-ua)?$/.test(p)||/^ig/.test(q)?"igotel":/^\\/tt(-ua)?$/.test(p)||/^tt/.test(q)?"ttotel":"";if(!s)return;var T=' + json.dumps(x, ensure_ascii=False) + ',t=T[document.documentElement.lang]||T.ru,h=document.querySelector("header"),a=document.createElement("a"),b=document.createElement("b"),i=document.createElement("span");a.href=t[2]+"?src="+s;a.style.cssText="display:flex;flex-wrap:wrap;gap:2px 14px;justify-content:center;align-items:center;min-height:52px;padding:9px 16px;background:#FFDD55;color:#101F3B;text-decoration:none;font-size:16px;line-height:1.3;text-align:center";b.textContent=t[1];i.textContent=t[0];a.append(b,i);h.after(a)}catch(e){}})();\n'

def sait(papka):
    from PIL import Image
    S = ROOT / 'sait/otel'; (S / 'img').mkdir(parents=True, exist_ok=True); f = S / '_data.json'
    dd = json.loads(f.read_text('utf-8')) if f.exists() else []; bylo = json.dumps(dd)
    for j in pakety(papka):
        z = {k: j[k] for k in ('data', 'otel', 'gorod', 'kogda', 'klyuch', 'booking', 'booking_vhod', 'nasha', 'podpis', 'proverka', 'deshevle_booking', 'uk') if j.get(k)}
        if z in dd: continue
        dd = [x for x in dd if x['data'] != z['data']] + [z]
        with Image.open(Path(papka) / f"{j['data']}_kv.jpg") as im: im.convert('RGB').resize((800, 800), Image.LANCZOS).save(S / 'img' / f"{j['data']}.jpg", quality=84)
        print('на страницу:', j['data'], j['gorod'])
    dd.sort(key=lambda x: x['data'], reverse=True)
    if not dd: return
    if json.dumps(dd) != bylo: f.write_text(json.dumps(dd, ensure_ascii=False, indent=1), 'utf-8')
    (S / 'index.html').write_text(stranica(dd, 'ru'), 'utf-8'); (S / 'ua.html').write_text(stranica(dd, 'uk'), 'utf-8'); (S / 'polosa.js').write_text(polosa(dd), 'utf-8')

# ---------- соцсети ----------
def req(m, p, body=None):
    h = {'blotato-api-key': os.environ['BLOTATO_KEY'].strip().lstrip('\ufeff')}
    if body is not None: h['Content-Type'] = 'application/json'
    try:
        with urllib.request.urlopen(urllib.request.Request(API + p, data=json.dumps(body).encode() if body is not None else None, method=m, headers=h), timeout=60) as r: return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e: raise RuntimeError(f"{e.code} {e.read()[:200].decode('utf-8', 'replace')}")
def zagruzit(f):
    u = req('POST', '/media/uploads', {'filename': 'cover.jpg'})
    with urllib.request.urlopen(urllib.request.Request(u['presignedUrl'], data=Path(f).read_bytes(), method='PUT', headers={'Content-Type': 'image/jpeg'}), timeout=300): pass
    return u['publicUrl']
def cel(s, j):
    if s == 'threads': return {'targetType': s, 'replyControl': 'everyone'}
    if s == 'tiktok': return {'targetType': s, 'title': j.get('tt_nazvanie', f"Один номер, две цены: {j['gorod']}")[:90], 'privacyLevel': 'PUBLIC_TO_EVERYONE', 'disabledComments': False, 'disabledDuet': False, 'disabledStitch': False,
        'isBrandedContent': False, 'isYourBrand': True, 'isAiGenerated': True, 'isDraft': False, 'autoAddMusic': True}  # свой бренд: это наша реклама; картинки рисует Мус, поэтому и пометка ИИ (30.12.2026, TikTok 29.12 поставил её сам)
    return {'targetType': s}
def telo(s, j, acc, media, t):
    return {'post': {'accountId': acc, 'content': {'text': j['teksty'][s].strip(), 'mediaUrls': media, 'platform': s}, 'target': cel(s, j)}, 'scheduledTime': (t + datetime.timedelta(minutes=3)).isoformat(timespec='seconds')}
def pora(j, s, st, t):
    if s == 'linkedin': return False      # 01.01.2027: LinkedIn отключён от Blotato (решение Евгения), текст в пакете можно не писать
    x = st.get(j['data'], {}).get(s) or {}
    if x.get('id') or x.get('status') in ('идёт', 'вышел', 'стоп') or x.get('popytki', 0) >= 3: return False
    return j['data'] == f'{t:%Y-%m-%d}' and j['vremya'][s] <= f'{t:%H:%M}' <= '23:30'
def sohr(st):
    r = subprocess.run(['rclone', 'rcat', D + '/_sostoyanie.json'], input=json.dumps(st, ensure_ascii=False, indent=1).encode())
    if r.returncode: raise SystemExit('::error::отметка не записалась на Диск, не публикую')
def seti(papka):
    f = Path(papka) / '_sostoyanie.json'
    st = json.loads(f.read_text('utf-8')) if f.exists() else {}   # не читается — упасть: иначе дубли
    acc = None
    for d, ss in st.items():
        for s, x in ss.items():
            if x.get('id') and x.get('status') == 'отправлен':
                try: r = req('GET', '/posts/' + x['id'])
                except Exception as e: print('проверка', s, e); continue
                if r.get('status') == 'published': x.update(status='вышел', url=r.get('publicUrl')); sohr(st)
                elif r.get('status') == 'failed': x.update(status='ошибка', oshibka=(r.get('errorMessage') or '')[:200]); sohr(st); print(f"::warning::{s} {d}: {x['oshibka']}")
    for j in pakety(papka):
        for s in j['teksty']:
            if not pora(j, s, st, teper()): continue
            if acc is None:
                acc = {}
                for a in req('GET', '/users/me/accounts').get('items', []): acc[{'x': 'twitter'}.get(str(a['platform']).lower(), str(a['platform']).lower())] = a['id']
            x = st.setdefault(j['data'], {}).setdefault(s, {'popytki': 0})
            if s not in acc: x.update(status='стоп', oshibka='нет аккаунта в Blotato'); sohr(st); continue
            try: media = [zagruzit(Path(papka) / f"{j['data']}_{k}.jpg") for k in KART.get(s, ['kv'])]
            except Exception as e: x['popytki'] += 1; x['oshibka'] = 'картинка: ' + str(e)[:150]; sohr(st); continue
            x.update(status='идёт', kogda=f'{teper():%H:%M}'); x['popytki'] += 1; sohr(st)      # до отправки
            try: r = req('POST', '/posts', telo(s, j, acc[s], media, teper())); x.update(id=r['postSubmissionId'], status='отправлен'); print('отправлен', s)
            except RuntimeError as e: x.update(status='ошибка', oshibka=str(e)[:200]); print(f'::warning::{s}: {e}')   # Blotato отказал, поста нет: повторим
            sohr(st); time.sleep(2)

if __name__ == '__main__': {'sait': sait, 'seti': seti}[sys.argv[1]](sys.argv[2])

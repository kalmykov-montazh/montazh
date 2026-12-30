# -*- coding: utf-8 -*-
"""24.12.2026 (Евгений: «проверяй, чтобы всё чётко работало»): открываются ли сайты партнёров и источников.
Собирает ссылки со всех страниц sait/, короткие /go/ открывает с ?chk=1 (наш счётчик их не считает), каждую один раз.
Запуск — .github/workflows/vneshnie-ssylki.yml, вручную или задачей «Сайт: все ссылки раз в месяц» (1-го числа). Ничего не меняет, ключей не использует.
Отчёт: подписи кнопки на каждом языке → сайт, куда привела ссылка → его заголовок и язык. «ИЗМЕНИЛОСЬ» — сайт или заголовок не тот, что в robot/ssylki_partnerov.json.
Последняя строка BAZA — новая база: её после разбора кладут в robot/ssylki_partnerov.json (python3 tools/vneshnie_ssylki.py --baza <журнал запуска>)."""
import json, os, sys, time
import collections, concurrent.futures as cf, glob, html, http.cookiejar, re, socket, urllib.request, urllib.error
BASE = 'https://kalmykovgroup.com'
SVOI = re.compile(r'//(www\.)?kalmykovgroup\.com(?!/go/)|//(wa\.me|api\.whatsapp)', re.I)
U = collections.defaultdict(set); POD = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
BAZA = 'robot/ssylki_partnerov.json'
def yaz(f):
    m = re.match(r'(en|es|de|nl)/', f)
    return m[1] if m else 'ua' if re.search(r'(^|/)ua(/|\.html$)|-ua\.html$', f) else 'ru'
for f in glob.glob('sait/**/*.html', recursive=True):
    s = open(f, encoding='utf-8').read()
    for u, vnutri in re.findall(r'<a\b[^>]*?href="([^"]+)"[^>]*>(.*?)</a>', re.sub(r'<script.*?</script>', '', s, flags=re.S), re.S):
        u = html.unescape(u)
        if u.startswith('/go/'): u = BASE + u
        if '//kalmykovgroup.com/go/' in u: u = u.split('?')[0].split('#')[0] + '?chk=1'
        if u.startswith('http') and not SVOI.search(u):
            u = u.split('#')[0]
            if 'stripe.com' in u or 'etsy.com' in u or 'amazon.' in u: u = re.sub(r'[?&](utm_\w+|src)=[^&]*', '', u); u = u if '?' in u else u.replace('&', '?', 1)   # одна страница с разными метками — одна строка
            U[u].add(f[5:])
            t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', vnutri))).strip()
            if t: POD[u][yaz(f[5:])][t[:110]] += 1
# 30.12.2026: и «только сайт», и паузы: их ссылки /go/ стоят в старых постах. Раньше после перевода в «только сайт» 15 ссылок выпали из проверки
for k, x in json.load(open('reklama/uslugi.json', encoding='utf-8'))['uslugi'].items() if os.path.exists('reklama/uslugi.json') else []:   # реклама в каналах и комментариях, даже если на сайте кнопки нет
    if isinstance(x, dict) and x.get('status') in ('работает', 'только сайт', 'пауза') and k not in ('novosti', 'ekonomika'):
        kto = 'реклама' if x.get('status') == 'работает' else 'старые посты'
        u = f'{BASE}/go/{k}?chk=1'; U[u].add(kto); POD[u][kto][x.get('nazvanie', '')[:110]] += 1
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36',
      'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8', 'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8'}

LANG = {}
METKI = {}   # 24.12.2026: метки, которые были по дороге (проект Travelpayouts trs, marker), и застрявшие на tpk.ro

class Put(urllib.request.HTTPRedirectHandler):
    def __init__(self): self.put = []
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.put.append(newurl); return super().redirect_request(req, fp, code, msg, headers, newurl)

NASHA = {}   # 29.12.2026: ссылка → что не так с нашей меткой. Раньше метку только печатали, и Booking 5 дней ходил с чужой
def nasha_metka(u, put):
    if not ('/go/tp/' in u or 'tp.media/' in u): return ''
    dalshe = [x for x in put if not re.match(r'https?://([\w-]+\.)?(tpk\.ro|tp\.media|kalmykovgroup\.com)/', x)]
    if not dalshe: return ''
    x = dalshe[0]
    if '809770' not in x: return 'нашей метки нет: ' + x[:160]
    m = re.search(r'[?&;]label=([^&;]*)', x)
    if m and '809770' not in m[1]: return 'чужая метка label=' + m[1][:60]
    if 'booking.com' in x and 'aid=' not in x: return 'у Booking нет aid: ' + x[:160]
    return ''
def metki(u, put, e, b):
    if (n := nasha_metka(u, put)): NASHA[u] = n
    vse = ' '.join(put)
    r = ' '.join(f"{k}={','.join(sorted(set(v)))}" for k in ('trs', 'marker') if (v := re.findall(r'[?&]' + k + r'=([\w.]+)', vse)))
    if '/go/tp/' in u: r += ' путь: ' + ' → '.join(x[:260] for x in put[:3])
    if re.match(r'https?://([\w-]+\.)?tpk\.ro/', e):   # человек остаётся на коротком домене, Avast его блокирует
        t = re.sub(r'<(script|style)\b.*?</\1>', '', b, flags=re.S)
        r += ' ОСТАЛСЯ НА tpk.ro. ТЕКСТ: ' + re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()[:900] + ' АДРЕСА: ' + ' '.join(sorted(set(re.findall(r'https?://[^"'+"'"+r'<>\s\\]{5,200}', html.unescape(b))))[:15])
    if r: METKI[u] = r

ZASHCHITA = {'401', '403', '429', '503', 'не ответил'}
PARTN = re.compile(r'kalmykovgroup\.com/go/|tp\.media|awin1|addrevenue|tradedoubler|anrdoezrs|dpbolvw|tkqlhce|jdoqocy|discovercars|amazon\.|sovrn|stripe\.com|etsy\.com')
chist = lambda e: re.sub(r'https?://(www\.)?', '', e).split('?')[0][:90]
# 28.12.2026: AliExpress сам показывает роботу то aliexpress.us, то best., es. или .com — это один магазин, не поломка
odin = lambda d: 'aliexpress' if re.fullmatch(r'([\w-]+\.)*aliexpress\.(com|us|es)', d) else d

AL = {'en': 'en-GB,en;q=0.9', 'es': 'es-ES,es;q=0.9', 'ru': 'ru-RU,ru;q=0.9,en;q=0.5', 'ua': 'uk-UA,uk;q=0.9,ru;q=0.7,en;q=0.5', 'de': 'de-DE,de;q=0.9', 'nl': 'nl-NL,nl;q=0.9'}
def odna(u, ref=''):
    for popytka in (1, 2):
        try:
            put_ = Put()
            op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()), put_)
            r = op.open(urllib.request.Request(u, headers={**UA, 'Referer': ref, 'Accept-Language': AL[yaz(ref.replace(BASE + '/', ''))]} if ref else UA), timeout=30)
            b = r.read(300000).decode('utf-8', 'replace'); e = r.geturl()
            for _ in range(3):   # Tradedoubler переводит дальше скриптом на странице, обычный переход его не видит
                if 'tradedoubler' not in e: break
                m = re.search(r'''(?:location(?:\.href|\.replace)?\s*(?:=|\()\s*|url=|href=)["']?(https?:[^"'<>\s)]+)''', b.replace('\\/', '/').replace('&amp;', '&'), re.I)
                if not m: return u, 'ДАЛЬШЕ НЕ ВИДНО', e, re.sub(r'\s+', ' ', b)[:200]
                r = op.open(urllib.request.Request(m[1], headers=UA), timeout=30); b = r.read(300000).decode('utf-8', 'replace'); e = r.geturl()
            if ('/go/' in u or 'tp.media/' in u) and not ref: metki(u, put_.put, e, b)
            t = re.search(r'<title[^>]*>(.*?)</title>', b, re.S | re.I); t = html.unescape(re.sub(r'\s+', ' ', t[1])).strip() if t else ''
            l = re.search(r'<html[^>]*\blang=["\']?([a-zA-Z-]{2,7})', b); LANG[(u, ref) if ref else u] = l[1].lower() if l else ''
            if '/go/' in u and re.match(r'https?://([\w-]+\.)?tpk\.ro/', e): return u, 'ОСТАЛСЯ НА tpk.ro', e, t
            if re.search(r'\b404\b|no encontrad|not found|no existe|expired|inactive', t, re.I): return u, 'СТРАНИЦЫ НЕТ', e, t
            put = lambda x: re.sub(r'https?://[^/]+/?', '', x).split('?')[0]
            if '/go/' not in u and len(put(u)) > 12 and len(put(e)) < 4: return u, 'УВЕЛИ НА ГЛАВНУЮ', e, t
            return u, 'ок', e, t
        except urllib.error.HTTPError as x:
            ans = (u, str(x.code), x.geturl() or '', '')
            if ('/go/' in u or 'tp.media/' in u) and not ref: metki(u, put_.put, ans[2], '')   # сайт закрыт от робота, но дорогу до него видно
        except (socket.timeout, TimeoutError): ans = (u, 'не ответил', '', '')
        except Exception as x: ans = (u, 'ошибка', '', str(x)[:90])
        if ans[1] in ('403', '404', '410', '429'): break
    return ans

# 26.12.2026 (Евгений: «на тот ли язык, на ту ли экскурсию, постоянно контролировать»): открываем короткие ссылки так, как человек со страницы статьи
# на каждом языке, и сверяем язык и город сайта партнёра. Партнёры, у которых нужного языка нет совсем, — в NET_YAZYKA
OZHID = {'en': ('en',), 'es': ('es', 'ca'), 'ru': ('ru',), 'ua': ('uk', 'ru'), 'de': ('de',), 'nl': ('nl',)}
NET_YAZYKA = {('autoeurope.eu', 'ru'), ('autoeurope.eu', 'ua'), ('qeeq.com', 'ru'), ('qeeq.com', 'ua'), ('kiwitaxi.com', 'ru'), ('trip.com', 'ru'), ('trip.com', 'ua'), ('aviasales.com', 'ru'), ('aviasales.com', 'ua'), ('evasim.com', 'ru'), ('evasim.com', 'ua')}
# 29.12.2026: сайт закрыт от робота (403) — язык сверяем по адресу. KOREN_EN: у этих партнёров английский без /en в адресе
KOREN_EN = {'getyourguide.com', 'viator.com', 'sailo.com', 'gocity.com', 'omio.com', 'klook.com', 'tripadvisor.com'}  # открыты в Chrome из Испании 29.12.2026: английские
def yazyk_adresa(e, l):
    p = chist(e); dom = p.split('/')[0]; m = re.match(r'[^/]+/([a-z]{2})(-[a-zA-Z]{2,3})?(/|$)', p)
    if m: return m[1] in {'ua': ('uk', 'ua', 'ru')}.get(l, OZHID[l])
    return dom in KOREN_EN if l == 'en' else dom.endswith('.' + l)
def yazyk_i_gorod():
    zad, bylo = [], set()
    for u in sorted(U):
        if not re.search(r'/go/tp/|tp\.media/|awin1\.com', u): continue
        k = re.sub(r'&clickref=[^&]*', '', u)
        if k in bylo and '/go/' not in u: continue
        bylo.add(k)
        for l in sorted(POD[u]):
            if l not in OZHID: continue
            est, g = {}, lambda f: (re.search(r'barcelon|madrid|alicante|malaga|valen[cs]|fallas|falyas|maskleta', f) or [''])[0][:5]
            for f in sorted(U[u]):
                if yaz(f) == l: est.setdefault(g(f), f)
            zad += [(u, l, BASE + '/' + re.sub(r'(index)?\.html$', '', f)) for f in list(est.values())[:5]]
    with cf.ThreadPoolExecutor(6) as p: return [(l, ref, odna(u, ref)) for (u, l, ref) in zad] if len(zad) < 3 else list(p.map(lambda z: (z[1], z[2], odna(z[0], z[2])), zad))

if __name__ == '__main__':
    if '--baza' in sys.argv:   # после разбора: журнал запуска → база для сравнения в следующем месяце
        t = open(sys.argv[sys.argv.index('--baza') + 1], encoding='utf-8').read(); m = re.search(r'BAZA (\{.*\})', t)
        novo, staro = json.loads(m[1]), json.load(open(BAZA, encoding='utf-8')) if os.path.exists(BAZA) else {}
        for k, x in novo.items():   # закрылся от робота или без заголовка — помним прошлый хороший ответ
            if k in staro and (x['status'] in ZASHCHITA or not x['zagolovok']) and staro[k]['zagolovok']: novo[k] = staro[k]
        json.dump(novo, open(BAZA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True); print('база записана'); sys.exit()
    with cf.ThreadPoolExecutor(16) as p: R = list(p.map(odna, sorted(U)))
    plohie = [x[0] for x in R if x[1] in ('ошибка', 'не ответил', '503', '429', '500', '404')]   # госсайты и Amazon устают от потока: второй раз спокойно, по две
    time.sleep(40)
    with cf.ThreadPoolExecutor(2) as p: povtor = {x[0]: x for x in p.map(odna, plohie)}
    R = [povtor.get(x[0], x) for x in R]
    print('ссылок', len(R), dict(collections.Counter(x[1] for x in R)))
    staro = json.load(open(BAZA, encoding='utf-8')) if os.path.exists(BAZA) else {}
    novo = {}; beda = []   # beda — то, о чём надо написать Евгению
    print('--- ПАРТНЁРЫ И НАШИ ТОВАРЫ: что | статус | куда пришли | язык сайта | заголовок | подписи')
    for u, s, e, t in R:
        if not PARTN.search(u): continue
        k = u.split('/go/')[1].split('?')[0] if '/go/' in u else u.split('&clickref')[0][:150]
        d = chist(e).split('/')[0]
        novo[k] = dict(sait=d, zagolovok=t[:120], status=s)
        b = staro.get(k); izm = ''
        if b is None: izm = 'НОВАЯ '
        elif odin(b['sait']) != odin(d) and s == 'ок' and b['status'] == 'ок': izm = f"ИЗМЕНИЛОСЬ (был {b['sait']}) "; beda.append(f'{k}: раньше открывался {b["sait"]}, теперь {d}')
        elif s in ZASHCHITA or (b['status'] in ZASHCHITA and s == 'ок'): izm = ''   # сайт сегодня закрылся от робота, это не поломка
        elif b['status'] != s: izm = f"ИЗМЕНИЛОСЬ (было {b['status']}) "
        elif s == 'ок' and t and b['zagolovok'] and b['zagolovok'][:40] != t[:40]: izm = f"ЗАГОЛОВОК ДРУГОЙ (был «{b['zagolovok'][:60]}») "
        if s in ('404', '410', 'СТРАНИЦЫ НЕТ', 'ОСТАЛСЯ НА tpk.ro') and (b or {}).get('status') != s: beda.append(f'{k}: {s}')
        pod = ' · '.join(f"{l}: {' / '.join(x for x, _ in c.most_common(2))}" for l, c in sorted(POD[u].items()))
        print(f"{izm}{k} | {s} | {chist(e)} | {LANG.get(u, '')} | {t[:120]} | {pod[:900]}")
    for k in sorted(set(staro) - set(novo)): print('ПРОПАЛА С САЙТА', k)
    print('--- ЯЗЫК И ГОРОД: ссылка | язык нашей страницы | с какой страницы | куда пришли | язык партнёра')
    for l, ref, (u, s, e, t) in yazyk_i_gorod():
        est, dom = LANG.get((u, ref), ''), chist(e).split('/')[0]
        ploho = s == 'ок' and est and not est.startswith(OZHID[l]) and (dom, l) not in NET_YAZYKA
        # язык виден и в адресе: Kiwitaxi и Booking пишут в коде страницы «en», а сама страница испанская или украинская
        if ploho and re.search({'es': r'/es(/|$)|\.es\.html', 'ua': r'/(ua|uk|ru)(/|$)', 'ru': r'/ru(/|$)'}.get(l, r'\.en-gb\.html'), chist(e)): ploho = False
        if s in ('403', '503') and dom and (dom, l) not in NET_YAZYKA and not yazyk_adresa(e, l): ploho = True
        if s in ('404', '410', 'СТРАНИЦЫ НЕТ'): ploho = True
        stroka = f"{u.split('/go/')[1].split('?')[0] if '/go/' in u else u.split('//')[1][:90]} | {l} | {ref.replace(BASE, '')} | {s} {chist(e)} | {est} | {t[:60]}"
        print(('⚠ ' if ploho else '') + stroka)
        if ploho: beda.append('не тот язык или страница: ' + stroka)
    print('--- МЕТКИ ПО ДОРОГЕ: ссылка | на каких языках стоит | что увидели')
    for u in sorted(METKI):
        print(u.split('kalmykovgroup.com')[-1].split('?chk')[0], '|', ','.join(sorted(POD[u])), '|', METKI[u][:2500])
    print('--- НАША МЕТКА ПОТЕРЯНА:', len(NASHA))
    for u, x in sorted(NASHA.items()): k = u.split('kalmykovgroup.com')[-1].split('?chk')[0][:90]; print('⚠', k, '|', x); beda.append(f'комиссия может не прийти, {k}: {x}')
    print('--- СРОКИ, СКИДКИ И КОДЫ В ПОДПИСЯХ: сверить с сегодняшней датой и страницей партнёра')
    SR = re.compile(r'\d ?%|\b(до|until|hasta|bis|tot)\b.{0,12}\d|промокод|код[уом]* [A-Z]|\bcode\b|código', re.I)
    for u in sorted(POD):
        if PARTN.search(u):
            for l, c in sorted(POD[u].items()):
                for x in c:
                    if SR.search(x): print(u.split('kalmykovgroup.com')[-1].split('?chk')[0][:80], '|', l, '|', x)
    print('--- ИСТОЧНИКИ, КОТОРЫЕ НЕ ОТКРЫЛИСЬ')
    for u, s, e, t in R:
        if not PARTN.search(u) and s != 'ок': print(s, '|', u, '|', e[:80] if e != u else '', '|', t[:60], '|', len(U[u]), sorted(U[u])[0])
    print('--- ЧИНИТЬ:', len(beda)); print(*beda, sep='\n')
    open('/tmp/ssylki_beda.txt', 'w', encoding='utf-8').write('\n'.join(x[:170] for x in beda))
    print('BAZA', json.dumps(novo, ensure_ascii=False))

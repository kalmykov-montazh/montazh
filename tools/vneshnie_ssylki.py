# -*- coding: utf-8 -*-
"""24.12.2026 (Евгений: «проверяй, чтобы всё чётко работало»): открываются ли сайты партнёров и источников.
Собирает ссылки со всех страниц sait/, короткие /go/ открывает с ?chk=1 (наш счётчик их не считает), каждую один раз.
Запуск — .github/workflows/vneshnie-ssylki.yml, вручную. Ничего не меняет, ключей не использует."""
import collections, concurrent.futures as cf, glob, html, http.cookiejar, re, socket, urllib.request, urllib.error
BASE = 'https://kalmykovgroup.com'
SVOI = re.compile(r'//(www\.)?kalmykovgroup\.com(?!/go/)|//(wa\.me|api\.whatsapp)', re.I)
U = collections.defaultdict(set)
for f in glob.glob('sait/**/*.html', recursive=True):
    s = open(f, encoding='utf-8').read()
    for u in re.findall(r'<a\b[^>]*?href="([^"]+)"', s):
        u = html.unescape(u)
        if u.startswith('/go/'): u = BASE + u
        if '//kalmykovgroup.com/go/' in u: u = u.split('?')[0].split('#')[0] + '?chk=1'
        if u.startswith('http') and not SVOI.search(u): U[u.split('#')[0]].add(f[5:])
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36',
      'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8', 'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8'}

def odna(u):
    for popytka in (1, 2):
        try:
            op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            r = op.open(urllib.request.Request(u, headers=UA), timeout=30)
            b = r.read(300000).decode('utf-8', 'replace'); e = r.geturl()
            for _ in range(3):   # Tradedoubler переводит дальше скриптом на странице, обычный переход его не видит
                if 'tradedoubler' not in e: break
                m = re.search(r'''(?:location(?:\.href|\.replace)?\s*(?:=|\()\s*|url=|href=)["']?(https?:[^"'<>\s)]+)''', b.replace('\\/', '/').replace('&amp;', '&'), re.I)
                if not m: return u, 'ДАЛЬШЕ НЕ ВИДНО', e, re.sub(r'\s+', ' ', b)[:200]
                r = op.open(urllib.request.Request(m[1], headers=UA), timeout=30); b = r.read(300000).decode('utf-8', 'replace'); e = r.geturl()
            t = re.search(r'<title[^>]*>(.*?)</title>', b, re.S | re.I); t = html.unescape(re.sub(r'\s+', ' ', t[1])).strip() if t else ''
            if re.search(r'\b404\b|no encontrad|not found|no existe|expired|inactive', t, re.I): return u, 'СТРАНИЦЫ НЕТ', e, t
            put = lambda x: re.sub(r'https?://[^/]+/?', '', x).split('?')[0]
            if '/go/' not in u and len(put(u)) > 12 and len(put(e)) < 4: return u, 'УВЕЛИ НА ГЛАВНУЮ', e, t
            return u, 'ок', e, t
        except urllib.error.HTTPError as x: ans = (u, str(x.code), x.geturl() or '', '')
        except (socket.timeout, TimeoutError): ans = (u, 'не ответил', '', '')
        except Exception as x: ans = (u, 'ошибка', '', str(x)[:90])
        if ans[1] in ('403', '404', '410', '429'): break
    return ans

if __name__ == '__main__':
    with cf.ThreadPoolExecutor(16) as p: R = list(p.map(odna, sorted(U)))
    print('ссылок', len(R), dict(collections.Counter(x[1] for x in R)))
    print('--- КОРОТКИЕ')
    for u, s, e, t in R:
        if '/go/' in u: print(u.split('/go/')[1].split('?')[0], '|', s, '|', re.sub(r'https?://(www\.)?', '', e).split('/')[0], '|', t[:200])
    print('--- ОСТАЛЬНЫЕ НЕ ОК')
    for u, s, e, t in R:
        if '/go/' not in u and s != 'ок': print(s, '|', u, '|', e[:80] if e != u else '', '|', t[:60], '|', len(U[u]), sorted(U[u])[0])

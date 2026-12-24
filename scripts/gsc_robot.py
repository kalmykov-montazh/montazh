# -*- coding: utf-8 -*-
"""Робот индексации (решение Евгения 18.12.2026). Раз в день через Search Console API:
1) проверяет страницы из sait/sitemap.xml — взял их Google или нет;
2) карту сайта Google не читал 7+ дней — отправляет заново;
3) пишет robot/gsc_status.csv (по строке на страницу) и robot/gsc_ne_vzyal.md (что не взято, RU/UA и услуги первыми).
Запросить индексацию обычной страницы API не даёт — это делает воскресная задача по списку из gsc_ne_vzyal.md.
Вход без ключей: GitHub → Google (Workload Identity), токен приходит в GSC_TOKEN. Запуск — .github/workflows/gsc-robot.yml"""
import concurrent.futures, csv, datetime, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from sitemap_razdely import razdel, RAZDELY
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SITE, TOK = 'https://kalmykovgroup.com/', os.environ['GSC_TOKEN']
CSV, MD = os.path.join(ROOT, 'robot/gsc_status.csv'), os.path.join(ROOT, 'robot/gsc_ne_vzyal.md')
LIMIT = int(os.environ.get('GSC_LIMIT', '1500'))   # у Google 2 000 проверок в день и 600 в минуту
now = datetime.datetime.now(datetime.timezone.utc); today = now.date().isoformat()


def api(method, url, body=None):
    r = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json', 'Content-Length': '0'} if body is None else
                               {'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=60) as f:
        t = f.read(); return json.loads(t) if t else {}


def karta():
    base = 'https://www.googleapis.com/webmasters/v3/sites/' + urllib.parse.quote(SITE, safe='') + '/sitemaps'
    est = {s['path']: s for s in api('GET', base).get('sitemap', [])}; out = []
    for p in [SITE + 'sitemap.xml'] + [f'{SITE}sitemap-{r}.xml' for r in RAZDELY]:
        d = est.get(p, {}).get('lastDownloaded')
        dn = (now - datetime.datetime.fromisoformat(d.replace('Z', '+00:00'))).days if d else None
        if dn is None or dn >= 7: api('PUT', base + '/' + urllib.parse.quote(p, safe='')); out.append(f'{p}: {"не читали" if dn is None else f"{dn} дн."} → отправлена заново')
        else: out.append(f'{p}: читали {dn} дн. назад')
    return out


def vazhnost(l):
    """Что просить у Google первым: страницы, где человек оставляет заявку, потом гайды и статьи, потом новости и чужие сайты."""
    p = re.sub(r'^.*?https://kalmykovgroup\.com', '', l).split(' ')[0]
    if 'kalmykovgroup.com' not in l: return 3
    if re.search(r'/20\d\d-\d\d-\d\d-', p): return 2
    return 1 if re.match(r'/(polezno|gaidy|en/guides|es/guias|nl|de)/', p) else 0


def po_vazhnosti(stroki):
    """24.12.2026: ждущие строки меняются местами между собой: важные выше. Закрытые строки и текст стоят где стояли."""
    zhdut = re.compile(r'\d{4}-\d\d-\d\d \| https://\S+ \|\s*$')
    mesta = [i for i, l in enumerate(stroki) if zhdut.match(l)]
    for i, l in zip(mesta, sorted((stroki[i] for i in mesta), key=vazhnost)): stroki[i] = l
    return stroki


def zakryt_ochered(vzyato):
    """24.12.2026: строки robot/indeksaciya_ochered.md, которые Google уже взял сам, закрываем здесь: задачи не тратят на них время и квоту.
    Формат тот же, что пишут задачи: «дата | адрес | ДД.ММ уже в индексе». Возвращает (закрыто, ждут)."""
    p = os.path.join(ROOT, 'robot/indeksaciya_ochered.md')
    if not os.path.exists(p): return 0, 0
    out, n, zhdut = [], 0, 0
    for l in open(p, encoding='utf-8').read().split('\n'):
        m = re.match(r'(\d{4}-\d\d-\d\d \| (https://\S+) \|)\s*$', l)
        if m and m.group(2) in vzyato: l = f'{m.group(1)} {today[8:10]}.{today[5:7]} уже в индексе'; n += 1
        elif m: zhdut += 1
        out.append(l)
    byl = list(out); out = po_vazhnosti(out)
    if n or out != byl: open(p, 'w', encoding='utf-8').write('\n'.join(out))
    return n, zhdut


def main():
    try: karty = karta()
    except urllib.error.HTTPError as e:
        if e.code != 403: raise
        print('::warning::Search Console ещё не пускает робота: добавить gsc-robot@montazh-510613.iam.gserviceaccount.com в «Настройки → Пользователи и разрешения», полный доступ'); return
    locs = re.findall(r'<loc>([^<]+)</loc>', open(os.path.join(ROOT, 'sait/sitemap.xml'), encoding='utf-8').read())
    old = {r['url']: r for r in csv.DictReader(open(CSV, encoding='utf-8'))} if os.path.exists(CSV) else {}
    # первыми те, что не проверяли, потом не взятые, потом самые давние проверки
    ochered = sorted(locs, key=lambda u: (u in old, old.get(u, {}).get('vzyal') == 'да', old.get(u, {}).get('provereno', '')))
    def odna(u):
        for n in range(3):
            try: return u, api('POST', 'https://searchconsole.googleapis.com/v1/urlInspection/index:inspect', {'inspectionUrl': u, 'siteUrl': SITE, 'languageCode': 'ru'})['inspectionResult']['indexStatusResult']
            except Exception as e: oshibka = e; time.sleep(5 * (n + 1))
        return u, oshibka
    plohih = []
    with concurrent.futures.ThreadPoolExecutor(8) as pool:   # одна проверка идёт 3–5 секунд, по одной 500 страниц не успеть
        for u, s in pool.map(odna, ochered[:LIMIT]):
            if isinstance(s, Exception): plohih.append(f'{u}: {s}'); continue
            ok = 'да' if s.get('verdict') == 'PASS' else 'нет'; o = old.get(u, {})
            old[u] = dict(url=u, razdel=razdel(u[len(SITE) - 1:]), vzyal=ok, status=s.get('coverageState', ''), zahodil=s.get('lastCrawlTime', '')[:10],
                          s_daty=o.get('s_daty') if o.get('vzyal') == ok else today, provereno=today)
    if plohih: print('::warning::не проверено', len(plohih), '— повтор завтра, например', plohih[0])
    rows = sorted((old[u] for u in locs if u in old), key=lambda r: (RAZDELY.index(r['razdel']), r['url']))
    with open(CSV, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, ['url', 'razdel', 'vzyal', 'status', 'zahodil', 's_daty', 'provereno']); w.writeheader(); w.writerows(rows)
    t = f'# Что Google не взял — {today}\n\nПишет робот scripts/gsc_robot.py, руками не править.\n\n| Раздел | Страниц | Взято | Не взято |\n|---|---|---|---|\n'
    for r in RAZDELY:
        g = [x for x in rows if x['razdel'] == r]; v = sum(x['vzyal'] == 'да' for x in g); t += f'| {r} | {len(g)} | {v} | {len(g) - v} |\n'
    t += '\n## Карты сайта\n' + ''.join(f'- {k}\n' for k in karty) + '\n## Не взято (порядок = очередь на запрос)\n'
    for x in rows:
        if x['vzyal'] == 'нет': t += f'- {x["url"]} | {x["status"]} | Google заходил: {x["zahodil"] or "нет"} | не взято с {x["s_daty"]}\n'
    open(MD, 'w', encoding='utf-8').write(t); print(t[:1500])
    print('очередь: закрыто, ждут', zakryt_ochered({x['url'] for x in rows if x['vzyal'] == 'да'}))


if __name__ == '__main__': main()

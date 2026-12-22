# -*- coding: utf-8 -*-
"""Отчёт по Google раз в месяц (решение Евгения 22.12.2026). Запускает .github/workflows/gsc-robot.yml каждый день,
сам срабатывает с 4-го числа: прошлый месяц целиком, данные Google отстают на 2–3 дня. Отчёт уже есть — выходит.
Пишет robot/gsc_mesyac.md (новый месяц сверху): сколько страниц взял Google, клики и показы по разделам, клики на денежные страницы,
и «тормоза» с совещания 22.12. Итог Евгению отдаёт задача «Статьи на сайт» в первую субботу после 4-го числа.
Заодно каждый день обновляет robot/gsc_dorabotka.md: какие старые статьи дорабатывать первыми (EN и ES, места 15–40, по показам).
Проба за любой месяц: GSC_MESYAC=2026-12 python3 scripts/gsc_mesyac.py"""
import csv, datetime, json, os, re, sys, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from sitemap_razdely import razdel, RAZDELY
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SITE, OUT = 'https://kalmykovgroup.com/', os.path.join(ROOT, 'robot/gsc_mesyac.md')
SHAPKA = '# Google по месяцам\n\nПишет робот scripts/gsc_mesyac.py, руками не править.\n'
# страницы, где человек готов к услуге: юристы, ипотека, школы, страховка, растаможка, ВНЖ, арраиго, защита, визы, учёба, гражданство
DENGI = re.compile(r'yurist|abogad|lawyer|zayavka|ipotek|hipotec|mortgage|shkol|school|escuela|strahovk|segur|insuranc|rastamozhk|vnzh|arraigo|zashchit|visa|visado|residenc|nacionalidad|citizenship|nomad|nomada|kursy|curso|course')


def zapros(nach, kon, razmery=('page',)):
    out, i = [], 0
    while True:
        r = urllib.request.Request('https://www.googleapis.com/webmasters/v3/sites/' + urllib.parse.quote(SITE, safe='') + '/searchAnalytics/query',
            data=json.dumps({'startDate': nach, 'endDate': kon, 'dimensions': list(razmery), 'rowLimit': 25000, 'startRow': i}).encode(),
            headers={'Authorization': 'Bearer ' + os.environ['GSC_TOKEN'], 'Content-Type': 'application/json'})
        rows = json.load(urllib.request.urlopen(r, timeout=90)).get('rows', [])
        out += rows; i += 25000
        if len(rows) < 25000 or not razmery: return out


def mesyac(m):
    """Первый и последний день месяца ГГГГ-ММ и предыдущий месяц."""
    a = datetime.date.fromisoformat(m + '-01'); b = (a.replace(day=28) + datetime.timedelta(days=4)).replace(day=1) - datetime.timedelta(days=1)
    return a.isoformat(), b.isoformat(), (a - datetime.timedelta(days=1)).strftime('%Y-%m')


def razbor(rows):
    d = {r: [0, 0] for r in RAZDELY}; dn = {}
    for x in rows:
        u = x['keys'][0]; p = '/' + u[len(SITE):].split('#')[0] if u.startswith(SITE) else '/'
        for i, k in enumerate(('clicks', 'impressions')): d[razdel(p)][i] += int(x[k])
        if DENGI.search(p) and not re.search(r'/20\d\d-\d\d-\d\d', p) and not p.startswith('/novosti'):
            c = dn.setdefault(p, [0, 0]); c[0] += int(x['clicks']); c[1] += int(x['impressions'])
    return d, dn


def dorabotka():
    seg = datetime.date.today(); a, b = (seg - datetime.timedelta(days=30)).isoformat(), (seg - datetime.timedelta(days=2)).isoformat()
    st = {}
    for x in zapros(a, b, ('page', 'query')):
        u, q = x['keys']; p = '/' + u[len(SITE):].split('#')[0]
        if not re.match(r'/(en/guides|es/guias)/[a-z]', p): continue   # новости начинаются с даты, их не дорабатываем
        c = st.setdefault(p, [0, 0.0, 0, []]); c[0] += x['impressions']; c[1] += x['position'] * x['impressions']; c[2] += x['clicks']; c[3].append((x['impressions'], x['position'], q))
    rows = sorted(((p, c[0], c[1] / c[0], c[2], sorted(c[3], reverse=True)) for p, c in st.items() if c[0] >= 5), key=lambda r: -r[1])
    def tab(rs): return ''.join(f'| {p} | {i} | {m:.0f} | {k} | {"; ".join(f"{q} ({int(n)}, место {w:.0f})" for n, w, q in qs[:5])} |\n' for p, i, m, k, qs in rs)
    sh = '| Страница | Показы | Место | Клики | Запросы |\n|---|---|---|---|---|\n'
    blizko = [r for r in rows if 15 <= r[2] <= 40]; pervye = [r for r in rows if r[2] < 15]; daleko = [r for r in rows if r[2] > 40]
    open(os.path.join(ROOT, 'robot/gsc_dorabotka.md'), 'w', encoding='utf-8').write(
        f'# Что дорабатывать на EN и ES — {b}, данные за 28 дней\n\nПишет робот scripts/gsc_mesyac.py, руками не править. Что уже сделано, смотреть в «Ближние запросы — журнал».\n\n'
        f'## 1. Места 15–40, до первой страницы близко: брать первыми, сверху вниз\n{sh}{tab(blizko)}\n## 2. Места 1–14: поправить заголовок, если показы есть, а кликов нет\n{sh}{tab(pervye)}\n'
        f'## 3. Дальше 40-го, но показов много: брать, когда первый список пуст\n{sh}{tab(daleko[:25])}')
    print('доработка:', len(blizko), len(pervye), len(daleko))


def main():
    try: dorabotka()
    except Exception as e: print('::warning::список доработки не обновился:', e)
    seg = datetime.date.today(); m = os.environ.get('GSC_MESYAC') or (seg.replace(day=1) - datetime.timedelta(days=1)).strftime('%Y-%m')
    star = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else SHAPKA
    if not os.environ.get('GSC_MESYAC') and (seg.day < 4 or f'## {m}\n' in star): print('отчёт не нужен'); return
    a, b, pred = mesyac(m); pa, pb, _ = mesyac(pred)
    try: it, pit = zapros(a, b, ()), zapros(pa, pb, ()); (d, dn), (pd, pdn) = razbor(zapros(a, b)), razbor(zapros(pa, pb))
    except urllib.error.HTTPError as e: print('::warning::отчёт за месяц не вышел:', e.code, e.read()[:300]); return
    z = lambda r, k: (r[0][k] if r else 0)
    st = list(csv.DictReader(open(os.path.join(ROOT, 'robot/gsc_status.csv'), encoding='utf-8')))
    vz = sum(x['vzyal'] == 'да' for x in st); proc = round(100 * vz / max(1, len(st)))
    dc, pdc = sum(x[0] for x in dn.values()), sum(x[0] for x in pdn.values())
    t = [f'## {m}', '', f'- Клики {int(z(it, "clicks"))} (в {pred} было {int(z(pit, "clicks"))}), показы {int(z(it, "impressions"))} (было {int(z(pit, "impressions"))}), место {z(it, "position"):.1f}',
         f'- Google взял {vz} из {len(st)} страниц, {proc} %', f'- Клики на денежные страницы: {dc} (было {pdc})']
    top = sorted(dn.items(), key=lambda x: (-x[1][0], -x[1][1]))[:10]
    t += ['', '| Раздел | Клики | Было | Показы | Было |', '|---|---|---|---|---|'] + [f'| {r} | {d[r][0]} | {pd[r][0]} | {d[r][1]} | {pd[r][1]} |' for r in RAZDELY]
    t += ['', 'Денежные страницы, лучшие:'] + [f'- {p}: {c} кликов, {i} показов' for p, (c, i) in top]
    stop = ([f'в индексе {proc} %, меньше 75 %'] if proc < 75 else []) + (['клики на денежные страницы не выросли'] if dc <= pdc else [])
    t += ['', 'Сигналы: ' + ('; '.join(stop) if stop else 'тормозить не надо'), 'Переходы к партнёрам добавить из бота (/sait, /stat) и кабинетов', '']
    star = re.sub(rf'## {m}\n.*?(?=\n## \d{{4}}-|\Z)', '', star, flags=re.S)
    telo = star[len(SHAPKA):].strip()
    open(OUT, 'w', encoding='utf-8').write(SHAPKA + '\n' + '\n'.join(t) + ('\n' + telo + '\n' if telo else '')); print('\n'.join(t))


if __name__ == '__main__': main()

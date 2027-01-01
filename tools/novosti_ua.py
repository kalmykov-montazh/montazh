#!/usr/bin/env python3
"""Украинские новости на сайте: /novosti/ua/<адрес> (решение Евгения 16.12.2026).

Слова Евгения: «на украинском можем выйти в лидеры… не автоматически, чтобы не было как копия,
а каждая статья на каждом языке как отдельная». Поэтому это НЕ дословный перевод страницы:
Claude API (Opus 5.5, бонусные кредиты Ultra, тот же ключ, что у робота perevod_ua) пишет
украинскую версию под украинского читателя из Google: свой заголовок под поиск на украинском,
своё описание, живой украинский текст, те же факты и цифры, плюс «Детальніше / Що робити».

Где хранится: sait/novosti/_data.json, у новости поле «ua_site» {title, desc, paras, more, todo, h}.
h — отпечаток русского текста: если русскую новость дополнили (пришло «Новости сайт»), а ей меньше
2 дней, украинская пишется заново. За один запуск — не больше UA_NEWS_MAX новостей (по умолчанию 8),
свежие первыми, так за несколько часов догоняются и старые.

Запускается из tools/novosti_build.py после русских страниц. Без ключа API просто собирает
страницы из того, что уже есть в _data.json.
"""
import datetime
import hashlib
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SITE = Path(__file__).resolve().parent.parent / 'sait'
NEWS = SITE / 'novosti'
UA = NEWS / 'ua'
BASE = 'https://kalmykovgroup.com'
MONTHS_UA = ['січня', 'лютого', 'березня', 'квітня', 'травня', 'червня', 'липня', 'серпня', 'вересня', 'жовтня', 'листопада', 'грудня']
MONTHS_RU = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']

PRAVILA = """Ты пишешь украинскую версию новости для сайта kalmykovgroup.com (Евгений Калмыков, Валенсия, жизнь в Испании). Читатель — украинец в Испании или тот, кто собирается переехать; он пришёл из поиска Google на украинском.

Это не дословный перевод, а отдельная статья на украинском для этого читателя:
- Заголовок (title) свой, под то, как украинец будет искать это в Google на украинском. В заголовке всегда понятно, что речь об Испании (слово «Іспанія» / «в Іспанії» или испанский город). До 110 знаков, без эмодзи, без кавычек-ёлочек, если без них можно
- desc — 1–2 целых предложения до 155 знаков: о чём новость и кого касается
- Текст — жива українська мова, тем же спокойным голосом, целыми понятными фразами: кого касается, что происходит, при каком условии. Без суржика и русизмов («є», «наступний», «протягом», «брати участь», «вирішити», «відсоток»)
- Факты, цифры, даты, суммы, проценты, названия, аббревиатуры (NIE, TIE, ВНЖ, BOE, DGT, Renfe) — ровно как в оригинале. Ничего не выдумывать, не добавлять новых фактов и советов от себя. Можно перестроить фразу и порядок слов, чтобы звучало естественно по-украински, и пояснить испанский термин парой слов, если в оригинале он без пояснения
- Если в оригинале есть «Подробнее» (more) и «Что делать» (todo) — сделай их тоже, тем же смыслом. Нет — пустые списки
- src — подписи источников: переведи каждую на украинский в том же порядке (названия изданий латиницей не трогать)
- Анти-палево: без пустых связок («дивіться», «а тепер чесно», «і ось головне», «тримайте»), без «не X, а Y», своих кавычек и длинных тире не добавлять, без выводов-открыток, без вопроса к читателю в конце, без точки в конце последнего абзаца
- Кодовые слова для комментариев («Напишите ВНЖ…» и т. п.) и призывы писать в соцсетях из оригинала НЕ переносить: это сайт

Ответ — ТОЛЬКО JSON без markdown:
{"title": "...", "desc": "...", "paras": ["абзац", "абзац"], "more": ["абзац"], "todo": ["пункт"], "src": ["подпись"]}"""


def hesh(it):
    ex = it.get('extra') or {}
    raw = json.dumps([it['title'], it['paras'], ex.get('more'), ex.get('todo')], ensure_ascii=False)
    return hashlib.md5(raw.encode()).hexdigest()[:10]


def ask(it, key):
    ex = it.get('extra') or {}
    src = {'title': it['title'], 'paras': [' '.join(p) for p in it['paras']],
           'more': [' '.join(p) for p in ex.get('more') or []], 'todo': ex.get('todo') or [],
           'src': [n for _, n in ex.get('src') or []]}
    hint = f"\n\nУкраинский заголовок этой новости в Facebook (можно взять за основу, но под поиск сделать лучше): {it['ua']}" if it.get('ua') else ''
    body = json.dumps({'model': os.environ.get('PEREVOD_MODEL', 'claude-opus-5-6'), 'max_tokens': 18000, 'system': PRAVILA,
                       'messages': [{'role': 'user', 'content': json.dumps(src, ensure_ascii=False) + hint}]}).encode()
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=body, headers={
        'x-api-key': key, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    out = json.loads(urllib.request.urlopen(req, timeout=300).read())
    import rashod_ua; rashod_ua.zapisat('ua-sait', os.environ.get('PEREVOD_MODEL', 'claude-opus-5-6'), out)
    text = ''.join(b.get('text', '') for b in out.get('content', []) if b.get('type') == 'text').strip()
    text = re.sub(r'^```(?:json)?|```$', '', text.strip()).strip()
    d = json.loads(text)
    fix = lambda s: re.sub(r'\.$', '', s.strip()) if s else s
    paras = [p.strip() for p in d.get('paras', []) if p.strip()]
    if not d.get('title') or len(' '.join(paras)) < len(' '.join(src['paras'])) * 0.5:
        raise ValueError('слишком короткий ответ')
    if re.search('[ыэъё]', d['title'] + ' '.join(paras)):
        raise ValueError('русские буквы в украинском тексте')
    paras[-1] = fix(paras[-1])
    return {'title': d['title'].strip(), 'desc': d.get('desc', '').strip()[:200],
            'paras': [[p] for p in paras], 'more': [[p] for p in d.get('more', []) if p.strip()],
            'todo': [t.strip() for t in d.get('todo', []) if t.strip()], 'src': [x.strip() for x in d.get('src', [])], 'h': hesh(it)}


def write_ua(data):
    """Пишет украинские версии через API. Возвращает True, если что-то добавилось."""
    key = os.environ.get('ANTHROPIC_API_KEY')
    if not key: return False
    now = datetime.datetime.now(datetime.timezone.utc)
    items = sorted(data.values(), key=lambda x: x['published'], reverse=True)
    todo = []
    for it in items:
        if re.search(r'сеут', it['title'], re.I): continue   # Сеуту на украинский не делаем (правило новостей)
        u = it.get('ua_site')
        age = now - datetime.datetime.fromisoformat(it['published'])
        if not u or (u.get('h') != hesh(it) and age < datetime.timedelta(days=2)):
            todo.append(it)
    n = 0
    for it in todo[:int(os.environ.get('UA_NEWS_MAX', '8'))]:
        try:
            it['ua_site'] = ask(it, key); n += 1
            print('UA новость:', it['slug'])
        except Exception as e:
            print('::warning::UA новость не написалась', it['slug'], e)
    if todo: print(f'UA новости: написано {n}, ждут ещё {max(0, len(todo) - n)}')
    return n > 0


def ua_src(it, u):
    """Источники: подписи с украинского ответа API; если их нет — имя сайта (русские подписи на украинской странице не ставим)."""
    from urllib.parse import urlparse
    src = (it.get('extra') or {}).get('src') or []
    lab = u.get('src') or []
    out = []
    for i, (url, name) in enumerate(src):
        l = lab[i] if i < len(lab) and lab[i] else ''
        if not l or re.search('[ыэъё]', l): l = urlparse(url).netloc.replace('www.', '') or name
        out.append((url, l))
    return out


def human(iso):
    d = datetime.datetime.fromisoformat(iso)
    return f'{d.day} {MONTHS_UA[d.month - 1]} {d.year}'


def build(data):
    """Страницы /novosti/ua/<адрес>, список /novosti/ua/, карта сайта, связь с русскими (hreflang)."""
    import novosti_build as nb
    from novosti_design2 import redesign, redesign_index
    import ua_build
    UA.mkdir(exist_ok=True)
    d = json.loads((SITE / '_i18n' / 'ua.json').read_text(encoding='utf-8'))
    items = [it for it in sorted(data.values(), key=lambda x: x['published'], reverse=True) if it.get('ua_site')]
    keep = {it['slug'] for it in items}
    for f in UA.glob('*.html'):
        if f.stem not in keep and f.name != 'index.html': f.unlink()
    miss_all = []
    for it in items:
        u = it['ua_site']
        x = {**it, 'svc_t': it['title'] + ' ' + it.get('desc', ''), 'title': u['title'], 'desc': u['desc'] or u['paras'][0][0][:152], 'paras': u['paras'],
             'extra': {'more': u.get('more') or [], 'todo': u.get('todo') or [], 'src': ua_src(it, u)}}
        h = redesign(nb.article_html(x))
        h = h.replace(nb.human_date(it['published']) + ' · Евгений Калмыков, Валенсия', human(it['published']) + ' · Євген Калмиков, Валенсія')
        h = h.replace(nb.human_date(it['published']), human(it['published'])).replace('aria-label="Смотреть: ', 'aria-label="Дивитися: ')
        h, miss = ua_build.translate(h, d)
        h = re.sub(r'aria-label="Дивитися: ([^"]*)"', lambda m: 'aria-label="Дивитися: ' + d.get(m.group(1), m.group(1)) + '"', h)
        miss_all += [x for x in miss if not x.startswith('Дивитися: ')]
        url_ru, url_ua = f"{BASE}/novosti/{it['slug']}", f"{BASE}/novosti/ua/{it['slug']}"
        h = h.replace('<html lang="ru"', '<html lang="uk"', 1).replace('"inLanguage": "ru"', '"inLanguage": "uk"')
        h = h.replace(f'<link rel="canonical" href="{url_ru}">', f'<link rel="canonical" href="{url_ua}">')
        h = h.replace(f'content="{url_ru}"', f'content="{url_ua}"').replace(f'"mainEntityOfPage": "{url_ru}"', f'"mainEntityOfPage": "{url_ua}"')
        h = h.replace('href="/gaidy/vnzh-posle-vremennoy-zashchity"', 'href="/gaidy/vnzh-posle-vremennoy-zashchity-ua"')
        h = h.replace('href="/novosti/"', 'href="/novosti/ua/"').replace('content="ru_RU"', 'content="uk_UA"')
        alt = f'<link rel="alternate" hreflang="ru" href="{url_ru}"><link rel="alternate" hreflang="uk" href="{url_ua}">'
        h = h.replace('</head>', alt + '</head>', 1)
        (UA / f"{it['slug']}.html").write_text(h, encoding='utf-8')
        # у русской новости — ссылка на украинскую
        rp = NEWS / f"{it['slug']}.html"
        if rp.exists():
            r = rp.read_text(encoding='utf-8')
            if f'hreflang="uk" href="{url_ua}"' not in r:
                rp.write_text(r.replace('</head>', alt + '</head>', 1), encoding='utf-8')
    if not items:
        print('UA новости на сайте: 0'); return []
    # список украинских новостей
    rows = ''.join(f'<a href="/novosti/ua/{it["slug"]}"><b>{nb.esc(it["ua_site"]["title"])}</b><span>{human(it["published"])}</span></a>' for it in items)
    body = f"""<a class="back" href="/ua">← Головна</a>
<div class="card"><h1>Новини Іспанії українською</h1><p class="date">Житло й оренда, ВНЖ і документи, гроші, закони, транспорт — щодня простими словами</p>
<p style="margin:0 0 12px"><a class="go" href="https://t.me/+Ow5lAwMxPdQ1MjVk" target="_blank" rel="noopener" style="background:#2aa1da">Усі новини в Telegram-каналі</a></p>
<div class="list">{rows or '<p>Незабаром тут будуть новини</p>'}</div></div>"""
    h = redesign_index(nb.page('Новини Іспанії українською — житло, ВНЖ, гроші, закони | Kalmykov Group',
                               'Свіжі новини Іспанії українською простими словами: оренда і ціни на житло, ВНЖ і документи, гроші, закони, транспорт. Щодня',
                               f'{BASE}/novosti/ua/', body))
    h, miss = ua_build.translate(h, d); miss_all += miss
    h = h.replace('<html lang="ru"', '<html lang="uk"', 1).replace('content="ru_RU"', 'content="uk_UA"')
    h = h.replace('</head>', f'<link rel="alternate" hreflang="ru" href="{BASE}/novosti/"><link rel="alternate" hreflang="uk" href="{BASE}/novosti/ua/">' + '</head>', 1)
    (UA / 'index.html').write_text(h, encoding='utf-8')
    ri = NEWS / 'index.html'
    r = ri.read_text(encoding='utf-8')
    if 'hreflang="uk" href="https://kalmykovgroup.com/novosti/ua/"' not in r:
        ri.write_text(r.replace('</head>', f'<link rel="alternate" hreflang="ru" href="{BASE}/novosti/"><link rel="alternate" hreflang="uk" href="{BASE}/novosti/ua/">' + '</head>', 1), encoding='utf-8')
    # карта сайта
    sm = SITE / 'sitemap.xml'; s = sm.read_text(encoding='utf-8')
    s = re.sub(r'\s*<url><loc>https://kalmykovgroup\.com/novosti/ua/[^<]*</loc>.*?</url>', '', s)
    add = f'\n  <url><loc>{BASE}/novosti/ua/</loc><lastmod>{items[0]["published"][:10] if items else "2026-12-16"}</lastmod></url>'
    add += ''.join(f'\n  <url><loc>{BASE}/novosti/ua/{it["slug"]}</loc><lastmod>{it["published"][:10]}</lastmod></url>' for it in items)
    s = re.sub(r'\s*</urlset>\s*$', '', s) + add + '\n</urlset>\n'
    sm.write_text(s, encoding='utf-8')
    miss_all = [m for m in dict.fromkeys(miss_all) if re.search('[ыэъё]', m)]
    if miss_all: print('UA новости — подписи без перевода:', miss_all[:20])
    print('UA новости на сайте:', len(items))
    return miss_all


if __name__ == '__main__':
    data = json.loads((NEWS / '_data.json').read_text(encoding='utf-8'))
    if write_ua(data):
        (NEWS / '_data.json').write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    build(data)

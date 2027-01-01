#!/usr/bin/env python3
# Новости на сайте kalmykovgroup.com/novosti/ (решение Евгения 13.11.2026: «делай новости… это основной трафик»).
# Источник — файлы новостных задач «000 ДД.ММ тема.txt» (папки «Новости утро/день/вечер», «Длинные», «Опубликовано»).
# Запуск: novosti_build.py <папка со скачанными .txt> <файл со списком имён из «На удаление»>
# Делает: sait/novosti/<slug>.html, sait/novosti/index.html, блок «Свежие новости» на главной, sitemap.xml,
# и _ссылки_новостей.txt (имя файла → адрес статьи) на Диск + копия sait/novosti/ssylki.txt на сайте (её читает задача комментариев).
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from novosti_design2 import redesign, redesign_index
import shutil
import json, re, sys, html, datetime, zoneinfo, urllib.parse
from pathlib import Path
DRIVE = ''  # 23.11.2026: Travelpayouts Drive ОТКЛЮЧЁН — перекидывал людей на Яндекс Путешествия (Targeted Offers). Не возвращать

SITE = Path(__file__).resolve().parent.parent / 'sait'
NEWS = SITE / 'novosti'
DATA = NEWS / '_data.json'
BASE = 'https://kalmykovgroup.com'
TZ = zoneinfo.ZoneInfo('Europe/Madrid')
MONTHS = ['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря']
TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюяіїєґ',
  ['a','b','v','g','d','e','e','zh','z','i','y','k','l','m','n','o','p','r','s','t','u','f','h','ts','ch','sh','sch','','y','','e','yu','ya','i','yi','ye','g']))
NAME_RE = re.compile(r'(?:^|\s)000 (\d{2})\.(\d{2}) (.+)\.txt$')
STAMP_RE = re.compile(r'^(\d{4})-(\d{2})-(\d{2})[ _](\d{2})[-:.]?(\d{2})')

def srez_169(w, h):
    """Рамка 16:9 из фото w×h. 24.12.2026 (Евгений, совещание с GPT и Muse): вертикальное режем на 40% сверху, лица и дома вверху, внизу асфальт"""
    nh = int(w * 9 / 16)
    if nh > h:
        nw = int(h * 16 / 9); l = (w - nw) // 2
        return (l, 0, l + nw, h)
    t = int((h - nh) * 0.4)
    return (0, t, w, t + nh)


def slugify(s):
    s = ''.join(TR.get(c, c) for c in s.lower())
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s[:60].strip('-') or 'novost'

def key_of(name):
    m = NAME_RE.search(name)
    return f'{m.group(1)}.{m.group(2)} {m.group(3).strip()}' if m else None

def year_for(dd, mm, now):
    y = now.year
    if mm == 12 and now.month == 1: y -= 1
    if mm == 1 and now.month == 12: y += 1
    return y

def clean_title(s):
    s = re.sub(r'^[^\w«"]+', '', s.strip())   # эмодзи и мигалка в начале
    return s.rstrip('.').strip()

# 23.12.2026: «ссылка в первом комментарии» — это про Facebook. На сайте и в Telegram-канале (он берёт тексты отсюда же)
# такого комментария нет, 11 новостей так и вышли. Рекламный абзац канала экономики убираем целиком, у остальных — только эту фразу.
_FC = r'(?:перв(?:ом|ый)|перш(?:ому|ий))\s+ком+ентар\w*'
def bez_fc(paras):
    out = []
    for p in paras:
        ls = []
        for l in p:
            if not re.search(_FC, l, re.I): ls.append(l); continue
            if re.match(r'\s*(?:Такие новости про деньги|Такі новини про гроші)', l): continue
            l = ' '.join(x for x in re.split(r'(?<=[.!?…])\s+', l) if not re.search(_FC, x, re.I)
                         or (re.sub(r'\s*[,;—-]\s*(?:а\s+)?(?:ссылк|посилан|она\b|вона\b|он\b)[^,;.!?]*' + _FC, '', x, flags=re.I) != x and not re.match(r'\s*(?:ссылк|посилан)', x, re.I))
                         )
            l = re.sub(r'\s*[,;—-]\s*(?:а\s+)?(?:ссылк|посилан|она\b|вона\b|он\b)[^,;.!?]*' + _FC, '', l, flags=re.I).strip()
            if l: ls.append(l)
        if ls: out.append(ls)
    return out

def opechatki(t):
    """24.12.2026: файлы новостей с Диска читаются каждый запуск, поэтому правка готовой страницы затиралась. Чиним на входе."""
    return t.replace('екотрибутивн', 'еконтрибутивн')


def parse(text):
    text = opechatki(text)
    lines = text.replace('\r\n', '\n').replace('﻿', '').split('\n')
    meta, i = {}, 0
    while i < len(lines) and (lines[i].startswith('@') or not lines[i].strip()):
        if lines[i].startswith('@') and ':' in lines[i]:
            k, v = lines[i][1:].split(':', 1); meta[k.strip()] = v.strip()
        i += 1
    body = lines[i:]
    # @threads+ и всё после — не для сайта
    for j, l in enumerate(body):
        if l.strip().startswith('@threads+'): body = body[:j]; break
    body = [l for l in body if not l.startswith('@')]
    head = body[0].strip() if body else ''
    paras, cur = [], []
    for l in body[1:]:
        if l.strip(): cur.append(l.strip())
        elif cur: paras.append(cur); cur = []
    if cur: paras.append(cur)
    return meta, head, paras

def esc(s): return html.escape(s, quote=True)

def save_ua_titles(m):
    # 26.11.2026: общий словарь украинских заголовков новостей и статей (читает tools/ua_build.py)
    if not m: return
    p = Path(__file__).resolve().parent.parent / 'sait' / '_i18n' / 'ua-titles.json'
    d = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
    if all(d.get(k) == v for k, v in m.items()): return
    d.update(m); p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')

def ua_titles_api(items):
    """Переводит заголовки без 'ua' через Claude API. Возвращает True, если что-то добавилось"""
    import os, urllib.request
    key = os.environ.get('ANTHROPIC_API_KEY')
    todo = [it for it in items if not it.get('ua')]
    if not key or not todo: return False
    num = '\n'.join(f'{i+1}. {it["title"]}' for i, it in enumerate(todo))
    prompt = ('Переведи заголовки новостей про Испанию с русского на украинский: жива українська мова, без суржика і русизмів, '
              'дати («6 декабря:») теж перекласти («6 грудня:»), числа, відсотки, назви і абревіатури (ВНЖ, NIE, TIE, DGT) не міняти, нічого не додавати. '
              'Відповідь — тільки рядки у форматі «номер. переклад», стільки ж рядків, скільки заголовків.\n\n' + num)
    body = json.dumps({'model': os.environ.get('PEREVOD_MODEL', 'claude-opus-5-6'), 'max_tokens': 16000,
                       'messages': [{'role': 'user', 'content': prompt}]}).encode()
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=body, headers={
        'x-api-key': key, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    out = json.loads(urllib.request.urlopen(req, timeout=120).read())
    import rashod_ua; rashod_ua.zapisat('ua-zagolovki', os.environ.get('PEREVOD_MODEL', 'claude-opus-5-6'), out)
    text = ''.join(b.get('text', '') for b in out.get('content', []))
    got = {}
    for line in text.splitlines():
        m = re.match(r'\s*(\d+)[.)]\s*(.+)', line)
        if m: got[int(m.group(1))] = m.group(2).strip()
    n = 0
    for i, it in enumerate(todo):
        t = got.get(i + 1)
        if t and len(t) < 300: it['ua'] = t; n += 1
    print('украинских заголовков через API:', n, 'из', len(todo))
    return n > 0

def parse_extra(text):
    """Файл «Новости сайт/ДД.ММ тема.txt»: разделы @что делать: / @подробнее: / @источники: (строки «ссылка | название»)"""
    text = opechatki(text)
    sec, out = None, {'todo': [], 'more': [], 'src': []}
    cur = []
    def flush():
        if sec == 'more' and cur: out['more'].append(cur[:])
    for l in text.replace('\r\n', '\n').replace('\ufeff', '').split('\n'):
        t = l.strip()
        low = t.lower()
        if low.startswith('@ua:'): continue   # 26.11.2026: украинский заголовок — не текст статьи
        if low.startswith('@телеграм'): flush(); cur = []; sec = 'tg'; continue   # 26.12.2026: свой текст для Telegram-канала, первая строка — заголовок
        if low.startswith('@что делать'): flush(); cur = []; sec = 'todo'; continue
        if low.startswith('@подробнее'): flush(); cur = []; sec = 'more'; continue
        if low.startswith('@источники'): flush(); cur = []; sec = 'src'; continue
        if not t:
            flush(); cur = []; continue
        if sec == 'tg': out.setdefault('tg', []).append(t); continue
        if sec == 'todo': out['todo'].append(t.lstrip('-•–— ').strip())
        elif sec == 'more': cur.append(t)
        elif sec == 'src':
            url, _, name = t.partition('|')
            url = url.strip()
            if url.startswith('http'): out['src'].append([url, name.strip() or urllib.parse.urlparse(url).netloc])
    flush()
    return out if any(out.values()) else None

CSS = """*{box-sizing:border-box}body{margin:0;background:#eef1f5;color:#16233a;font:17px/1.7 Manrope,Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
.w{max-width:760px;margin:0 auto;padding:20px 16px 90px}a{color:#2f6fd6}
.back{display:inline-block;margin-bottom:14px;font-weight:700;text-decoration:none}
.card{background:#fff;border-radius:20px;padding:26px;box-shadow:0 2px 10px rgba(22,41,74,.07);margin-bottom:16px}
h1{font-size:28px;line-height:1.25;color:#16294a;margin:0 0 8px}h2{font-size:20px;color:#16294a;margin:0 0 10px}
.date{color:#5f6b7a;font-size:14px;margin:0 0 18px}.card p{margin:0 0 16px}.card p:last-child{margin:0}
.go{display:flex;justify-content:center;align-items:center;gap:8px;background:#ff6b4a;color:#fff;font-weight:700;text-decoration:none;border-radius:14px;padding:15px;font-size:16px;box-shadow:0 5px 0 #c94a2f;margin-top:14px}
.list a{display:block;text-decoration:none;color:#16233a;padding:14px 0;border-bottom:1px solid #dde3ea}.list a:last-child{border:0}
.list b{display:block;color:#16294a;font-size:17px;line-height:1.35}.list span{color:#5f6b7a;font-size:13px}
.note{font-size:13px;color:#64707b}.card h2{margin:24px 0 10px}.card ol,.card ul{margin:0 0 16px;padding-left:22px}.card li{margin:6px 0}.src{font-size:15px}
.yt{position:relative;display:block;width:100%;border:0;padding:0;border-radius:16px;overflow:hidden;background:#000;cursor:pointer;aspect-ratio:16/9;font:inherit;text-align:left}
.yt img{width:100%;height:100%;object-fit:cover;display:block;opacity:.85}
.yt b{position:absolute;left:0;right:0;bottom:0;padding:26px 14px 12px;color:#fff;font-size:15px;line-height:1.35;background:linear-gradient(transparent,rgba(0,0,0,.8))}
.yt .play{position:absolute;left:50%;top:45%;width:64px;height:44px;margin:-22px 0 0 -32px;border-radius:12px;background:#f00}
.yt .play::after{content:"";position:absolute;left:26px;top:13px;border-left:16px solid #fff;border-top:9px solid transparent;border-bottom:9px solid transparent}
.yt iframe{width:100%;height:100%;border:0;display:block}
.card>h2:first-child{margin-top:0}
@media (max-width:600px){h1{font-size:23px}.card{padding:18px}}"""

# 16.11.2026: под каждой новостью — лонг по теме (часы просмотра YouTube для монетизации).
# Первое совпадение по ключам в заголовке и тексте; иначе — «Год жизни в Испании с нуля».
VIDEOS = [
    (('врач', 'медицин', 'больниц', 'лекарств', 'аптек', 'sip', 'пациент'), '6a1WSjx0vUY', 'Медицина в Испании 2026: сколько платить за лекарства и врача'),
    (('временную защит', 'временной защит', 'временная защит', 'внж', 'nie', 'tie', 'беженц', 'украинц', 'резиденц', 'extranjer'), 'C5Y5ka8njw8', 'Временная защита → ВНЖ на 4 года и ПМЖ: все пути'),
    (('аренд', 'съём', 'съем', 'квартир', 'жиль', 'залог', 'депозит', 'арендатор', 'хозя', 'собственник', 'ипотек'), 'aDXC1UsvBhI', 'Штрафы и аренда в Испании: 3000 € за ошибку'),
    (('штраф', 'dgt', 'дорожн', 'на дорог', 'водител', 'машин', 'авто', 'полици', 'парков', 'бензин', 'топлив'), 'GFh4QCWANTo', '15 штрафов в Испании, о которых узнают слишком поздно'),
    (('город', 'климат', 'погод', 'переезд', 'где жить', 'жара', 'холод', 'зим'), 'G_K6PE4DJ90', 'Где жить в Испании: климат и аренда в 15 городах'),
]
VIDEO_DEFAULT = ('sMPqoMeQARg', 'Год жизни в Испании с нуля: язык, документы, работа, школа')

# 17.11.2026: под видео — строка «Подробно — в гайде» (бесплатные гайды с PDF, kalmykovgroup.com/gaidy/)
GUIDES = {
    'C5Y5ka8njw8': ('vnzh-posle-vremennoy-zashchity', 'ВНЖ после временной защиты'),
    'aDXC1UsvBhI': ('lovushki-arendy-v-ispanii', 'Ловушки аренды в Испании'),
    'GFh4QCWANTo': ('shtrafy-v-ispanii', 'Штрафы в Испании'),
    'G_K6PE4DJ90': ('gde-zhit-v-ispanii-klimat-i-arenda', 'Где жить в Испании: климат и аренда'),
}

def guide_html(vid):
    g = GUIDES.get(vid)
    if not g: return ''
    return f'<p class="note" style="margin-top:12px">Подробно и с PDF — в бесплатном гайде <a href="/gaidy/{g[0]}">«{esc(g[1])}»</a></p>'

def pick_video(it):
    text = (it['title'] + ' ' + ' '.join(' '.join(p) for p in it['paras'])).lower()
    title = it['title'].lower()
    for keys, vid, name in VIDEOS:      # сначала по заголовку
        if any(k in title for k in keys): return vid, name
    for keys, vid, name in VIDEOS[:4]:  # потом по тексту (климат/города — только по заголовку)
        if any(k in text for k in keys): return vid, name
    return VIDEO_DEFAULT

YT_JS = """<script>document.querySelectorAll('.yt').forEach(function(b){b.addEventListener('click',function(){b.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+b.dataset.id+'?autoplay=1&rel=0" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen title="YouTube"></iframe>'},{once:true})});</script>"""

def wa(text):
    return 'https://wa.me/34624916605?text=' + urllib.parse.quote(text)

def page(title, desc, canon, body, extra=''):
    return f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta property="og:url" content="{canon}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#0a0a0d">
<script src="/pwa.js" defer></script>
<style>{CSS}</style>{extra}{DRIVE}<link rel="stylesheet" href="/kg-pages.css?v=1"></head>
<body><div class="w">
{body}
</div></body></html>
"""

def human_date(iso):
    d = datetime.datetime.fromisoformat(iso)
    return f'{d.day} {MONTHS[d.month-1]} {d.year}'

# 22.11.2026: строка с услугой по теме новости (как в Telegram-канале и комментариях Facebook) — через наши короткие ссылки /go/<услуга>
SVC = [
    # 17.12.2026 (совещание Claude, GPT, Muse; решение Евгения): в конце каждой новости одна понятная кнопка по теме.
    # Сначала главные деньги: ВНЖ и юристы, ипотека, растаможка, школы, свет; потом остальное как было
    (r'временн\S* защит|\bвнж\b|вид на жительство|резиденц|arraigo|арайго|гражданств|\bnie\b|\btie\b|миграцион|экстранхер|депорт|регуляриз|налог\S* декларац|декларац\S* (о доход|по налог)|\brenta\b|автоном|аутоном', 'yuristy', 'Бесплатная консультация юриста: ВНЖ, временная защита, налоги'),
    (r'ипотек|euribor|евribor|евribор|евро?ибор|покупк\S* (квартир|жиль|дом)|купить (квартир|жиль|дом)|цен\S* на жиль', 'ipoteka', 'Ипотека в Испании: брокер сравнит банки за вас'),
    (r'растамож|перерегистр|номер\S* (на машин|авто)|ввоз\S* (машин|авто)|обмен\S* прав|водительск\S* прав', 'rastamozhka', 'Растаможка авто и обмен прав под ключ'),
    (r'испанск\S* язык|курс\S* испанск|языков\S* школ|\bdele\b|студенческ\S* виз|учебн\S* виз', 'shkoly', 'Курсы испанского в Валенсии: выбрать школу'),
    (r'электричеств|сч[её]т\S* за свет|тариф\S* (на свет|электр)|цен\S* на свет|\bгаз\S*\b.{0,20}(тариф|сч[её]т|цен)|iberdrola|endesa|naturgy', 'iberdrola', 'Свет и газ дешевле: сравните свой счёт с тарифами Iberdrola'),
    (r'фальяс|фалья|масклет|fallas|falles', 'falyas', 'Отели на Фальяс в Валенсии, 15–20 марта'),   # 18.12.2026, убрать после 19.03.2027
    (r'распродаж|скидк|rebajas|чёрн\S* пятниц|черн\S* пятниц|подар', 'amazonofertas', 'Скидки дня на Amazon Испании'),
    (r'(отмен|задерж)\S*.{0,15}(рейс|вылет)|забаст\S*.{0,40}(аэропорт|авиа|пилот|ryanair|vueling|iberia)', 'kompensaciya', 'Задержали или отменили рейс — проверьте, положена ли компенсация'),
    # 13.12.2026 (Евгений): всё про деньги, перевод из Украины, крипту и наличные — плашка Даниила (перевод денег в Испанию)
    (r'легализац\S* (денег|средств|капитал|сбережен|доход|накоплен|крипт)|происхожден\S* (денег|средств)|перевести деньги|перевод\S* денег|ввоз\S* денег|завести деньги|крипт|биткоин|стейбл|usdt|наличн\S* (денег|деньг|евро|доллар)|сбережени|отмыван|блокир\S* сч[её]т', 'legalizaciya', 'Перевод денег из Украины в Испанию с документами для банка'),
    # 13.12.2026: управление квартирой — Сергей и Кристина
    (r'сда[тюёв]\S* квартир|туристическ\S* (квартир|лиценз|аренд)|посуточн', 'upravlenie', 'Сдаёте квартиру в Валенсии? Возьмём в управление'),
    # 13.12.2026: мебель — Владимир Гой (форма kalmykovgroup.com/mebel/)
    (r'мебел|кухн\S* на заказ|шкаф|гардероб', 'mebel', 'Кухни и шкафы на заказ в Валенсии'),
    # 13.12.2026: Эмираты и Дубай — Яна (форма kalmykovgroup.com/oae/)
    (r'эмират|\bоаэ\b|дуба[йея]|абу.даби|шарджа', 'oae', 'Квартира в Дубае и Эмиратах: подбор под ваш бюджет'),
    (r'рейс|самол[её]т|аэропорт|авиа|лоукост|ryanair|vueling|iberia|wizz', 'bilety', 'Дешёвые авиабилеты из Испании'),
    # 02.12.2026 (Евгений): автобусы НЕ ставим нигде (Unitiki открывает Москву), пока не договоримся с нормальным европейским перевозчиком (KLR Bus, FlixBus) — тогда вернуть
    # (r'поезд|железн|электрич|автобус|renfe|\bave\b', 'avtobus', 'Билеты на автобусы по Испании и Европе'),
    (r'машин|авто|водител|дтп|\bdgt\b|прав[ао]? |бензин|трасс|itv|парков', 'avto', 'Аренда авто по Испании и Европе'),
    (r'(снять|сдать|продать|продаж\S*|аренд\S*) (квартир|жиль)', 'zhile', 'Снять, сдать, купить или продать квартиру в Валенсии'),   # 21.12.2026 Сергей
    (r'аренд|арендатор|жил[её]ц|жильц|хозяин\S* квартир|залог', 'razbor', 'Разбор договора аренды — 80 €'),   # 17.12.2026
    (r'страхов|аренд|квартир|жиль|ипотек|хозяин|жилец|недвижим|окупас|комунидад', 'strahovka', 'Страховка квартиры, здоровья, жизни — напишите специалисту'),
    (r'роуминг|мобильн|связь|интернет|сим-карт|\besim\b', 'simbye', 'eSIM −15% по промокоду KALMYKOV — интернет в поездке'),
    (r'отпуск|турист|туризм|отел|путешеств|праздник|пасх|рождеств', 'oteli', 'Отели по всему миру'),
    # 18.12.2026 («да» Евгения: где реклама вяжется по смыслу, ставим): темы, у которых раньше была случайная плашка
    (r'\bairbnb\b', 'upravlenie', 'Сдаёте квартиру в Валенсии? Возьмём в управление'),
    (r'\bсобак|\bкошк|\bкошек|питом|ветеринар', 'petplan', 'Страховка для собаки или кошки'),
    (r'полный бак|полного бака|дизел|топлив|заправк', 'avto', 'Аренда авто по Испании и Европе'),
    (r'ецб.{0,60}ставк|ставк.{0,60}ецб|европейск\S* центральн\S* банк.{0,60}ставк', 'ipoteka', 'Ипотека в Испании: брокер сравнит банки за вас'),
    (r'очеред\S* (на операци|к врач)|поликлиник|государственн\S* больниц', 'strahovka', 'Страховка квартиры, здоровья, жизни — напишите специалисту'),
    (r'легальн\S* прожив|легализац', 'yuristy', 'Бесплатная консультация юриста: ВНЖ, временная защита, налоги'),
    (r'помидор|овощ|ягод|фрукт', 'talkual', 'Фрукты и овощи с фермы'),
    (r'длинн\S* выходн|выходн\S* подряд|\bкаток\b', 'oteli', 'Отели по всему миру'),
]
# 23.11.2026 (Евгений): кнопка как на главной — чёрный глянец, золотая надпись и золотая окантовка, без эмодзи;
# «Реклама» — маленькими буквами внизу страницы (SVC_NOTE в строке .note), а не у кнопки
SVC_STYLE = ('display:flex;justify-content:center;align-items:center;gap:10px;background:linear-gradient(180deg,#2b2b2b,#0c0c0c);'
             'color:#ffcf40;border:2px solid #d4a24c;border-radius:14px;padding:15px 18px;font-weight:800;font-size:16px;'
             'text-decoration:none;text-align:center;box-shadow:0 6px 16px rgba(0,0,0,.25)')
SVC_NOTE = '<br><span style="font-size:11px;color:#8a94a0">Реклама. Ссылка на сервис партнёрская, для вас цена такая же, как на его сайте</span>'
def svc_card(key, label):
    return f'<div class="card"><a href="/go/{key}" rel="sponsored noopener" style="{SVC_STYLE}">{esc(label)} <span style="color:#d4a24c">→</span></a></div>\n'
# 18.12.2026: под новостями о смерти и трагедиях рекламы нет совсем (novosti_design2.redesign видит метку NO_AD)
NO_AD = '<!--bez-reklamy-->'
NO_AD_RX = re.compile(r'\b(умер(ла|ли)?|скончал\S*|погиб\S*|жертв\S*|траур\S*|теракт\S*|убит\S*|убийств\S*|похорон\S*|смерт\S* близк\S*)\b', re.I)
def svc_html(it):
    # svc_t — русские заголовок и описание: украинская страница берёт ту же тему, слова для поиска здесь русские
    t = (it.get('svc_t') or it['title'] + ' ' + it.get('desc', '')).lower()
    if NO_AD_RX.search(t): return NO_AD
    for rx, key, label in SVC:
        if re.search(rx, t):
            return svc_card(key, label)
    return ''

def article_html(it):
    paras = ''.join('<p>' + '<br>'.join(esc(x) for x in p) + '</p>' for p in it['paras'])
    ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": it['title'][:110],
          "datePublished": it['published'], "dateModified": it['published'], "inLanguage": "ru",
          "image": [f'{BASE}/og.jpg'], "mainEntityOfPage": f"{BASE}/novosti/{it['slug']}",
          "author": {"@type": "Person", "name": "Ievgen Kalmykov", "alternateName": "Евгений Калмыков", "url": BASE + '/'},
          "publisher": {"@type": "Organization", "name": "Kalmykov Group", "url": BASE + '/',
                        "logo": {"@type": "ImageObject", "url": f'{BASE}/favicon.svg'}},
          "description": it['desc']}
    extra = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    ex = it.get('extra') or {}
    if ex.get('more'):
        paras += '<h2>Подробнее</h2>' + ''.join('<p>' + '<br>'.join(esc(x) for x in p) + '</p>' for p in ex['more'])
    if ex.get('todo'):
        paras += '<h2>Что делать</h2><ol>' + ''.join(f'<li>{esc(x)}</li>' for x in ex['todo']) + '</ol>'
    if ex.get('src'):
        paras += '<h2>Источники</h2><ul class="src">' + ''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener nofollow">{esc(n)}</a></li>' for u, n in ex['src']) + '</ul>'
    vid, vname = pick_video(it)
    svc = svc_html(it)
    body = f"""<a class="back" href="/novosti/">← Все новости Испании</a>
<article class="card"><h1>{esc(it['title'])}</h1><p class="date">{human_date(it['published'])} · Евгений Калмыков, Валенсия</p>
<p style="margin:0 0 14px"><a class="go" href="https://t.me/+ulrttlJoXAM0ZWM8" target="_blank" rel="noopener" style="background:#2aa1da">📰 Новости Испании каждый день — в Telegram</a></p>
{paras}</article>
{svc}<div class="card"><h2>Видео по теме</h2><button type="button" class="yt" data-id="{vid}" aria-label="Смотреть: {esc(vname)}"><img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy"><span class="play"></span><b>{esc(vname)}</b></button>{guide_html(vid)}</div>
<div class="card"><h2>Нужна помощь в Испании?</h2><p>Переход с временной защиты на ВНЖ, проверенные юристы, ипотека, страховка, билеты и отели. Напишите, что у вас за ситуация</p>
<a href="{wa('Здравствуйте! Пишу с сайта, после новости «' + it['title'][:80] + '»')}" target="_blank" rel="noopener" style="{SVC_STYLE};margin-top:14px">Написать в WhatsApp</a></div>
<p class="note"><a href="https://t.me/+ulrttlJoXAM0ZWM8" target="_blank" rel="noopener">Новости Испании каждый день — в Telegram-канале</a> · <a href="https://t.me/+-fJO1lCefBRiN2Fk" target="_blank" rel="noopener">Экономика и цены Испании — отдельный канал</a> · <a href="/">kalmykovgroup.com</a> · все соцсети и проверенные специалисты{SVC_NOTE if svc else ''}</p>
{YT_JS}"""
    if it.get('img'):   # 17.11.2026: фото из Facebook — вверху статьи и в превью соцсетей и Telegram
        body = body.replace(f"<article class=\"card\"><h1>", f"<article class=\"card\"><img src=\"{it['img']}\" alt=\"\" style=\"width:100%;border-radius:12px;margin:0 0 14px;display:block\" loading=\"lazy\"><h1>", 1)
    html_ = page(it['title'] + ' — новости Испании', it['desc'], f"{BASE}/novosti/{it['slug']}", body, extra)
    if it.get('img'):
        # 06.12.2026: для Google Discover — широкое фото 1200×675 в превью и в разметке (если есть), вертикальное — вторым
        wide = f"/novosti/img-wide/{it['slug']}.jpg"
        if (NEWS / 'img-wide' / f"{it['slug']}.jpg").exists():
            html_ = html_.replace(f'content="{BASE}/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">', f'content="{BASE}{wide}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="675">')
            html_ = html_.replace(f"\"image\": [\"{BASE}/og.jpg\"]", f"\"image\": [\"{BASE}{wide}\", \"{BASE}{it['img']}\"]")
        else:
            html_ = html_.replace(f'content="{BASE}/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">', f'content="{BASE}{it["img"]}">')
            html_ = html_.replace(f"\"image\": [\"{BASE}/og.jpg\"]", f"\"image\": [\"{BASE}{it['img']}\"]")
    return html_

def index_html(items):
    rows = ''.join(f'<a href="/novosti/{it["slug"]}"><b>{esc(it["title"])}</b><span>{human_date(it["published"])}</span></a>' for it in items)
    body = f"""<a class="back" href="/">← Евгений Калмыков · главная</a>
<div class="card"><h1>Новости Испании</h1><p class="date">Жильё, аренда, ВНЖ и документы, деньги, транспорт — каждый день простыми словами</p>
<p style="margin:0 0 12px"><a class="go" href="https://t.me/+Ow5lAwMxPdQ1MjVk" target="_blank" rel="noopener" style="background:#2aa1da">Все новости в Telegram-канале</a></p>
<p style="margin:0 0 12px"><a class="go" href="https://t.me/+_gxh2mNrs7c3NmRk" target="_blank" rel="noopener" style="background:#2aa1da">Экономика и цены Испании — в Telegram</a></p>
<div class="list">{rows or '<p>Скоро здесь будут новости</p>'}</div></div>"""
    return page('Новости Испании — жильё, ВНЖ, деньги, законы | Евгений Калмыков',
                'Свежие новости Испании простыми словами: аренда и цены на жильё, ВНЖ и документы, деньги, законы, транспорт. Каждый день',
                f'{BASE}/novosti/', body)

def update_home(items):
    p = SITE / 'index.html'
    s = p.read_text(encoding='utf-8')
    a, b = '<!--novosti-->', '<!--/novosti-->'
    # 29.12.2026: новый вид главной — робот меняет только 3 заголовка, рамка, «Все →» и ссылка на Telegram стоят в самой странице
    rows = ''.join(f'<li><a href="/novosti/{it["slug"]}">{esc(it["title"])}</a></li>' for it in items[:3])
    block = f'{a}<ul>{rows}</ul>{b}'
    if a in s:
        s = re.sub(re.escape(a) + '.*?' + re.escape(b), lambda m: block, s, flags=re.S)
    elif items: print('на главной нет метки <!--novosti--> — новости туда не встали')
    p.write_text(s, encoding='utf-8')

def update_sitemap(items):
    p = SITE / 'sitemap.xml'
    s = p.read_text(encoding='utf-8')
    s = re.sub(r'\s*<url><loc>https://kalmykovgroup\.com/novosti/[^<]*</loc>.*?</url>', '', s)
    add = f'\n  <url><loc>{BASE}/novosti/</loc><lastmod>{items[0]["published"][:10] if items else "2026-11-13"}</lastmod></url>'
    add += ''.join(f'\n  <url><loc>{BASE}/novosti/{it["slug"]}</loc><lastmod>{it["published"][:10]}</lastmod></url>' for it in items)
    s = re.sub(r'\s*</urlset>\s*$', '', s)  # 21.11.2026: строка /montazh/ шла вплотную к </urlset> — новости в карту не попадали
    s = s + add + '\n</urlset>\n'
    p.write_text(s, encoding='utf-8')

# 17.11.2026: фото новости — то же, что робот поставил в Facebook. Робот пишет в журнал строку
# «ТЕКСТ … «<первые 50 знаков заголовка>» | фото: <имя>», фото после выхода лежит в «Брокер/Посты/Фото/использованные».
# Workflow кладёт хвост журнала в zhurnal.txt; здесь находим имя фото и копируем его (rclone) в sait/novosti/img/<slug>.jpg.
import subprocess
LOG_RE = re.compile(r'ТЕКСТ \S+ \S+ «(.+)» \| фото: (.+?) →')
def _norm(s): return re.sub(r'[^0-9a-zа-яё]+', '', clean_title(s).lower())
# 29.12.2026: новость мимо Facebook («Новости канал») раньше ждала фото из Facebook 4 часа. Берём фото сами, только спокойные виды:
# все метки фото должны быть из этого списка, поэтому люди, лица, реклама, магазины, Украина и праздники сюда не попадают
FOTO_MOZHNO = {'валенсия', 'испания', 'город', 'улица', 'архитектура', 'площадь', 'день', 'небо', 'пальмы', 'деревья', 'история',
               'море', 'набережная', 'закат', 'природа', 'горы', 'парк', 'транспорт', 'дорога', 'ночь'}
def foto_dlya_kanala(tags, est, tema, zanyato):
    hochu = [t.strip().lower() for t in re.split(r'[,;]', tema or '') if t.strip()]
    best = None
    for n in sorted(est):
        t = set(tags.get(n) or [])
        if n in zanyato or not t or not t <= FOTO_MOZHNO or not t & {'город', 'улица', 'архитектура', 'площадь', 'море', 'природа', 'горы', 'транспорт'}: continue
        s = sum(4 - min(i, 3) for i, h in enumerate(hochu) if h in t) + ('день' in t) + ('город' in t) * .5 - ('ночь' in t)
        if best is None or s > best[0]: best = (s, n)
    return best and best[1]

def foto_kanal(data, src_dir, spisok='kanal.txt'):
    """Отмечает новости из «Новости канал» и находит им фото. Имя → в пары для attach_photos, оригинал уезжает в «использованные», как у публикатора"""
    if not Path(spisok).exists(): return []
    F, pairs = 'montazh:Брокер/Посты/Фото', []
    nado = [(k, n) for n in Path(spisok).read_text(encoding='utf-8').splitlines() if (k := key_of(n.strip())) in data and not data[k].get('img')]
    if not nado: return []
    try:
        run = lambda *c: subprocess.run(['rclone', *c], check=True, capture_output=True, text=True, timeout=120).stdout
        tags = json.loads(run('cat', F + '/_темы фото.json'))
        est = [x for x in run('lsf', F, '--files-only').splitlines() if x.lower().endswith(('.jpg', '.jpeg'))]
        zan = {it.get('photo') for it in data.values()}
        for k, n in nado:
            f = Path(src_dir) / n.strip()
            tema = parse(f.read_text(encoding='utf-8', errors='replace'))[0].get('фото-тема', '') if f.exists() else ''
            ph = foto_dlya_kanala(tags, est, tema, zan)
            if not ph: print('для канала фото не нашлось', k); continue
            run('moveto', f'{F}/{ph}', f'{F}/использованные/{ph}')
            zan.add(ph); pairs.append((_norm(data[k]['title']), ph)); print('фото для канала', k, '←', ph)
    except Exception as e: print('фото для канала:', str(e)[:160])
    return pairs

def attach_photos(data, zhurnal='zhurnal.txt', svoi=()):
    if not Path(zhurnal).exists() and not svoi: return False
    pairs = []
    for line in (Path(zhurnal).read_text(encoding='utf-8', errors='replace').splitlines() if Path(zhurnal).exists() else []):
        m = LOG_RE.search(line)
        if m: pairs.append((_norm(m.group(1)), m.group(2).strip()))
    pairs += svoi
    changed = False
    (NEWS / 'img').mkdir(exist_ok=True)
    for it in data.values():
        if it.get('img'): continue
        t = _norm(it['title'])
        name = next((ph for head, ph in reversed(pairs) if len(head) >= 15 and (t.startswith(head[:40]) or (len(t) >= 25 and head.startswith(t[:40])))), None)
        if not name: continue
        out = NEWS / 'img' / f"{it['slug']}.jpg"
        try:
            subprocess.run(['rclone', 'copyto', f'montazh:Брокер/Посты/Фото/использованные/{name}', '/tmp/ph_src'], check=True, timeout=120)
            try:
                from PIL import Image, ImageOps
                im = ImageOps.exif_transpose(Image.open('/tmp/ph_src')).convert('RGB')
                im.thumbnail((1200, 1200))
                im.save(str(out), 'JPEG', quality=82, optimize=True)
            except Exception as e2:
                print('сжать не вышло, кладу как есть:', str(e2)[:80])
                shutil.copyfile('/tmp/ph_src', str(out))
            it['img'] = f"/novosti/img/{it['slug']}.jpg"; it['photo'] = name; changed = True
            # 17.11.2026: горизонтальная копия 16:9 для Telegram-канала (фото на всю ширину, без белых полос)
            try:
                from PIL import Image, ImageOps
                (NEWS / 'img-wide').mkdir(exist_ok=True)
                im = ImageOps.exif_transpose(Image.open('/tmp/ph_src')).convert('RGB'); c = im.crop(srez_169(*im.size))   # 06.12.2026: из оригинала, 1200×675 для Discover
                c = c.convert('RGB').resize((1200, 675), Image.LANCZOS)
                c.save(str(NEWS / 'img-wide' / f"{it['slug']}.jpg"), 'JPEG', quality=86)
            except Exception as e3:
                print('широкое фото не вышло:', str(e3)[:80])
            print('фото', it['slug'], '←', name)
        except Exception as e:
            print('фото не взял', it['slug'], name, str(e)[:120])
    return changed

def main(src_dir, removed_list, extra_dir=None):
    now = datetime.datetime.now(TZ)
    NEWS.mkdir(parents=True, exist_ok=True)
    data = json.loads(DATA.read_text(encoding='utf-8')) if DATA.exists() else {}
    removed = set()
    if removed_list and Path(removed_list).exists():
        for n in Path(removed_list).read_text(encoding='utf-8').splitlines():
            k = key_of(n.strip().split('/')[-1])
            if k: removed.add(k)
    changed = False
    for k in list(data):
        it = data[k]
        age = now - datetime.datetime.fromisoformat(it['published'])
        if k in removed and age < datetime.timedelta(days=3):
            (NEWS / f"{it['slug']}.html").unlink(missing_ok=True); del data[k]; changed = True
            print('убрана', k)
    for it in data.values():
        np = bez_fc(it.get('paras') or [])
        if np and np != it['paras']: it['paras'] = np; changed = True; print('убрал «первый комментарий»', it['slug'])
    used = {it['slug'] for it in data.values()}
    for f in sorted(Path(src_dir).glob('*.txt')):
        k = key_of(f.name)
        if not k or k in data or k in removed: continue
        m = NAME_RE.search(f.name)
        dd, mm = int(m.group(1)), int(m.group(2))
        y = year_for(dd, mm, now)
        sm = STAMP_RE.match(f.name)
        if sm:
            pub = datetime.datetime(int(sm[1]), int(sm[2]), int(sm[3]), int(sm[4]), int(sm[5]), tzinfo=TZ)
        else:
            pub = now.replace(second=0, microsecond=0)
            if (pub.month, pub.day) != (mm, dd): pub = datetime.datetime(y, mm, dd, 12, 0, tzinfo=TZ)
        if now - pub > datetime.timedelta(days=10): continue   # старьё не тащим
        meta, head, paras = parse(f.read_text(encoding='utf-8', errors='replace'))
        paras = bez_fc(paras)
        if not head or not paras: continue
        title = clean_title(head)
        # 24.12.2026: значок из шапки (🚨, 🏠, 💶) раньше терялся, и канал подбирал свой по словам. Теперь ставится тот, что выбрал автор
        em = re.match(r'\s*([\u2600-\u27bf\U0001f1e6-\U0001faff][\ufe0f\u200d\u2600-\u27bf\U0001f1e6-\U0001faff]*)', head)
        # Пост без шапки: заголовком становился весь первый абзац. Заголовок — первое предложение, остальное в текст
        mz = len(title) > 110 and re.match(r'(.{25,140}?[^\s.!?]{3,})[.!?]\s+([А-ЯЁA-Z«].*)$', title, re.S)
        if mz: title = mz[1]; paras = [[mz[2]]] + paras
        first = ' '.join(paras[0])
        desc = first if len(first) <= 155 else first[:152].rsplit(' ', 1)[0] + '…'
        slug = f'{y}-{mm:02d}-{dd:02d}-' + slugify(re.sub(r'^\d+\s+\S+:\s*', '', title) or m.group(3))
        base, n = slug, 2
        while slug in used: slug = f'{base}-{n}'; n += 1
        used.add(slug)
        data[k] = {'slug': slug, 'title': title, 'desc': desc, 'published': pub.isoformat(), 'paras': paras,
                   'source': f.name, 'emo': meta.get('значок', '').strip() or (em[1] if em else '')}
        changed = True
        print('новая', k, '→', slug)
    if extra_dir and Path(extra_dir).exists():
        for f in Path(extra_dir).glob('*.txt'):
            m = re.match(r'(?:000 )?(\d{2}\.\d{2} .+)\.txt$', f.name)
            if not m or m.group(1).strip() not in data: continue
            ex = parse_extra(f.read_text(encoding='utf-8', errors='replace'))
            k = m.group(1).strip()
            if ex and data[k].get('extra') != ex:
                data[k]['extra'] = ex; changed = True; print('дополнено', k)
    # 26.11.2026: украинский заголовок для украинской главной — строка «@ua: …» в файле новости (пишет задача новостей)
    for f in Path(src_dir).glob('*.txt'):
        k = key_of(f.name)
        if not k or k not in data: continue
        ua = parse(f.read_text(encoding='utf-8', errors='replace'))[0].get('ua', '').strip()
        if not ua and extra_dir:   # или строка «@ua: …» в файле полной версии («Новости сайт/ДД.ММ тема.txt»)
            ef = Path(extra_dir) / (k + '.txt')
            if ef.exists():
                mm_ = re.search(r'^@ua:\s*(.+)$', ef.read_text(encoding='utf-8', errors='replace'), re.M)
                ua = mm_.group(1).strip() if mm_ else ''
        if ua and data[k].get('ua') != ua: data[k]['ua'] = ua; changed = True
    # и из украинской версии новости («Новости UA» / «Опубликовано/UA», каталог из переменной UA_DIR): первая строка = шапка
    ua_dir = _os.environ.get('UA_DIR')
    if ua_dir and Path(ua_dir).exists():
        for f in Path(ua_dir).glob('*.txt'):
            k = key_of(f.name)
            if not k or k not in data: continue
            h = parse(f.read_text(encoding='utf-8', errors='replace'))[1]
            ua = clean_title(h) if h else ''
            if ua and not data[k].get('ua'): data[k]['ua'] = ua; changed = True
    # 06.12.2026 (Евгений «да» на перевод): у кого украинского заголовка так и нет — переводит Claude API одним запросом
    # (секрет ANTHROPIC_API_KEY, кредиты Ultra). Только свежие 30 — те, что видны на главной и в списках
    try:
        if ua_titles_api(sorted(data.values(), key=lambda x: x['published'], reverse=True)[:30]): changed = True
    except Exception as e: print('ua_titles_api:', e)
    save_ua_titles({it['title']: it['ua'] for it in data.values() if it.get('ua')})
    if attach_photos(data, svoi=foto_kanal(data, src_dir)): changed = True
    items = sorted(data.values(), key=lambda x: x['published'], reverse=True)
    for it in items:
        _h = redesign(article_html(it))   # 23.11.2026: новый вид для всех новостей (tools/novosti_design2.py)
        (NEWS / f"{it['slug']}.html").write_text(_h, encoding='utf-8')
    (NEWS / 'index.html').write_text(redesign_index(index_html(items)), encoding='utf-8')
    update_home(items); update_sitemap(items)
    try:  # 16.12.2026: украинские новости на сайте /novosti/ua/ — отдельные статьи под украинский поиск (tools/novosti_ua.py)
        import novosti_ua
        if novosti_ua.write_ua(data): changed = True
        novosti_ua.build(data)
    except Exception as e: print('novosti_ua:', e)
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    links = ['обновлено ' + now.strftime('%Y-%m-%d %H:%M'), 'формат: ключ файла (ДД.ММ тема) | адрес статьи на сайте']
    links[1] = 'формат: ключ файла (ДД.ММ тема) | адрес статьи на сайте | полная (есть источники и «что делать») или коротко'
    links += [f"{k} | {BASE}/novosti/{data[k]['slug']} | {'полная' if data[k].get('extra') else 'коротко'}" for k in sorted(data, key=lambda k: data[k]['published'], reverse=True)[:40]]
    Path('_ссылки_новостей.txt').write_text('\n'.join(links) + '\n', encoding='utf-8')
    # 14.11.2026: тот же список на сайте — https://kalmykovgroup.com/novosti/ssylki.txt (поиск Google Диска
    # не видит файлы, записанные rclone, поэтому задача комментариев читает ссылки отсюда). Без строки «обновлено»,
    # чтобы файл менялся только с новой статьёй и не запускал лишнюю сборку Cloudflare.
    (NEWS / 'ssylki.txt').write_text('\n'.join(links[1:]) + '\n', encoding='utf-8')
    print('изменения' if changed else 'без изменений')
    # 22.11.2026: украинская главная — копия русской с переводом (tools/ua_build.py)
    try:
        import ua_build; ua_build.build()
    except Exception as e: print('ua_build:', e)
    try:  # 22.11.2026: /en/ и /es/ берут дизайн блока «Поездки» из index.html
        import intl_build; intl_build.main()
    except Exception as e: print('intl_build:', e)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, sys.argv[3] if len(sys.argv) > 3 else None)
    try:  # 10.12.2026: единый вид v2 (tools/kg_v2.py)
        import kg_v2; kg_v2.run_all()
    except Exception as e: print('kg_v2:', e)
    try:  # 16.12.2026: кнопка «заявка юристу» в карточке «Нужна помощь» (tools/help_yurist.py)
        import help_yurist; help_yurist.run()
    except Exception as e: print('help_yurist:', e)

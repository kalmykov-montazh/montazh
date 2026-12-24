#!/usr/bin/env python3
"""Сторож транспорта для EN/ES (решение Евгения 24.12.2026 03:18: «быстро выпускать новости про забастовки и транспорт»).
Раз в 20 минут вместе с роботом новостей бесплатно читает Google Новости (RSS). Если об одном событии пишут от 3 разных изданий
(забастовку объявили, отменили, рейсы или поезда встали), робот пишет новость сразу, слот srochno. Claude API до этого не вызывается.
Не чаще 2 раз в день, с 8 до 22 по Мадриду, одно событие один раз за 4 дня (память — robot/novosti_sostoyanie.json, ключи «дата srochno …»).
Проверка без сети — tools/test_roboty.py."""
import re, sys, unicodedata, urllib.request, urllib.parse, datetime
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

ZAPROSY = ['huelga aeropuerto', 'huelga desconvocada', 'huelga Renfe trenes', 'huelga controladores aéreos', 'huelga aerolínea vuelos', 'huelga metro autobuses',
           'vuelos cancelados España', 'trenes suspendidos España', 'ferris cancelados', 'aeropuerto cerrado']
CHASOV, IZDANIY, V_DEN, DNEY = 8, 3, 2, 4
TRANSPORT = {'aeropuerto': r'aeropuert|aena|vuelos?\b|aerolinea|el prat|barajas|handling|equipajes', 'controladores': r'controlador', 'aviakompaniya': r'ryanair|vueling|iberia|easyjet|air europa|volotea|binter|wizz',
             'poezda': r'renfe|adif|iryo|ouigo|trenes?\b|\bave\b|cercanias|rodalies|ferroviari', 'metro': r'\bmetro\b|metrovalencia|\btmb\b', 'avtobus': r'autobus|\bemt\b|transporte por carretera', 'parom': r'ferri|ferry|balearia|naviera'}
MESTA = ['barcelona', 'madrid', 'valencia', 'malaga', 'sevilla', 'alicante', 'canarias', 'tenerife', 'gran canaria', 'lanzarote', 'fuerteventura', 'baleares', 'mallorca', 'ibiza', 'menorca', 'bilbao', 'galicia', 'andalucia', 'cataluna', 'zaragoza', 'santiago']
CHUZHIE = r'argentin|aerolineas argentinas|colombi|mexic|chile|peru|venezuel|franci|paris|italia|roma\b|milan|aleman|lufthansa|belgic|bruselas|portugal|lisboa|reino unido|londres|finland|grecia|ucrani|rusia|bogota|bolivia|ecuador|estados unidos|ee\.? ?uu'
TIPY = [('otmena', r'desconvoc|cancelan? la huelga|suspenden? (la )?huelga|levantan? la huelga|evitan? la huelga|aplaza\w* la huelga'),
        ('huelga', r'(convoc|anunci|amenaza|indefinid|nueva huelga|iran a la huelga|inicia\w*|comienza|arranca)\w*.*huelga|huelga.*(convoc|anunci|indefinid|navidad|enero|febrero|marzo|semana santa|servicios minimos)'),
        ('sboy', r'(cancel|suspend|cerrad|cierr|interrump|paraliz|desvi)\w*.*(vuelo|tren|aeropuerto|ferri|ferry|metro|ave\b|renfe|linea)|(vuelo|tren|aeropuerto|ferri|ferry|metro|linea)\w*.*(cancelad|suspendid|cerrad|interrumpid|paralizad)')]


def norm(s): return ''.join(c for c in unicodedata.normalize('NFKD', s.lower()) if not unicodedata.combining(c))


def klyuch(zag):
    """Заголовок → «тип|транспорт|место» или None, если это не про поездки по Испании."""
    t = norm(zag)
    if re.search(CHUZHIE, t) and not re.search(r'espan|' + '|'.join(MESTA), t): return None
    tr = next((k for k, r in TRANSPORT.items() if re.search(r, t)), None)
    tip = next((k for k, r in TIPY if re.search(r, t)), None)
    if not tr or not tip: return None
    if tip == 'sboy' and re.search(r'huelga', t): tip = 'huelga'
    return f"{tip}|{tr}|{next((m for m in MESTA if m in t), '')}"


def lenty():
    r = []
    for z in ZAPROSY:
        u = 'https://news.google.com/rss/search?' + urllib.parse.urlencode({'q': f'{z} when:{CHASOV}h', 'hl': 'es', 'gl': 'ES', 'ceid': 'ES:es'})
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (kalmykovgroup.com)'}), timeout=15) as f: x = ET.fromstring(f.read())
        except Exception as e: print('радар транспорта:', z, type(e).__name__, file=sys.stderr); continue
        for i in x.iter('item'):
            t = i.findtext('title') or ''; izd = i.findtext('source') or t.rsplit(' - ', 1)[-1]
            try: v = parsedate_to_datetime(i.findtext('pubDate'))
            except Exception: continue
            r.append((t.rsplit(' - ', 1)[0].strip(), izd.strip(), v))
    return r


def sobytiya(zametki, st, seychas):
    """Новые события: [(ключ, [заголовки])], у кого больше изданий — первым."""
    gr = {}
    for t, izd, v in zametki:
        k = klyuch(t)
        if k and (seychas - v).total_seconds() <= CHASOV * 3600: gr.setdefault(k, {}).setdefault(izd, t)
    vid = {k[19:] for k in st if k[10:19] == ' srochno ' and (seychas.date() - datetime.date.fromisoformat(k[:10])).days <= DNEY}
    r = [(k, list(v.values())) for k, v in gr.items() if len(v) >= IZDANIY and k not in vid]
    return sorted(r, key=lambda x: (not x[0].startswith('otmena'), -len(x[1])))


def nayti(st, seychas, teper=None):
    den = f'{seychas.date().isoformat()} srochno '
    if not 8 <= seychas.hour < 22 or sum(k.startswith(den) for k in st) >= V_DEN: return None
    z = lenty(); s = sobytiya(z, st, teper or seychas)
    print('радар транспорта: заметок', len(z), 'новых событий', len(s), ' // '.join(f'{k} ({len(v)})' for k, v in s[:6]), file=sys.stderr)   # не в stdout: оттуда workflow берёт имя слота
    return s[0] if s else None


if __name__ == '__main__':
    import json, zoneinfo
    n = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Madrid')); z = lenty(); print('заметок:', len(z))
    for k, v in sobytiya(z, {}, n): print(len(v), k, '|', ' / '.join(v[:4]))

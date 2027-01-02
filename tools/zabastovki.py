#!/usr/bin/env python3
"""Календарь забастовок транспорта в Испании, EN и ES (решение Евгения 22.12.2026).
Данные — sait/_i18n/zabastovki.json (правит робот новостей в слотах enes/enes2, tools/novosti_robot.py → obnovit_zabastovki).
Здесь из данных собираются две статьи: en/_src/spain-strikes-calendar.md и es/_src/huelgas-espana-calendario.md. Руками эти .md не править.
Прошедшие забастовки сами уходят вниз. Вызывается в начале tools/intl_build.py."""
import datetime, json, re, sys
from pathlib import Path
SITE = Path(__file__).resolve().parent.parent / 'sait'
DATA = SITE / '_i18n' / 'zabastovki.json'
SLUG = {'en': 'spain-strikes-calendar', 'es': 'huelgas-espana-calendario'}
STATUS = {'active', 'planned', 'off'}
MES = {'en': 'January February March April May June July August September October November December'.split(),
       'es': 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()}
POLYA = ('id', 'type', 'start', 'end', 'status', 'where_en', 'where_es', 'who_en', 'who_es', 'note_en', 'note_es', 'src')


def oshibki(d):
    """Список ошибок в данных. Пусто — можно публиковать."""
    o = []
    if not isinstance(d, list) or not d: return ['нет списка']
    for x in d:
        n = str(x.get('id', '?')) if isinstance(x, dict) else '?'
        if not isinstance(x, dict) or any(k not in x for k in POLYA): o.append(f'{n}: нет поля'); continue
        if x['status'] not in STATUS: o.append(f'{n}: статус')
        if x['type'] not in ('airport', 'rail', 'road', 'ferry', 'metro'): o.append(f'{n}: тип')
        for k in ('start', 'end'):
            if k == 'end' and not x[k]: continue
            try: datetime.date.fromisoformat(x[k])
            except Exception: o.append(f'{n}: дата {k}')
        if x['end'] and x['end'] < x['start']: o.append(f'{n}: конец раньше начала')
        if len([u for u in x['src'] if re.match(r'https://[\w.-]+/', str(u))]) < 2 or len({re.sub(r'https://(www\.)?|/.*', '', str(u)) for u in x['src']}) < 2: o.append(f'{n}: нужно 2 разных источника')
        for k in ('where_en', 'where_es', 'who_en', 'who_es', 'note_en', 'note_es'):
            if not str(x[k]).strip() or '|' in str(x[k]) or '\n' in str(x[k]) or re.search('[а-яё]', str(x[k]), re.I): o.append(f'{n}: {k}')
    return o


def data(l, s, god=False):
    d = datetime.date.fromisoformat(s); m = MES[l][d.month - 1]
    return (f'{d.day} {m}' if l == 'en' else f'{d.day} de {m}') + ((f' {d.year}' if l == 'en' else f' de {d.year}') if god else '')


def srok(l, x):
    if not x['end']: return (f'From {data(l, x["start"], True)}, no end date' if l == 'en' else f'Desde el {data(l, x["start"], True)}, sin fecha de fin')
    if x['start'] == x['end']: return data(l, x['start'], True)
    return f'{data(l, x["start"], x["start"][:4] != x["end"][:4])} – {data(l, x["end"], True)}'


def tekst(l, D, segodnya):
    en = l == 'en'; Z = D['list']
    proshlo = lambda x: x['status'] == 'off' or (x['end'] and x['end'] < segodnya)
    idut = sorted([x for x in Z if not proshlo(x) and x['status'] == 'active' and x['start'] <= segodnya], key=lambda x: x['end'] or '9999')
    zhdut = sorted([x for x in Z if not proshlo(x) and x not in idut], key=lambda x: x['start'])
    byli = sorted([x for x in Z if proshlo(x)], key=lambda x: x['end'] or x['start'], reverse=True)[:12]
    dt = datetime.date.fromisoformat(D['checked']) + datetime.timedelta(days=6)   # 29.12.2026: в последние дни месяца в заголовке уже следующий месяц
    mg = f'{MES[l][dt.month - 1]} {dt.year}'
    t = (f'Strikes in Spain, {mg}: airport, train and bus dates' if en else f'Huelga de transporte en España, {mg}: cuándo hay y fechas')
    ds = ('Airport, train and bus strikes in Spain with dates, for today and the coming weeks. Minimum services and what to do if your trip is affected. Checked several times a week' if en else
          'Cuándo hay huelga de aeropuertos, trenes y autobuses en España, con las fechas de hoy y de las próximas semanas, servicios mínimos y qué hacer si te afecta')
    src = '; '.join(f'{re.sub(r"https://(www.)?|/.*", "", u)} | {u}' for u in dict.fromkeys(u for x in idut + zhdut for u in x['src']))
    h = [f'title: {t}', f'description: {ds}', 'date: 2026-12-22', f'updated: {D["checked"]}', f'tema: {"Travel" if en else "Viajes"}', 'kind: guide', 'cta: flights, claim, trains, car',
         f'{"alt_es" if en else "alt_en"}: {SLUG["es" if en else "en"]}', f'sources: {src}', '---']
    def tab(xs):
        r = ['| Dates | Where | Who is on strike |' if en else '| Fechas | Dónde | Quién hace huelga |']
        return r + [f'| {srok(l, x)} | {x["where_" + l]} | {x["who_" + l]} |' for x in xs]
    n = len(idut); chk = data(l, D['checked'], True)
    b = []
    if en: b.append(f'On {chk} there {"is" if n == 1 else "are"} {n if n else "no"} transport strike{"" if n == 1 else "s"} under way in Spain' + (f', and {len(zhdut)} more {"is" if len(zhdut) == 1 else "are"} announced' if zhdut else '') + '. We check this page several times a week and change it when a date moves or a strike is called off.')
    else: b.append(f'El {chk} hay {n if n else "0"} huelga{"" if n == 1 else "s"} de transporte en marcha en España' + (f' y {len(zhdut)} más anunciada{"" if len(zhdut) == 1 else "s"}' if zhdut else '') + '. Revisamos esta página varias veces por semana y la cambiamos cuando se mueve una fecha o se desconvoca un paro.')
    b.append('')
    def razdel(zag, xs):
        if not xs: return
        b.extend([f'## {zag}', '', *tab(xs), ''])
        for x in xs: b.extend([f'**{x["where_" + l]}.** {x["note_" + l].rstrip(".")}.', ''])
    razdel('Strikes happening now' if en else 'Huelgas en marcha', idut)
    razdel('Announced strikes' if en else 'Huelgas anunciadas', zhdut)
    if not any(x['type'] == 'rail' for x in idut + zhdut):
        b.extend(['## Trains' if en else '## Trenes', '', ('We found no Renfe, Ouigo or Iryo strike with a future date when we last checked. If one is announced, it will appear in the tables above.' if en else
                  'En la última revisión no encontramos ninguna huelga de Renfe, Ouigo o Iryo con fecha futura. Si se convoca alguna, aparecerá en las tablas de arriba.'), ''])
    if en: b.extend(['## What to do if a strike affects your trip', '', '- Check your flight in the airline app or on the Aena website on the day you travel, and trains on the operator\'s website',
        '- If security staff are on strike, get to the airport earlier than usual and travel with hand luggage if you can',
        '- When the airline cancels your flight, it has to offer you another flight or your money back',
        '- Compensation depends on who is on strike. A strike by the airline\'s own staff often counts, and one by air traffic controllers or airport security usually doesn\'t. Our guide to [flight delay compensation in Spain](/en/guides/flight-delay-compensation-spain) explains the rules', '',
        '## Frequently asked questions', '', '### What are minimum services?', '', 'Spanish authorities set a share of flights, trains or buses that must run even during a strike. That is why many trips go ahead, sometimes with delays.', '',
        '### Can a strike be called off at the last minute?', '', 'Yes, it happens often. Unions and companies may reach an agreement the day before, so check again shortly before you leave.', ''])
    else: b.extend(['## Qué hacer si una huelga afecta a tu viaje', '', '- Mira tu vuelo en la app de la aerolínea o en la web de Aena el mismo día, y los trenes en la web del operador',
        '- Si la huelga es de los vigilantes de seguridad, llega al aeropuerto antes de lo habitual y viaja con equipaje de mano si puedes',
        '- Cuando la aerolínea cancela el vuelo, tiene que ofrecerte otro o devolverte el dinero',
        '- La indemnización depende de quién hace la huelga. Si es el personal de la propia aerolínea, muchas veces corresponde, y si son controladores o vigilantes del aeropuerto, normalmente no. Lo explicamos en la guía de [indemnización por vuelo retrasado](/es/guias/vuelo-retrasado-indemnizacion-600-euros)', '',
        '## Preguntas frecuentes', '', '### ¿Qué son los servicios mínimos?', '', 'Las autoridades fijan una parte de vuelos, trenes o autobuses que tiene que funcionar aunque haya huelga. Por eso muchos viajes salen, a veces con retraso.', '',
        '### ¿Pueden desconvocar una huelga a última hora?', '', 'Sí, pasa a menudo. Los sindicatos y la empresa pueden llegar a un acuerdo el día antes, así que vuelve a mirar poco antes de salir.', ''])
    # 02.01.2027: прямой ответ на самый частый запрос («cuando hay huelga de transporte en españa», место 5–7), собирается из данных
    sled = next((x for x in zhdut if x['start'] > segodnya), None)
    if sled: b.extend([f'### When is the next transport strike in Spain?', '', f'The next one on our list starts on {data(l, sled["start"], True)}: {sled["where_en"]}. Strikes already under way are in the first table.', ''] if en else
                      ['### ¿Cuándo es la próxima huelga de transporte en España?', '', f'La próxima de nuestra lista empieza el {data(l, sled["start"], True)}: {sled["where_es"]}. Las que ya están en marcha aparecen en la primera tabla.', ''])
    if byli: b.extend(['## Finished or called off' if en else '## Terminadas o desconvocadas', ''] + [f'- {srok(l, x)}: {x["where_" + l]}. {x["note_" + l] if x["status"] == "off" else ("Finished" if en else "Terminada")}' for x in byli] + [''])
    return '\n'.join(h) + '\n' + '\n'.join(b).strip() + '\n'


def sobrat(segodnya=None):
    D = json.loads(DATA.read_text(encoding='utf-8')); o = oshibki(D['list'])
    if o: print('ЗАБАСТОВКИ: данные с ошибкой, страницы не меняю:', '; '.join(o)); return False
    for l in SLUG: (SITE / l / '_src' / (SLUG[l] + '.md')).write_text(tekst(l, D, segodnya or datetime.date.today().isoformat()), encoding='utf-8')
    return True


if __name__ == '__main__': sys.exit(0 if sobrat() else 1)

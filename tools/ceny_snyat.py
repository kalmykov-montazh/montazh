#!/usr/bin/env python3
"""Индекс цен Валенсии: снимает живые цены (решение Евгения 17.12 и 22.12.2026). Запуск — .github/workflows/ceny.yml (1-го и 20-го числа).
Источники: интернет-магазин Mercadona (склад Валенсии vlc1), Минэнерго Испании (заправки города Валенсия), Red Eléctrica (PVPC, прошлый и текущий месяц).
Пишет в sait/_i18n/ceny_valensiya.json месяц ГГГГ-ММ. Снимок 1-го числа главнее, 20-го только дополняет пустое.
Аренду, меню дня и проезд руками вписывает задача «Итог месяца» (поле rent, menu, suma) — робот их не трогает."""
import datetime, json, statistics, sys, time, urllib.request
from pathlib import Path
P = Path(__file__).resolve().parent.parent / 'sait' / '_i18n' / 'ceny_valensiya.json'
# ключ: (id товара, как брать цену: 'unit' — за упаковку, 'kg' — за килограмм)
KORZINA = {'milk': ('10382', 'unit'), 'eggs': ('31504', 'unit'), 'bread': ('83202.1', 'unit'), 'oil': ('4740', 'unit'), 'rice': ('5044', 'unit'),
           'chicken': ('2787', 'kg'), 'potatoes': ('69166', 'kg'), 'tomatoes': ('69912', 'kg'), 'bananas': ('3824', 'kg'), 'coffee': ('15923', 'unit'), 'water': ('28035', 'unit')}
UA = {'User-Agent': 'Mozilla/5.0 (kalmykovgroup.com price index)', 'Accept': 'application/json'}


def j(u):
    for n in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except Exception as e: err = e; time.sleep(4 * (n + 1))
    raise err


def mercadona():
    out = {}
    for k, (i, how) in KORZINA.items():
        d = j(f'https://tienda.mercadona.es/api/products/{i}/?lang=es&wh=vlc1')['price_instructions']
        out[k] = round(float(d['unit_price'] if how == 'unit' else d['reference_price']), 2); time.sleep(.4)
    return out


def benzin():
    d = j('https://sedeaplicaciones.minetur.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/EstacionesTerrestres/FiltroProvincia/46')['ListaEESSPrecio']
    g = [x for x in d if x['Municipio'].lower().startswith('valencia')]
    sr = lambda k: round(statistics.mean(float(x[k].replace(',', '.')) for x in g if x.get(k)), 3)
    return {'petrol': sr('Precio Gasolina 95 E5'), 'diesel': sr('Precio Gasoleo A'), 'stations': len(g)}


def svet(m):
    a = datetime.date.fromisoformat(m + '-01'); b = min((a.replace(day=28) + datetime.timedelta(days=4)).replace(day=1), datetime.date.today()) - datetime.timedelta(days=1)
    v = []
    while a <= b:
        e = min(a + datetime.timedelta(days=13), b)
        d = j(f'https://apidatos.ree.es/es/datos/mercados/precios-mercados-tiempo-real?start_date={a}T00:00&end_date={e}T23:59&time_trunc=hour')
        v += [x['value'] for s in d['included'] if s['id'] == '1001' for x in s['attributes']['values']]; a = e + datetime.timedelta(days=1)
    return round(statistics.mean(v) / 1000, 4) if v else None


def main():
    D = json.loads(P.read_text(encoding='utf-8')) if P.exists() else {'months': {}}
    t = datetime.date.today(); m = t.strftime('%Y-%m'); pred = (t.replace(day=1) - datetime.timedelta(days=1)).strftime('%Y-%m')
    x = D['months'].setdefault(m, {}); D['months'].setdefault(pred, {})
    for k, fn in (('food', mercadona), ('fuel', benzin)):
        if x.get(k) and '--zanovo' not in sys.argv: continue
        try: x[k] = fn(); x[k + '_date'] = t.isoformat()
        except Exception as e: print(f'::warning::{k}: {e}')
    for mm in (pred, m):
        try:
            s = svet(mm)
            if s: D['months'][mm]['power'] = s
        except Exception as e: print(f'::warning::свет {mm}: {e}')
    D['updated'] = t.isoformat()
    P.write_text(json.dumps(D, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print(json.dumps(D, ensure_ascii=False))


if __name__ == '__main__': main()

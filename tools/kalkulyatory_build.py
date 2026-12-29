# 17.12.2026 (совещание Claude, GPT, Muse; решение Евгения): калькуляторы-страницы на 4 языках, под результатом одна кнопка к партнёру.
# /kalkulyator/rastamozhka/ — ввоз машины из-за пределов ЕС (Украина и т. д.); /kalkulyator/svet/ — счёт за свет.
# Цифры (проверены 17.12.2026 по 2+ источникам):
#   пошлина на легковые авто 10 %, IVA при ввозе 21 % — Агентство налогов (Aduanas, «Importar un vehículo de un país no UE»)
#   налог на регистрацию (IEDMT) по CO2: до 120 г/км 0 %, 121–159 4,75 %, 160–199 9,75 %, от 200 14,75 % — RACE, Bankinter, guiafiscal
#   износ для базы IEDMT (приложение IV приказа Минфина о средних ценах, не менялось с 1998): 100/84/67/56/47/39/34/28/24/19/17/13/10 %
#   свет: IVA 21 %, налог на электричество 5,11269632 % (ноябрь–декабрь 2026) — Endesa, OCU, Roams, Repsol
# Запуск: python3 tools/kalkulyatory_build.py (пишет страницы и добавляет их в sitemap.xml)
import json, re, html, pathlib, datetime

SITE = pathlib.Path(__file__).resolve().parent.parent / 'sait'
BASE = 'https://kalmykovgroup.com'
TODAY = datetime.date.today().isoformat()
PROVERENO = '17.12.2026'   # когда цифры сверяли с источниками; раньше сама подставлялась дата сборки, это неправда. Сверили заново — поменять здесь
esc = lambda s: html.escape(s, quote=True)

# адреса по языкам
URL = {
    'rast': {'ru': '/kalkulyator/rastamozhka/', 'uk': '/kalkulyator/rastamozhka/ua', 'en': '/en/calculators/car-import-spain/', 'es': '/es/calculadoras/importar-coche-espana/'},
    'svet': {'ru': '/kalkulyator/svet/', 'uk': '/kalkulyator/svet/ua', 'en': '/en/calculators/electricity-bill-spain/', 'es': '/es/calculadoras/factura-luz/'},
}
def path_for(u):
    p = SITE / u.strip('/')
    return p / 'index.html' if u.endswith('/') else p.with_suffix('.html')

T = {
 'ru': dict(
  home='← На главную', rast_t='Калькулятор растаможки авто в Испании 2027', rast_d='Сколько примерно заплатить за ввоз машины из Украины и других стран вне ЕС: пошлина, IVA и налог на регистрацию по выбросам CO2',
  rast_h1='Сколько стоит растаможить машину в Испании',
  rast_lead='Если вы везёте машину из Украины или другой страны вне ЕС, при ввозе платят пошлину, IVA и налог на регистрацию. Введите данные машины, и калькулятор покажет примерную сумму. Точную сумму считает таможня по документам',
  f_value='Сколько машина стоит сейчас, €', f_new='Сколько такая машина стоила новой, €', f_age='Возраст машины, лет', f_co2='Выбросы CO2 по техпаспорту, г/км',
  f_move='Я переезжаю в Испанию и везу свою машину (владею ею больше 6 месяцев)',
  btn='Посчитать', r_duty='Пошлина 10 %', r_vat='IVA 21 %', r_reg='Налог на регистрацию', r_dgt='Сбор DGT за номера', r_total='Итого примерно',
  move_note='При переезде пошлину и IVA обычно не платят, если вы владели машиной больше 6 месяцев и ввозите её в течение 12 месяцев после переезда. От налога на регистрацию при переезде тоже можно освободиться, но это отдельная заявка в налоговую',
  rast_cta_h='Хотите, чтобы растаможку и номера сделали за вас?', rast_cta_p='Партнёр берёт на себя таможню, техосмотр, омологацию и испанские номера. Напишите марку, год и откуда машина, и вам скажут точную цену', rast_cta_b='Узнать точную стоимость', rast_cta_u='/go/rastamozhka?src=calc',
  svet_t='Калькулятор счёта за свет в Испании', svet_d='Посчитайте, сколько вы платите за свет в год, и сравните со своим текущим тарифом другой: с налогом на электричество 5,11 % и IVA 21 %',
  svet_h1='Сколько вы платите за свет в год',
  svet_lead='Возьмите свой последний счёт за свет. Там написано, сколько киловатт-часов вы потратили и сколько стоит один киловатт-час и мощность. Введите эти цифры, и калькулятор посчитает, сколько выходит в год вместе с налогами',
  s_kwh='Сколько тратите в месяц, кВт·ч', s_price='Цена энергии, € за кВт·ч', s_pow='Мощность в договоре, кВт', s_powp='Цена мощности, € за кВт в день',
  s_other='Сравнить с другим тарифом (необязательно)', s_price2='Цена энергии другого тарифа, € за кВт·ч', s_powp2='Цена мощности другого тарифа, € за кВт в день',
  s_month='В месяц с налогами', s_year='В год с налогами', s_year2='Другой тариф, в год', s_save='Разница за год',
  svet_cta_h='Посмотрите тарифы Iberdrola', svet_cta_p='На сайте Iberdrola видно цену киловатт-часа и мощности. Подставьте их во вторую колонку и сразу увидите, сколько сэкономите за год. Договор оформляется онлайн', svet_cta_b='Открыть тарифы Iberdrola', svet_cta_u='/go/iberdrola?src=calc',
  note='Расчёт примерный и не заменяет консультацию специалиста.', checked='Проверено', src_h='Откуда цифры', ad='Реклама. Ссылки на партнёров: для вас цена та же',
  who='Евгений Калмыков, основатель Kalmykov Group'),
 'uk': dict(
  home='← На головну', rast_t='Калькулятор розмитнення авто в Іспанії 2027', rast_d='Скільки приблизно заплатити за ввезення машини з України та інших країн поза ЄС: мито, IVA й податок на реєстрацію за викидами CO2',
  rast_h1='Скільки коштує розмитнити машину в Іспанії',
  rast_lead='Якщо ви везете машину з України чи іншої країни поза ЄС, під час ввезення платять мито, IVA й податок на реєстрацію. Введіть дані машини, і калькулятор покаже приблизну суму. Точну суму рахує митниця за документами',
  f_value='Скільки машина коштує зараз, €', f_new='Скільки така машина коштувала новою, €', f_age='Вік машини, років', f_co2='Викиди CO2 за техпаспортом, г/км',
  f_move='Я переїжджаю в Іспанію й везу свою машину (володію нею понад 6 місяців)',
  btn='Порахувати', r_duty='Мито 10 %', r_vat='IVA 21 %', r_reg='Податок на реєстрацію', r_dgt='Збір DGT за номери', r_total='Разом приблизно',
  move_note='Під час переїзду мито й IVA зазвичай не платять, якщо ви володіли машиною понад 6 місяців і ввозите її протягом 12 місяців після переїзду. Від податку на реєстрацію при переїзді теж можна звільнитися, але це окрема заява до податкової',
  rast_cta_h='Хочете, щоб розмитнення й номери зробили за вас?', rast_cta_p='Партнер бере на себе митницю, техогляд, омологацію та іспанські номери. Напишіть марку, рік і звідки машина, і вам скажуть точну ціну', rast_cta_b='Дізнатися точну вартість', rast_cta_u='/go/rastamozhka?src=calc_ua',
  svet_t='Калькулятор рахунку за світло в Іспанії', svet_d='Порахуйте, скільки ви платите за світло на рік, і порівняйте з іншим тарифом: з податком на електрику 5,11 % і IVA 21 %',
  svet_h1='Скільки ви платите за світло на рік',
  svet_lead='Візьміть свій останній рахунок за світло. Там написано, скільки кіловат-годин ви витратили і скільки коштує одна кіловат-година й потужність. Введіть ці цифри, і калькулятор порахує, скільки виходить на рік разом із податками',
  s_kwh='Скільки витрачаєте на місяць, кВт·год', s_price='Ціна енергії, € за кВт·год', s_pow='Потужність у договорі, кВт', s_powp='Ціна потужності, € за кВт на день',
  s_other='Порівняти з іншим тарифом (необов’язково)', s_price2='Ціна енергії іншого тарифу, € за кВт·год', s_powp2='Ціна потужності іншого тарифу, € за кВт на день',
  s_month='На місяць із податками', s_year='На рік із податками', s_year2='Інший тариф, на рік', s_save='Різниця за рік',
  svet_cta_h='Подивіться тарифи Iberdrola', svet_cta_p='На сайті Iberdrola видно ціну кіловат-години й потужності. Підставте їх у другу колонку й одразу побачите, скільки заощадите за рік. Договір оформлюється онлайн', svet_cta_b='Відкрити тарифи Iberdrola', svet_cta_u='/go/iberdrola?src=calc_ua',
  note='Розрахунок приблизний і не замінює консультацію фахівця.', checked='Перевірено', src_h='Звідки цифри', ad='Реклама. Посилання на партнерів: для вас ціна та сама',
  who='Євген Калмиков, засновник Kalmykov Group'),
 'en': dict(
  home='← Home', rast_t='Car import tax calculator for Spain 2027', rast_d='Roughly how much you pay to bring a car into Spain from outside the EU: customs duty, VAT and the CO2-based registration tax',
  rast_h1='How much does it cost to import a car into Spain',
  rast_lead='If you bring a car from the UK, the US or anywhere outside the EU, you pay customs duty, import VAT and a registration tax. Enter your car details and the calculator shows an estimate. Customs works out the exact amount from your documents',
  f_value='What the car is worth today, €', f_new='What the same car cost new, €', f_age='Age of the car, years', f_co2='CO2 emissions from the logbook, g/km',
  f_move='I am moving to Spain and bringing my own car (owned for more than 6 months)',
  btn='Calculate', r_duty='Customs duty 10%', r_vat='Import VAT 21%', r_reg='Registration tax', r_dgt='DGT plate fee', r_total='Estimated total',
  move_note='When you move your residence to Spain, duty and VAT are usually waived if you have owned the car for more than 6 months and import it within 12 months of moving. You can also be exempt from the registration tax, but that is a separate application to the tax office',
  rast_cta_h='Get help with your car in Spain', rast_cta_p='Book a car for your first weeks while the paperwork is done. DiscoverCars compares rental companies across Spain with free cancellation', rast_cta_b='Compare car rentals', rast_cta_u='/go/avto?src=calc_en',
  svet_t='Electricity bill calculator for Spain', svet_d='Work out what you pay for electricity per year in Spain, with the 5.11% electricity tax and 21% VAT, and compare it with another tariff',
  svet_h1='How much you pay for electricity per year',
  svet_lead='Take your latest electricity bill. It shows how many kWh you used, the price per kWh and the price of contracted power. Enter those numbers and the calculator works out your yearly cost including taxes',
  s_kwh='Monthly use, kWh', s_price='Energy price, € per kWh', s_pow='Contracted power, kW', s_powp='Power price, € per kW per day',
  s_other='Compare with another tariff (optional)', s_price2='Energy price of the other tariff, € per kWh', s_powp2='Power price of the other tariff, € per kW per day',
  s_month='Per month incl. taxes', s_year='Per year incl. taxes', s_year2='Other tariff, per year', s_save='Difference per year',
  svet_cta_h='Check Iberdrola tariffs', svet_cta_p='The Iberdrola site shows the price per kWh and per kW of power. Put them in the second column and you will see your yearly saving straight away. You can switch online', svet_cta_b='See Iberdrola tariffs', svet_cta_u='/go/iberdrola?src=calc_en',
  note='This is an estimate and does not replace professional advice.', checked='Checked', src_h='Where the numbers come from', ad='Affiliate links: the price for you is the same',
  who='Ievgen Kalmykov, founder of Kalmykov Group'),
 'es': dict(
  home='← Inicio', rast_t='Calculadora para importar un coche a España 2027', rast_d='Cuánto pagas, más o menos, por traer un coche a España desde fuera de la UE: arancel, IVA de importación e impuesto de matriculación según CO2',
  rast_h1='Cuánto cuesta importar un coche a España',
  rast_lead='Si traes un coche desde fuera de la UE, pagas arancel, IVA de importación e impuesto de matriculación. Introduce los datos del coche y la calculadora te da una cifra aproximada. La cifra exacta la calcula la aduana con tus documentos',
  f_value='Cuánto vale el coche hoy, €', f_new='Cuánto costaba ese coche nuevo, €', f_age='Antigüedad del coche, años', f_co2='Emisiones de CO2 de la ficha técnica, g/km',
  f_move='Me mudo a España y traigo mi propio coche (lo tengo desde hace más de 6 meses)',
  btn='Calcular', r_duty='Arancel 10 %', r_vat='IVA de importación 21 %', r_reg='Impuesto de matriculación', r_dgt='Tasa de matriculación DGT', r_total='Total aproximado',
  move_note='Si trasladas tu residencia a España, normalmente no pagas arancel ni IVA cuando el coche es tuyo desde hace más de 6 meses y lo importas en los 12 meses siguientes al traslado. También puedes quedar exento del impuesto de matriculación, pero es una solicitud aparte a Hacienda',
  rast_cta_h='¿Necesitas coche mientras haces los trámites?', rast_cta_p='DiscoverCars compara empresas de alquiler en toda España, con cancelación gratuita', rast_cta_b='Comparar alquiler de coches', rast_cta_u='/go/avto?src=calc_es',
  svet_t='Calculadora de la factura de la luz', svet_d='Calcula cuánto pagas de luz al año con el impuesto eléctrico del 5,11 % y el IVA del 21 %, y compáralo con otra tarifa',
  svet_h1='Cuánto pagas de luz al año',
  svet_lead='Coge tu última factura de la luz. Ahí aparecen los kWh consumidos, el precio del kWh y el precio de la potencia. Introduce esas cifras y la calculadora te dice cuánto pagas al año con impuestos',
  s_kwh='Consumo al mes, kWh', s_price='Precio de la energía, € por kWh', s_pow='Potencia contratada, kW', s_powp='Precio de la potencia, € por kW y día',
  s_other='Comparar con otra tarifa (opcional)', s_price2='Precio de la energía de la otra tarifa, € por kWh', s_powp2='Precio de la potencia de la otra tarifa, € por kW y día',
  s_month='Al mes con impuestos', s_year='Al año con impuestos', s_year2='Otra tarifa, al año', s_save='Diferencia al año',
  svet_cta_h='Mira las tarifas de Iberdrola', svet_cta_p='En la web de Iberdrola ves el precio del kWh y de la potencia. Ponlos en la segunda columna y verás al momento cuánto ahorras al año. El cambio se hace online', svet_cta_b='Ver tarifas de Iberdrola', svet_cta_u='/go/iberdrola?src=calc_es',
  note='Cálculo orientativo, no sustituye el asesoramiento de un profesional.', checked='Revisado', src_h='De dónde salen las cifras', ad='Enlaces de afiliado: el precio para ti es el mismo',
  who='Evgenio Kalmykov, fundador de Kalmykov Group'),
}
SRC = {
 'rast': [('Agencia Tributaria — Importar un vehículo de un país no UE', 'https://sede.agenciatributaria.gob.es/static_files/Sede/Tema/Vehiculos/Importar_vehiculo/Import_veh_particul_nv8.pdf'),
          ('administracion.gob.es — Compraventa de vehículos', 'https://administracion.gob.es/tu-espacio-europeo/derechos-obligaciones/ciudadanos/vehiculos/compraventa'),
          ('RACE — Impuesto de matriculación 2026', 'https://www.race.es/impuesto-matriculacion-coche')],
 'svet': [('OCU — El IVA del gas y la luz vuelve al 21 %', 'https://www.ocu.org/vivienda-y-energia/gas-luz/noticias/vuelve-iva-normal-gas-luz'),
          ('Endesa — IVA de la luz en España', 'https://www.endesa.com/es/blog/blog-de-endesa/luz/IVA-luz-espana')],
}
CSS = '''*{box-sizing:border-box}body{margin:0;background:#FBF7EF;color:#14263F;font:17px/1.6 Manrope,Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
.w{max-width:760px;margin:0 auto;padding:18px 16px 80px}a{color:#14263F}.back{display:inline-block;margin-bottom:12px;font-weight:700;text-decoration:none}
.card{background:#fff;border:1px solid #E8D9B5;border-radius:18px;padding:22px;margin-bottom:16px;box-shadow:0 2px 10px rgba(20,38,63,.06)}
h1{font-size:28px;line-height:1.25;margin:0 0 10px}h2{font-size:20px;margin:0 0 10px}.lead{margin:0}
label{display:block;font-weight:700;font-size:15px;margin:12px 0 4px}input[type=number]{width:100%;font:inherit;padding:11px 12px;border:1px solid #D6C59A;border-radius:12px;background:#fff}
.chk{display:flex;gap:10px;align-items:flex-start;font-weight:600;margin-top:14px}.chk input{margin-top:5px;width:20px;height:20px}
.btn{display:inline-block;margin-top:16px;background:#14263F;color:#FFD87A;border:2px solid #D6B15C;border-radius:14px;padding:13px 20px;font-weight:800;font-size:16px;text-decoration:none;cursor:pointer}
table{width:100%;border-collapse:collapse;margin-top:6px}td{padding:9px 4px;border-bottom:1px solid #EFE4CB}td:last-child{text-align:right;font-weight:700;white-space:nowrap}tr.tot td{font-size:19px;border-bottom:0;color:#14263F}
.cta{background:#FFF8E6;color:#2B2622;border:1px solid #F6C34A}.cta h2{color:#2B2622}.small{font-size:13.5px;color:#6B6B6B}.src li{margin:4px 0;font-size:14.5px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media(max-width:600px){.two{grid-template-columns:1fr}h1{font-size:23px}}'''

def head(lang, title, desc, canon, alts, ld):
    hl = {'ru': 'ru', 'uk': 'uk', 'en': 'en', 'es': 'es'}[lang]
    al = ''.join(f'<link rel="alternate" hreflang="{k}" href="{BASE}{v}">' for k, v in alts.items())
    al += f'<link rel="alternate" hreflang="x-default" href="{BASE}{alts["ru"]}">'
    return (f'<!doctype html>\n<html lang="{hl}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="index,follow,max-image-preview:large"><title>{esc(title)} | Kalmykov Group</title><meta name="description" content="{esc(desc)}">'
            f'<link rel="canonical" href="{BASE}{canon}">{al}<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">'
            f'<meta property="og:image" content="{BASE}/og{chr(45) + lang if lang in ('en', 'es') else ''}.jpg"><meta property="og:url" content="{BASE}{canon}"><link rel="icon" href="/favicon.svg" type="image/svg+xml">'
            f'<style>{CSS}</style><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body><div class="w">')

def foot(lang, kind):
    t = T[lang]
    li = ''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener nofollow">{esc(n)}</a></li>' for n, u in SRC[kind])
    return (f'<div class="card"><h2>{t["src_h"]}</h2><p class="small" style="margin:0 0 6px"><b>{t["checked"]} {PROVERENO}.</b> {t["who"]}. {t["note"]}</p><ul class="src">{li}</ul></div>'
            f'<p class="small">{t["ad"]} · <a href="{dict(ru='/', ua='/ua', en='/en/', es='/es/').get(lang, '/')}">kalmykovgroup.com</a></p></div></body></html>\n')

def money_js(lang):
    loc = {'ru': 'ru-RU', 'uk': 'uk-UA', 'en': 'en-GB', 'es': 'es-ES'}[lang]
    return f"const fmt=v=>new Intl.NumberFormat('{loc}',{{style:'currency',currency:'EUR',maximumFractionDigits:0}}).format(v);const num=id=>parseFloat((document.getElementById(id).value||'0').replace(',','.'))||0;"

def rast_page(lang):
    t = T[lang]; alts = {('uk' if k == 'uk' else k): v for k, v in URL['rast'].items()}
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": t['rast_t'], "description": t['rast_d'], "applicationCategory": "FinanceApplication",
          "operatingSystem": "Any", "inLanguage": lang, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
          "author": {"@type": "Person", "name": t['who'].split(',')[0], "url": BASE + '/'}, "dateModified": "2026-12-17"}
    body = f'''<a class="back" href="{'/ua' if lang == 'uk' else ('/' + lang + '/' if lang in ('en', 'es') else '/')}">{t["home"]}</a>
<div class="card"><h1>{esc(t["rast_h1"])}</h1><p class="lead">{esc(t["rast_lead"])}</p></div>
<div class="card"><div class="two"><div><label for="v">{t["f_value"]}</label><input id="v" type="number" inputmode="decimal" value="12000"></div>
<div><label for="n">{t["f_new"]}</label><input id="n" type="number" inputmode="decimal" value="25000"></div>
<div><label for="a">{t["f_age"]}</label><input id="a" type="number" inputmode="numeric" value="5"></div>
<div><label for="c">{t["f_co2"]}</label><input id="c" type="number" inputmode="numeric" value="140"></div></div>
<label class="chk"><input id="m" type="checkbox"><span>{esc(t["f_move"])}</span></label>
<button class="btn" id="go" type="button">{t["btn"]}</button>
<table id="res"><tr><td>{t["r_duty"]}</td><td id="r1">—</td></tr><tr><td>{t["r_vat"]}</td><td id="r2">—</td></tr><tr><td>{t["r_reg"]} <span id="rr" class="small"></span></td><td id="r3">—</td></tr>
<tr><td>{t["r_dgt"]}</td><td id="r4">—</td></tr><tr class="tot"><td>{t["r_total"]}</td><td id="r5">—</td></tr></table>
<p class="small" id="mn" style="display:none;margin:10px 0 0">{esc(t["move_note"])}</p></div>
<div class="card cta"><h2>{esc(t["rast_cta_h"])}</h2><p>{esc(t["rast_cta_p"])}</p><a class="btn" href="{t["rast_cta_u"]}" target="_blank" rel="sponsored noopener">{esc(t["rast_cta_b"])} →</a></div>
<script>{money_js(lang)}
const DEP=[100,84,67,56,47,39,34,28,24,19,17,13,10];
function calc(){{const v=num('v'),n=num('n'),a=Math.max(0,Math.ceil(num('a'))),co2=num('c'),mv=document.getElementById('m').checked;
const dep=DEP[Math.min(Math.max(a-1,0),12)]/100;const rate=co2<=120?0:co2<160?4.75:co2<200?9.75:14.75;
const duty=mv?0:v*0.10,vat=mv?0:(v+duty)*0.21,reg=mv?0:n*dep*rate/100,dgt=100;
document.getElementById('r1').textContent=fmt(duty);document.getElementById('r2').textContent=fmt(vat);document.getElementById('r3').textContent=fmt(reg);
document.getElementById('rr').textContent='('+rate.toString().replace('.',',')+' %)';document.getElementById('r4').textContent='≈ '+fmt(dgt);
document.getElementById('r5').textContent=fmt(duty+vat+reg+dgt);document.getElementById('mn').style.display=mv?'block':'none';}}
document.getElementById('go').onclick=calc;document.querySelectorAll('input').forEach(i=>i.addEventListener('input',calc));calc();</script>'''
    return head(lang, t['rast_t'], t['rast_d'], URL['rast'][lang], alts, ld) + body + foot(lang, 'rast')

def svet_page(lang):
    t = T[lang]; alts = dict(URL['svet'])
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": t['svet_t'], "description": t['svet_d'], "applicationCategory": "FinanceApplication",
          "operatingSystem": "Any", "inLanguage": lang, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
          "author": {"@type": "Person", "name": t['who'].split(',')[0], "url": BASE + '/'}, "dateModified": "2026-12-17"}
    body = f'''<a class="back" href="{'/ua' if lang == 'uk' else ('/' + lang + '/' if lang in ('en', 'es') else '/')}">{t["home"]}</a>
<div class="card"><h1>{esc(t["svet_h1"])}</h1><p class="lead">{esc(t["svet_lead"])}</p></div>
<div class="card"><div class="two"><div><label for="k">{t["s_kwh"]}</label><input id="k" type="number" inputmode="decimal" value="250"></div>
<div><label for="p">{t["s_price"]}</label><input id="p" type="number" inputmode="decimal" step="0.001" value="0.14"></div>
<div><label for="w">{t["s_pow"]}</label><input id="w" type="number" inputmode="decimal" step="0.1" value="3.45"></div>
<div><label for="q">{t["s_powp"]}</label><input id="q" type="number" inputmode="decimal" step="0.001" value="0.11"></div></div>
<h2 style="margin-top:18px">{esc(t["s_other"])}</h2><div class="two"><div><label for="p2">{t["s_price2"]}</label><input id="p2" type="number" inputmode="decimal" step="0.001"></div>
<div><label for="q2">{t["s_powp2"]}</label><input id="q2" type="number" inputmode="decimal" step="0.001"></div></div>
<button class="btn" id="go" type="button">{t["btn"]}</button>
<table><tr><td>{t["s_month"]}</td><td id="o1">—</td></tr><tr><td>{t["s_year"]}</td><td id="o2">—</td></tr>
<tr id="t3" style="display:none"><td>{t["s_year2"]}</td><td id="o3">—</td></tr><tr id="t4" class="tot" style="display:none"><td>{t["s_save"]}</td><td id="o4">—</td></tr></table></div>
<div class="card cta"><h2>{esc(t["svet_cta_h"])}</h2><p>{esc(t["svet_cta_p"])}</p><a class="btn" href="{t["svet_cta_u"]}" target="_blank" rel="sponsored noopener">{esc(t["svet_cta_b"])} →</a></div>
<script>{money_js(lang)}
const IEE=0.0511269632,IVA=0.21;const yr=(kwh,p,kw,q)=>{{const base=kwh*12*p+kw*q*365;return base*(1+IEE)*(1+IVA);}};
function calc(){{const k=num('k'),p=num('p'),w=num('w'),q=num('q'),p2=num('p2'),q2=num('q2');const y=yr(k,p,w,q);
document.getElementById('o1').textContent=fmt(y/12);document.getElementById('o2').textContent=fmt(y);
const on=p2>0||q2>0;document.getElementById('t3').style.display=on?'':'none';document.getElementById('t4').style.display=on?'':'none';
if(on){{const y2=yr(k,p2||p,w,q2||q);document.getElementById('o3').textContent=fmt(y2);document.getElementById('o4').textContent=fmt(y-y2);}}}}
document.getElementById('go').onclick=calc;document.querySelectorAll('input').forEach(i=>i.addEventListener('input',calc));calc();</script>'''
    return head(lang, t['svet_t'], t['svet_d'], URL['svet'][lang], alts, ld) + body + foot(lang, 'svet')

def main():
    urls = []
    for lang in ('ru', 'uk', 'en', 'es'):
        for kind, fn in (('rast', rast_page), ('svet', svet_page)):
            u = URL[kind][lang]; p = path_for(u); p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(fn(lang), encoding='utf-8'); urls.append(u)
    sm = SITE / 'sitemap.xml'; s = sm.read_text(encoding='utf-8')
    add = ''.join(f'\n  <url><loc>{BASE}{u}</loc><lastmod>{TODAY}</lastmod></url>' for u in urls if f'<loc>{BASE}{u}</loc>' not in s)
    if add: sm.write_text(re.sub(r'\s*</urlset>\s*$', '', s) + add + '\n</urlset>\n', encoding='utf-8')
    print('калькуляторы:', len(urls))

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""22.12.2026: PDF бесплатных шпаргалок для бота и сайта, вид как у прежних (тёмная шапка, жёлтый акцент, A4).
Гайды берутся со страниц sait/gaidy/<slug>.html (RU) и <slug>-ua.html (UA): поправили страницу → запустили → PDF совпадает со страницей.
Чек-лист аренды — из CHEK ниже, на 4 языках. Нужен Chrome. После замены PDF поднять v: в GUIDES (sait/functions/tg/webhook.js), иначе Telegram отдаёт старый файл.
Запуск: python3 tools/shpargalki_pdf.py [что-то из имени]"""
import re, sys, subprocess, tempfile, html, shutil
from pathlib import Path
G = Path(__file__).resolve().parent.parent / 'sait/gaidy'
CHROME = shutil.which('google-chrome') or shutil.which('chromium') or 'google-chrome'
T = {'ru': ('Kalmykov Group · Шпаргалка', 'kalmykovgroup.com · WhatsApp +34 624 916 605 · Telegram @Kalmykov_broker'),
     'uk': ('Kalmykov Group · Шпаргалка', 'kalmykovgroup.com/ua · WhatsApp +34 624 916 605 · Telegram @Kalmykov_broker'),
     'en': ('Kalmykov Group · Free checklist', 'kalmykovgroup.com/en · hola@kalmykovgroup.com'),
     'es': ('Kalmykov Group · Lista gratuita', 'kalmykovgroup.com/es · hola@kalmykovgroup.com')}
CSS = """@page{size:A4;margin:12mm 0 17mm}@page:first{margin-top:0}*{box-sizing:border-box}
body{margin:0;font:9.2pt/1.38 Inter,Arial,sans-serif;color:#101828;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.top{background:#0c1628;color:#fff;border-bottom:1.2mm solid #f5c518;padding:8mm 13mm 6mm;margin-bottom:5mm}
.br{display:flex;justify-content:space-between;align-items:center;font-size:8pt;letter-spacing:.16em;text-transform:uppercase;font-weight:600;margin-bottom:4mm}
.br i{width:12mm;height:2mm;background:linear-gradient(90deg,#c60b1e 25%,#f5c518 25% 75%,#c60b1e 75%)}
h1{font-size:18pt;line-height:1.18;margin:0 0 2mm;font-weight:800}h1 b{color:#f5c518}.sub{font-size:8.6pt;color:#cbd5e1}
main{padding:0 13mm}p{margin:0 0 3mm}h2{font-size:11.5pt;margin:4.5mm 0 2mm;padding-left:2.6mm;border-left:1.2mm solid #f5c518;break-after:avoid;line-height:1.25}
table{width:100%;border-collapse:collapse;margin:0 0 3mm}th{background:#eef2fb;text-align:left;font-size:8.6pt;padding:1.4mm 2mm}td{border-bottom:.25mm solid #d9deea;padding:1.25mm 2mm;vertical-align:top}tr{break-inside:avoid}tr:has(th){break-after:avoid}
td.n{color:#7a86a5;font-weight:700;width:7mm}td.sum{font-weight:700;white-space:nowrap}td.k{font-weight:700;width:34mm}
ul,ol{margin:0 0 3mm;padding-left:5mm}li{margin:0 0 1.1mm;break-inside:avoid}ul.chk{list-style:none;padding:0}ul.chk li{padding-left:6mm;position:relative}ul.chk li:before{content:'';position:absolute;left:0;top:.6mm;width:3.2mm;height:3.2mm;border:.4mm solid #2b5fb8;border-radius:.6mm}
.box{background:#eaf1fd;border-left:1mm solid #2b5fb8;padding:2.6mm 3.5mm;margin:0 0 3mm;break-inside:avoid}.box.red{background:#fdeeee;border-color:#c60b1e}.box b.t{display:block;margin-bottom:1mm}.box ul{margin:0}.box table{margin:0}
.src,.muted{font-size:7.6pt;color:#5b6780}.cta{background:#fff7da;border:.4mm solid #f5c518;border-radius:2mm;padding:2.6mm 3.5mm;margin:3mm 0;break-inside:avoid}.tgk{margin:2mm 0 0;break-inside:avoid}a{color:inherit}a.l{color:#1d4ea3;text-decoration:underline;text-decoration-thickness:.5px}thead{display:table-header-group}
.chek{font-size:9.9pt;line-height:1.34}.chek p{margin-bottom:2mm}.chek td{padding:1.55mm 2mm}.chek td.k{width:42mm}.chek .muted{font-size:8.6pt}.chek .box{margin:3mm 0 2.4mm}.chek .cta{margin:2.4mm 0 0}.big{font-size:10pt;line-height:1.42}
.tight{font-size:8.75pt;line-height:1.33}.tight h2{margin:3.4mm 0 1.6mm}.tight td{padding:1mm 2mm}.tight li{margin:0 0 .8mm}"""


def linkify(t):
    """24.12.2026: адреса сайтов, телефоны и Telegram в PDF нажимаются"""
    parts = re.split(r'(<a\b.*?</a>|<[^>]+>)', t, flags=re.S)
    def f(x):
        x = re.sub(r'(?<![\w@./-])((?:[a-z0-9-]+\.)+(?:com|es|eu|org)(?:/[\w\-./?=]*[\w/])?)(?![\w@])', r'<a class="l" href="https://\1">\1</a>', x)
        return x.replace('@Kalmykov_broker', '<a class="l" href="https://t.me/Kalmykov_broker">@Kalmykov_broker</a>')
    # 30.12.2026: наши адреса в PDF несут метку pdf, чтобы заход был виден в /sait
    metka = lambda h: re.sub(r'href="(https://kalmykovgroup\.com[^"?]*)"', r'href="\1?src=pdf"', h)
    return metka(''.join(p if p.startswith('<') else f(p) for p in parts)).replace('https://registradores.org', 'https://www.registradores.org').replace('https://fallas.com', 'https://www.fallas.com')


def tables(t):
    """две таблицы подряд с одинаковой шапкой — одна таблица, шапка в thead и повторяется на новой странице"""
    t = re.sub(r'<table([^>]*)>\s*(?:<tbody>)?\s*(<tr>\s*<th.*?</tr>)', r'<table\1><thead>\2</thead>', t, flags=re.S)
    while True:
        n = re.sub(r'(<thead>(?:(?!</thead>).)*</thead>)((?:(?!<table|</table>).)*)</table>\s*<table[^>]*>\1', r'\1\2', t, flags=re.S)
        if n == t: return t
        t = n


def foot(lang):
    return ('<div style="width:100%%;height:12mm;margin:0 0 -6mm;background:#0c1628;-webkit-print-color-adjust:exact;color:#fff;font:9.5px Inter,Arial,sans-serif;display:flex;align-items:center;justify-content:space-between;padding:0 13mm">'
            '<span><b style="color:#f5c518">KALMYKOV GROUP</b> &nbsp;·&nbsp; %s</span><span><span class="pageNumber"></span>/<span class="totalPages"></span></span></div>' % T[lang][1])


def pdf(out, lang, h1, sub, body, cls=''):
    from playwright.sync_api import sync_playwright
    doc = f'<!doctype html><html lang="{lang}"><meta charset="utf-8"><title>{re.sub("<.*?>", "", h1)}</title><style>{CSS}</style><div class="top"><div class="br"><span>{T[lang][0]}</span><i></i></div><h1>{h1}</h1><div class="sub">{sub}</div></div><main class="{cls}">{linkify(tables(body))}</main></html>'
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox']); pg = b.new_page(); pg.set_content(doc)
        pg.pdf(path=str(out), prefer_css_page_size=True, print_background=True, display_header_footer=True, header_template='<span></span>', footer_template=foot(lang)); b.close()
    print(out.name, out.stat().st_size // 1024, 'КБ')


ZAYAV = {'vnzh': ('Бесплатная консультация юриста по вашей ситуации', 'Безкоштовна консультація юриста щодо вашої ситуації', '/yuristy/zayavka/?src=pdf'),
         'lovushki': ('Нужна квартира или хотите сдать свою? Заявка агенту', 'Потрібна квартира чи хочете здати свою? Заявка агенту', '/zhile/'), 'pochemu': ('Нужна квартира в Валенсии? Заявка агенту', 'Потрібна квартира у Валенсії? Заявка агенту', '/zhile/'),
         'oshibki': ('Бесплатная консультация юриста по вашей ситуации', 'Безкоштовна консультація юриста щодо вашої ситуації', '/yuristy/zayavka/?src=pdf'),
         'shtrafy': ('Машина на украинских номерах? Заявка на расчёт растаможки', 'Машина на українських номерах? Заявка на розрахунок розмитнення', '/rastamozhka/'), 'gde': ('Юристы, жильё, ипотека, растаможка: все специалисты', 'Юристи, житло, іпотека, розмитнення: усі фахівці', '/specialisty/')}


# 01.01.2027 (решение Евгения): одна строка с Telegram-каналом в бесплатных шпаргалках, каналы чередуем по теме. Только RU и UA, каналы на русском
KANAL = {'novosti': ('Что меняется в законах Испании, кого касается и с какой даты, пишу в Telegram', 'Що змінюється в законах Іспанії, кого стосується і з якої дати, пишу в Telegram', 't.me/ispaniya_zakony'),
         'ekonomika': ('Сколько всё стоит в Испании на самом деле, каждый день пишу в Telegram', 'Скільки все коштує в Іспанії насправді, щодня пишу в Telegram', 't.me/ispaniya_ekonomika')}
def kanal(slug, lang):
    if lang not in ('ru', 'uk'): return ''
    k = 'ekonomika' if slug.startswith(('lovushki', 'pochemu', 'gde')) else 'novosti'; t = KANAL[k]
    return f'<p class="tgk">{t[lang == "uk"]}: <a class="l" href="https://kalmykovgroup.com/go/{k}?src=pdf">{t[2]}</a></p>'


def gaid(slug, lang):
    f = G / (slug + ('-ua' if lang == 'uk' else '') + '.html'); s = f.read_text(encoding='utf-8')
    a = s[s.index('<article'):s.index('</article>')]
    h1 = re.search(r'<h1>(.*?)</h1>', a, re.S).group(1); date = re.search(r'<p class="date">(.*?)</p>', a, re.S).group(1)
    a = a[a.index('</p>', a.index('class="date"')) + 4:]
    a = re.sub(r'<div class="btns".*?</div>(<p style=.*?</p>)?', '', a, count=1, flags=re.S)
    a = re.sub(r'<div class="cta2">.*?</div></div>', '', a, flags=re.S)
    a = re.sub(r'<h2>[^<]*</h2><div class="yt">.*?</div>', '', a, flags=re.S)
    a = re.sub(r'\sstyle="[^"]*"', '', a)
    a = re.sub(r'<div class="num">(\d+)</div>\s*<div>\s*<h2>', r'<div><h2>\1. ', a)  # 24.12.2026: номер ошибки в заголовке
    z = next(v for k, v in ZAYAV.items() if slug.startswith(k)); url = 'kalmykovgroup.com' + z[2] + (('&lang=ua' if '?' in z[2] else 'ua') if lang == 'uk' else '')
    cta = f'<div class="cta"><b>{z[1] if lang == "uk" else z[0]}</b><br><a href="https://{html.escape(url)}">{html.escape(url.split("?")[0])}</a></div>' + kanal(slug, lang)
    a = a.replace('<div class="src">', cta + '<div class="src">', 1) if '<div class="src">' in a else a + cta
    m = re.match(r'(.*?[:?])(.*)', h1) or re.match(r'(.*?\.)( .*)', h1) or re.match(r'(\S+ \S+)(.*)', h1)
    pdf(G / f.name.replace('.html', '.pdf'), lang, f'<b>{m.group(1)}</b>{m.group(2)}', date, a, 'tight' if slug.startswith(('vnzh', 'gde')) else 'big')


CHEK = {
 'ru': ('chek-list-arenda', '<b>10 пунктов</b>, которые проверить до подписи договора аренды', 'Испания · бесплатно · проверено 24.12.2026', 'Пройдите по списку до того, как подписать договор и отдать деньги. Здесь собрано то, на чём чаще всего теряют залог', [
  ('Кто собственник', 'Закажите nota simple, это выписка из реестра недвижимости, и сверьте имя с документом того, кто сдаёт. Заказывайте только на официальном сайте registradores.org, потому что посредники берут за то же самое в разы дороже'),
  ('Если сдаёт не собственник', 'Агентство или управляющий должны показать договор с хозяином или доверенность. Если такой бумаги нет, деньги не отдавайте'),
  ('Залог', 'По закону для постоянного жилья залог (fianza) равен 1 месяцу, а дополнительная гарантия не больше 2 месяцев. При временной аренде гарантия не больше 1 месяца'),
  ('Прописка', 'Уточните заранее, что хозяин не против вашей прописки (empadronamiento) по этому адресу. Без неё не оформить многие документы'),
  ('Залог на депозите', 'Хозяин сдаёт вашу fianza на депозит в ведомство региона, в Валенсии это Generalitat. Попросите подтверждение'),
  ('Срок', 'Договор на постоянное жильё продлевается по вашему желанию до 5 лет, а если хозяин компания, то до 7. Временный договор должен содержать настоящую причину, например работу, учёбу или лечение'),
  ('Досрочный выезд', 'Съехать можно после 6 месяцев, если письменно предупредить минимум за 30 дней. В договорах с 8 октября 2026 года компенсации хозяину за это нет. В более старых её платят, только если она прописана, и не больше 1 месяца за каждый оставшийся год'),
  ('Повышение цены', 'Если в договоре нет пункта о пересмотре, цену в течение срока не повышают. Если пункт есть, то до 31.12.2027 без нового соглашения сторон повышение не больше 2 % в год'),
  ('Расходы', 'В договоре должно быть написано, кто платит свет, воду, газ, интернет, взнос за дом (comunidad) и мусор. Налог на недвижимость (IBI) в договорах с 8 октября 2026 года на жильца переложить нельзя'),
  ('Опись при въезде', 'Сделайте фото и список мебели, техники и состояния квартиры и подпишите его с хозяином. Так проще всего вернуть залог при выезде')],
  'Законы об аренде меняются. В этом чек-листе учтён декрет 29/2026, который действует с 8 октября 2026 года', 'Это общий чек-лист, а не юридическая консультация. Источники: закон об аренде LAU, декрет 29/2026, OCU'),
 'uk': ('chek-list-arenda-ua', '<b>10 пунктів</b>, які перевірити до підпису договору оренди', 'Іспанія · безкоштовно · перевірено 24.12.2026', 'Пройдіть за списком до того, як підписати договір і віддати гроші. Тут зібрано те, на чому найчастіше втрачають заставу', [
  ('Хто власник', 'Замовте nota simple, це витяг із реєстру нерухомості, і звірте ім’я з документом того, хто здає. Замовляйте тільки на офіційному сайті registradores.org, бо посередники беруть за те саме в рази дорожче'),
  ('Якщо здає не власник', 'Агентство або керуючий мають показати договір із власником чи довіреність. Якщо такого папера немає, гроші не віддавайте'),
  ('Застава', 'За законом для постійного житла застава (fianza) дорівнює 1 місяцю, а додаткова гарантія не більше 2 місяців. При тимчасовій оренді гарантія не більше 1 місяця'),
  ('Прописка', 'Уточніть заздалегідь, що власник не проти вашої прописки (empadronamiento) за цією адресою. Без неї не оформити багато документів'),
  ('Застава на депозиті', 'Власник здає вашу fianza на депозит у відомство регіону, у Валенсії це Generalitat. Попросіть підтвердження'),
  ('Строк', 'Договір на постійне житло продовжується за вашим бажанням до 5 років, а якщо власник компанія, то до 7. Тимчасовий договір має містити справжню причину, наприклад роботу, навчання або лікування'),
  ('Достроковий виїзд', 'Виїхати можна після 6 місяців, якщо письмово попередити щонайменше за 30 днів. У договорах з 8 жовтня 2026 року компенсації власнику за це немає. У старіших її платять, тільки якщо вона прописана, і не більше 1 місяця за кожен рік, що залишився'),
  ('Підвищення ціни', 'Якщо в договорі немає пункту про перегляд, ціну протягом строку не підвищують. Якщо пункт є, то до 31.12.2027 без нової угоди сторін підвищення не більше 2 % на рік'),
  ('Витрати', 'У договорі має бути написано, хто платить за світло, воду, газ, інтернет, внесок за будинок (comunidad) і сміття. Податок на нерухомість (IBI) у договорах з 8 жовтня 2026 року на орендаря перекласти не можна'),
  ('Опис при заїзді', 'Зробіть фото і список меблів, техніки та стану квартири й підпишіть його з власником. Так найпростіше повернути заставу при виїзді')],
  'Закони про оренду змінюються. У цьому чек-листі враховано декрет 29/2026, який діє з 8 жовтня 2026 року', 'Це загальний чек-лист, а не юридична консультація. Джерела: закон про оренду LAU, декрет 29/2026, OCU'),
 'en': ('rental-checklist-spain-en', '<b>10 things to check</b> before you sign a rental contract in Spain', 'Free · checked on 24 December 2026', 'Go through this list before you sign anything or pay any money. These are the points where tenants most often lose their deposit', [
  ('Who owns the flat', 'Order a nota simple, the land registry extract, and compare the name with the ID of the person renting it out. Use the official site registradores.org only, as resellers charge several times more for the same document'),
  ('If it is not the owner', 'An agency or manager should show you their agreement with the owner or a power of attorney. If they cannot, do not pay'),
  ('Deposit', 'For a permanent home the legal deposit (fianza) is 1 month, and any extra guarantee is 2 months at most. For a temporary let the extra guarantee is 1 month at most'),
  ('Town hall registration', 'Ask in advance whether the landlord agrees to your registration (empadronamiento) at this address. You will need it for many other documents'),
  ('Where the deposit is kept', 'The landlord lodges your fianza with the regional authority, which is the Generalitat in Valencia. Ask for proof'),
  ('Length', 'A contract for a permanent home can be extended for up to 5 years if you want to stay, or 7 if the landlord is a company. A temporary contract has to state a real reason, such as work, studies or medical treatment'),
  ('Leaving early', 'You can leave after 6 months with at least 30 days’ written notice. Contracts signed on or after 8 October 2026 carry no compensation. In older ones you owe it only if the contract says so, up to 1 month’s rent per remaining year'),
  ('Rent increases', 'With no review clause in the contract, the rent stays the same during the term. With a clause, the yearly rise is capped at 2% until 31 December 2027 unless both sides agree something new'),
  ('Bills', 'The contract should say who pays for electricity, water, gas, internet, community fees and rubbish collection. In contracts signed on or after 8 October 2026 the property tax (IBI) cannot be passed on to the tenant'),
  ('Inventory', 'Take photos and list the furniture, appliances and condition of the flat, then sign the list together. It is the easiest way to get your deposit back')],
  'Rental law in Spain changes often. This checklist includes Royal Decree-Law 29/2026, in force since 8 October 2026', 'General information, not legal advice. Sources: Spanish Tenancy Act (LAU), Royal Decree-Law 29/2026, OCU'),
 'es': ('checklist-alquiler-es', '<b>10 puntos que revisar</b> antes de firmar un contrato de alquiler', 'España · gratis · revisado el 24 de diciembre de 2026', 'Repasa esta lista antes de firmar y de pagar. Son los puntos por los que más inquilinos pierden la fianza', [
  ('Quién es el propietario', 'Pide una nota simple del Registro de la Propiedad y compara el nombre con el DNI o NIE de quien alquila. Hazlo solo en la web oficial registradores.org, porque los intermediarios cobran mucho más por lo mismo'),
  ('Si no alquila el dueño', 'La agencia o el gestor debe enseñarte su contrato con el propietario o un poder. Si no lo tiene, no pagues'),
  ('Fianza', 'Para vivienda habitual la fianza legal es de 1 mes y la garantía adicional, de 2 meses como máximo. En el alquiler de temporada la garantía adicional es de 1 mes como máximo'),
  ('Empadronamiento', 'Pregunta antes si el propietario está de acuerdo con que te empadrones en esa dirección. Lo necesitarás para muchos trámites'),
  ('Depósito de la fianza', 'El propietario deposita tu fianza en el organismo de la comunidad autónoma, en Valencia la Generalitat. Pide el justificante'),
  ('Duración', 'El contrato de vivienda habitual se prorroga hasta 5 años si tú quieres seguir, o hasta 7 si el propietario es una empresa. El contrato de temporada tiene que indicar una causa real, como trabajo, estudios o tratamiento médico'),
  ('Irte antes de tiempo', 'Puedes irte pasados 6 meses si avisas por escrito con al menos 30 días. En los contratos firmados desde el 8 de octubre de 2026 no hay indemnización. En los anteriores solo la pagas si lo dice el contrato, y como máximo 1 mes por cada año que quede'),
  ('Subida de la renta', 'Si el contrato no prevé revisión, la renta no sube durante su vigencia. Si la prevé, hasta el 31 de diciembre de 2027 la subida anual sin un nuevo acuerdo es del 2 % como máximo'),
  ('Gastos', 'El contrato debe decir quién paga la luz, el agua, el gas, internet, la comunidad y la basura. En los contratos firmados desde el 8 de octubre de 2026 el IBI no se puede repercutir al inquilino'),
  ('Inventario', 'Haz fotos y una lista de los muebles, los electrodomésticos y el estado del piso, y firmadla los dos. Es la forma más sencilla de recuperar la fianza')],
  'Las normas del alquiler cambian a menudo. Esta lista incluye el Real Decreto-ley 29/2026, en vigor desde el 8 de octubre de 2026', 'Información general, no asesoramiento jurídico. Fuentes: LAU, Real Decreto-ley 29/2026, OCU'),
}


CTA = {'ru': ('Подробно о каждом шаге, с примерами', 'kalmykovgroup.com/polezno/arenda-kvartiry-v-ispanii-polnyy-gayd'),
       'uk': ('Докладно про кожен крок, з прикладами', 'kalmykovgroup.com/polezno/ua/arenda-kvartiry-v-ispanii-polnyy-gayd'),
       'en': ('The full guide to renting in Spain, step by step', 'kalmykovgroup.com/en/guides/renting-apartment-in-spain-guide'),
       'es': ('La guía completa del alquiler en España, paso a paso', 'kalmykovgroup.com/es/guias/alquilar-piso-en-espana-guia-completa')}


def chek(lang):
    name, h1, sub, lead, rows, note, src = CHEK[lang]
    t = ''.join(f'<tr><td class="n">{i}</td><td class="k">{a}</td><td>{b}</td></tr>' for i, (a, b) in enumerate(rows, 1))
    pdf(G / (name + '.pdf'), lang, h1, sub, f'<p>{lead}</p><table>{t}</table><div class="box">{note}</div><p class="muted">{src}</p><div class="cta"><b>{CTA[lang][0]}</b><br><a class="l" href="https://{CTA[lang][1]}">{CTA[lang][1]}</a></div>' + kanal(name, lang), 'chek')


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else ''
    for l in CHEK:
        if w in CHEK[l][0]: chek(l)
    for slug, ls in (('vnzh-posle-vremennoy-zashchity', ('ru', 'uk')), ('lovushki-arendy-v-ispanii', ('ru', 'uk')), ('pochemu-slozhno-snyat-kvartiru-v-ispanii', ('ru', 'uk')), ('shtrafy-v-ispanii', ('ru', 'uk')), ('gde-zhit-v-ispanii-klimat-i-arenda', ('ru', 'uk')), ('oshibki-perehod-s-zashchity-na-vnzh', ('ru', 'uk'))):
        for l in ls:
            if w in slug: gaid(slug, l)

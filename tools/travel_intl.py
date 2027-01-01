#!/usr/bin/env python3
"""Каталог сервисов для поездок на EN и ES: /en/travel/ и /es/viajes/ (10.12.2026, Евгений: «добавляй сервисы по путешествиям на английской
и испанской версии, их уже больше»). Ссылки — только EN/ES-проекты партнёрок (правило «ссылки по языкам»), берутся из intl_build.partners().
Новый сервис: строка в SECTIONS, потом python3 tools/travel_intl.py. Перед этим открыть ссылку в Chrome Евгения (правило 10.12.2026).
Запуск сам вызывается из tools/intl_home.py.
"""
import html, json
from pathlib import Path
import intl_build as ib

SITE = Path(__file__).resolve().parent.parent / 'sait'
U = 'https://images.unsplash.com/%s?auto=format&fit=crop&w=480&h=270&q=70'
DIR = {'en': '/en/travel/', 'es': '/es/viajes/'}

# (раздел EN, раздел ES, фото, [(ключ partners() или (имя, ссылка), описание EN, описание ES)])
def sections(lang):
    p = ib.partners(lang)
    en = lang == 'en'
    ta = 'https://tripadvisor.tpk.ro/' + ('nOfuRelA' if en else 'I3ix07fc')
    ag = 'https://agoda.tpk.ro/' + ('SgITqKpQ' if en else 'XqmweqHG')
    ex = 'https://expedia.tpk.ro/' + ('wzUPtJ6y' if en else 'xmAwGILg')
    return [
        ('Flights', 'Vuelos', 'photo-1436491865332-7a61a109cc05', [
            ('flights', 'Cheap flights across all airlines at once, with a price calendar for the month', 'Vuelos baratos de todas las aerolíneas a la vez, con calendario de precios del mes')]),
        ('Hotels and flats', 'Hoteles y apartamentos', 'photo-1566073771259-6a8506099945', [
            ('ours', 'Our own hotel search: live prices with taxes, cancellation terms shown before you pay', 'Nuestro buscador de hoteles: precios reales con impuestos y condiciones de cancelación antes de pagar'),
            ('booking', 'Hotels and apartments, many with free cancellation', 'Hoteles y apartamentos, muchos con cancelación gratuita'),   # 17.12.2026: из отелей только Booking (+ Plan B, это не отельный поиск) 'Spanish booking site for hotels and flights, book both in one order', 'Web española de hoteles y vuelos, reserva los dos en un solo pedido'),
            (('Plan B Rentals', '/go/planb?src=katalog-' + lang), 'For homeowners: see which travellers are already looking to stay in your town and send them your offer', 'Para propietarios: mira qué viajeros ya buscan alojamiento en tu ciudad y envíales tu oferta')]),
        ('Trains and buses', 'Trenes y autobuses', 'photo-1544620347-c4fd4a3d5957', [
            ('trains', 'Trains and coaches across Spain and Europe in one search', 'Trenes y autobuses por España y Europa en una sola búsqueda'),
            (('Trainline', '/go/trainline?src=katalog-' + lang), 'Renfe, Iryo, Ouigo and European trains in one search, compare prices and journey times', 'Renfe, Iryo, Ouigo y trenes de Europa en una búsqueda, compara precios y duración')]),
        ('Ferries', 'Ferris', 'photo-1500514966906-fe245eea9344', [
            ('ferry', 'Ferries to Mallorca, Ibiza, Menorca, Morocco, Italy and the Canaries, compare companies and take your car', 'Ferris a Mallorca, Ibiza, Menorca, Marruecos, Italia y Canarias, compara navieras y lleva tu coche'),
            (('Ferryhopper', '/go/ferryhopper?src=katalog-' + lang), 'Another ferry site: Balearics, Greece, Italy, Morocco. Handy to compare prices', 'Otra web de ferris: Baleares, Grecia, Italia, Marruecos. Útil para comparar precios'),
            (('Corsica Ferries', '/go/corsica?src=katalog-' + lang), 'Mallorca and Menorca to Corsica, Sardinia and Toulon in France, seasonal routes, you can take your car', 'De Mallorca y Menorca a Córcega, Cerdeña y Tolón (Francia), rutas de temporada, puedes llevar el coche')]),
        ('Car rental', 'Alquiler de coches', 'photo-1449965408869-eaa3f722e40d', [
            ('car', 'All rental companies in one search, free cancellation up to 48 h', 'Todas las empresas de alquiler en una búsqueda, cancelación gratuita hasta 48 h'),
            ('car2', 'Another rental comparison site, often cheaper for long rentals', 'Otro comparador de alquiler, a menudo más barato para alquileres largos')]),
        ('Airport transfers', 'Traslados al aeropuerto', 'photo-1556122071-e404eaedb77f', [
            ('transfer', 'Fixed price, the driver meets you with a name sign', 'Precio fijo, el conductor te espera con un cartel'),
            ('pickup', 'English-speaking driver waiting at arrivals', 'Conductor esperando en la zona de llegadas')]),
        ('Mobile internet (eSIM)', 'Internet en el móvil (eSIM)', 'photo-1512941937669-90a1b58e7e9c', [
            ('simbye', 'eSIM for 190+ countries, discount with code KALMYKOV', 'eSIM para más de 190 países, descuento con el código KALMYKOV'),
            ('esim', 'eSIM for 200+ countries, set up in a couple of minutes', 'eSIM para más de 200 países, se instala en un par de minutos'),
            ('esim2', 'The best-known eSIM shop, packs by country or for all of Europe', 'La tienda de eSIM más conocida, paquetes por país o para toda Europa'),
            ('esim3', 'Mobile data abroad without roaming', 'Datos móviles en el extranjero sin roaming'),
            (('Saily', '/go/saily?src=katalog-' + lang), 'eSIM from the makers of NordVPN, plans by country or for all of Europe', 'eSIM de los creadores de NordVPN, planes por país o para toda Europa')]),
        ('VPN', 'VPN', 'photo-1563986768609-322da13575f3', [
            ('vpn', 'Your home banking, streaming and sites from abroad, safe on public Wi-Fi. From €2.99 a month on the 2-year plan (Dec 2026)', 'La banca, las plataformas y las webs de tu país desde fuera, seguro en wifi pública. Desde 2,99 € al mes con el plan de 2 años (dic. 2026)'),
            ('vpn2', 'Cheaper VPN, one plan for every device in the family. From €2.09 a month on the 2-year plan (Dec 2026)', 'VPN más barata, una suscripción para todos los dispositivos de la familia. Desde 2,09 € al mes con el plan de 2 años (dic. 2026)')]),
        ('Tours and tickets', 'Tours y entradas', 'photo-1488646953014-85cb44e25828', [
            ('tours', 'Tours, day trips and skip-the-line tickets with easy cancellation', 'Tours, excursiones y entradas sin colas, cancelación fácil'),
            ('tours2', 'Guided tours in Valencia, Barcelona, Madrid and worldwide', 'Tours guiados en Valencia, Barcelona, Madrid y todo el mundo'),
            (('Tripadvisor', ta), 'Top-rated things to do, with reviews from travellers', 'Las actividades mejor valoradas, con opiniones de viajeros'),
            (('TUI Musement', '/go/tui?src=katalog-' + lang), 'Tours, museum tickets, theme parks and water parks in Spain and worldwide', 'Excursiones, entradas a museos, parques temáticos y acuáticos en España y todo el mundo'),
            ('citypass', 'Barcelona city pass: top sights on one ticket', 'Pase de Barcelona: museos y visitas en una sola entrada'),
            ('waxmuseum', 'Barcelona Wax Museum, tickets online', 'Museo de Cera de Barcelona, entradas online'),
            (('Go City', '/go/gocity?src=katalog-' + lang), 'One pass for museums and tours in Barcelona, Madrid and other cities, cheaper if you plan to see a lot', 'Un pase para museos y visitas en Barcelona, Madrid y otras ciudades, sale más barato si vas a ver mucho'),
            (('SAILO', '/go/sailo?src=katalog-' + lang), 'Rent a boat or a yacht for a day or a week, with or without a skipper, in Valencia, the Balearics and 1000 places worldwide', 'Alquila un barco o un velero por un día o una semana, con o sin patrón, en Valencia, Baleares y 1000 destinos del mundo')]),
        ('Travel insurance', 'Seguro de viaje', 'photo-1527631746610-bca00a040d60', [
            ('insurance2', 'Travel medical insurance online in a couple of minutes', 'Seguro médico de viaje online en un par de minutos'),
            # 01.01.2027 (Евгений): IATI первой, пока Avast блокирует сайт AXA (URL:Blacklist). Разблокируют — вернуть AXA выше
            (('IATI' if lang == 'es' else 'IATI Insurance', '/go/' + ('iati' if lang == 'es' else 'iatiglobal') + '?src=katalog-' + lang), 'Travel medical insurance, options for long trips and visas', 'Seguro médico de viaje, opciones para viajes largos y visados'),
            (('AXA', '/go/axa?src=katalog-' + lang), 'Travel insurance from a big insurer, policy by email right after payment', 'Seguro de viaje de una gran aseguradora, la póliza llega por email al pagar')]),
        ('Flight delayed or cancelled', 'Vuelo retrasado o cancelado', 'photo-1530521954074-e64f6810b32d', [
            ('claim', 'Under EU rules a delay of 3+ hours may entitle you to compensation. They check and claim for you', 'Con las normas de la UE, un retraso de 3 horas o más puede dar derecho a compensación. Lo revisan y reclaman por ti'),
            ('claim2', 'Another service that checks your flight and files the claim', 'Otro servicio que revisa tu vuelo y presenta la reclamación'),
            ('travelpass', 'Automatic protection for delays on your trips', 'Protección automática ante retrasos en tus viajes')]),
        ('Luggage storage', 'Consigna de equipaje', 'photo-1553913861-c0fddf2619ee', [
            ('storage', 'Leave your suitcase in the city for a few hours', 'Deja la maleta en la ciudad unas horas')]),
        ('Camping and glamping', 'Camping y glamping', 'photo-1504280390367-361c6d9f38f4', [
            (('Campcation', '/go/kemping?src=katalog-' + lang), 'Campsites and glamping in Spain and Europe', 'Campings y glamping en España y Europa'),
            (('WattCycle', '/go/wattcycle?src=katalog-' + lang), 'Lithium batteries for campervans, boats and off-grid solar, power without hook-up', 'Baterías de litio para autocaravana, barco y placas solares, energía sin enchufe')]),
    ]


TX = {
    'en': dict(title='Travel services for Spain and Europe — %d services | Kalmykov Group', h='Travel services for Spain and Europe',
               desc='Checked travel services: cheap flights, hotels, trains, ferries, car rental, airport transfers, eSIM, tours, insurance and flight delay compensation.',
               lead='%d services people use when travelling to, from and around Spain. Every link is checked, the price is the same as on the service website',
               go='Open', back='← Home', cats='Categories', note='Ad. Affiliate links: the price is the same for you, the service pays us a small commission'),
    'es': dict(title='Servicios de viaje para España y Europa — %d servicios | Kalmykov Group', h='Servicios de viaje para España y Europa',
               desc='Servicios de viaje comprobados: vuelos baratos, hoteles, trenes, ferris, alquiler de coches, traslados, eSIM, tours, seguro y reclamación por retrasos.',
               lead='%d servicios que se usan para viajar a España, desde España y por España. Todos los enlaces están comprobados y el precio es el mismo que en la web del servicio',
               go='Abrir', back='← Inicio', cats='Categorías', note='Publicidad. Enlaces de afiliado: para ti el precio es el mismo y el servicio nos paga una pequeña comisión'),
}


def count(lang):
    return sum(len(s[3]) for s in sections(lang))


def page(lang):
    p = ib.partners(lang); x = TX[lang]; en = lang == 'en'
    secs, nav = [], []
    for i, (sen, ses, ph, items) in enumerate(sections(lang)):
        name = sen if en else ses; sid = 's%d' % i
        nav.append(f'<a href="#{sid}">{html.escape(name)}</a>')
        cards = ''
        for key, den, des in items:
            nm, url = (key if isinstance(key, tuple) else p[key][:2])
            cards += (f'<a class="it" href="{html.escape(url)}" target="_blank" rel="sponsored noopener"><b>{html.escape(nm)}</b>'
                      f'<span>{html.escape(den if en else des)}</span><i>{x["go"]}</i></a>')
        secs.append(f'<section class="sec" id="{sid}"><div class="ph" style="background-image:url({U % ph})"><h2><span>{html.escape(name)}</span></h2></div><div class="grid">{cards}</div></section>')
    n = count(lang)
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="https://kalmykovgroup.com{u}">' for l, u in (('ru', '/poezdki/'), ('en', DIR['en']), ('es', DIR['es'])))
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(x['title'] % n)}</title><meta name="description" content="{html.escape(x['desc'])}">
<link rel="canonical" href="https://kalmykovgroup.com{DIR[lang]}">{alt}
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#101F3B">
<link rel="stylesheet" href="/kg-pages.css?v=1">
<style>
.w{{max-width:1240px;margin:0 auto}} .cats{{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 20px}} .cats a{{padding:7px 12px;border:1px solid #E3E8EF;border-radius:999px;background:#fff;color:#101F3B;text-decoration:none;font-size:14px}}
.sec{{margin:0 0 26px;scroll-margin-top:70px}} .sec .ph{{height:120px;border-radius:14px;background:#E8ECF2 center/cover no-repeat;display:flex;align-items:flex-end;margin:0 0 12px}}
.sec .ph h2{{margin:0;padding:12px 16px;font-size:20px}} .sec .ph h2 span{{background:rgba(16,31,59,.82);color:#fff;padding:6px 12px;border-radius:10px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}}
.grid .it{{display:flex;flex-direction:column;gap:6px;padding:14px;background:#fff;border:1px solid #E3E8EF;border-radius:14px;text-decoration:none;color:#5D6B80;box-shadow:0 8px 24px rgba(16,31,59,.05)}}
.grid .it b{{color:#101F3B;font-size:16px}} .grid .it span{{font-size:14px;line-height:1.45}} .grid .it i{{font-style:normal;font-weight:700;color:#8A6A1E;margin-top:auto}}
.note{{font-size:12.5px;color:#718096;margin-top:18px}}
</style></head>
<body><div class="w"><a class="back" href="/{lang}/">{x['back']}</a>
<div class="hero"><h1>{html.escape(x['h'])}</h1><p>{html.escape(x['lead'] % n)}</p></div>
<nav class="cats" aria-label="{x['cats']}">{''.join(nav)}</nav>
{''.join(secs)}
<p class="note">{html.escape(x['note'])}</p>
</div></body></html>
'''


def main():
    sm = SITE / 'sitemap.xml'
    for lang in DIR:
        d = SITE / DIR[lang].strip('/'); d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(page(lang), encoding='utf-8')
        t = sm.read_text(encoding='utf-8'); loc = 'https://kalmykovgroup.com' + DIR[lang]
        if loc not in t: sm.write_text(t.replace('</urlset>', '<url><loc>%s</loc></url>\n</urlset>' % loc), encoding='utf-8')
        print('поездки', lang, count(lang), 'сервисов')


if __name__ == '__main__':
    main()

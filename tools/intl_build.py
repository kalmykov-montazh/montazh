#!/usr/bin/env python3
# Английская (/en/) и испанская (/es/) версии kalmykovgroup.com — решение Евгения 22.11.2026.
# Международный сайт: ТОЛЬКО международные сервисы (билеты, отели, авто, трансферы, eSIM, экскурсии,
# компенсация за рейс). Никакой недвижимости, разборов договоров, ипотеки, страховки и личных партнёров.
# Дизайн берётся из sait/index.html (стили + блок «Поездки» между <!--trip--> и <!--/trip-->), тексты переводятся.
#
# Статьи: sait/en/_src/<адрес>.md и sait/es/_src/<адрес>.md — формат как в «Полезном» (tools/polezno_build.py):
#   шапка «ключ: значение» до строки «---»: title, description, date (ГГГГ-ММ-ДД), tema, kind (guide|news),
#   cta (через запятую: flights, hotels, car, transfer, esim, tours, claim, trains, storage) — кнопки сервисов внизу статьи,
#   alt_ru / alt_en / alt_es — адрес той же статьи на другом языке (для переключателя и hreflang).
#   Текст: «## Заголовок», абзацы через пустую строку, «- пункт», «1. шаг», «> плашка», **жирный**, [текст](ссылка)
#
# Запуск: python3 tools/intl_build.py — делает /en/, /es/, статьи, списки, юр. страницы, sitemap.xml
import re, html, json, datetime, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from polezno_build import render, inline, esc, faq_ld, after_first_p, og_foto          # тот же разбор текста статей
from ua_build import translate                         # тот же переводчик блока «Поездки»

SITE = Path(__file__).resolve().parent.parent / 'sait'
BASE = 'https://kalmykovgroup.com'
I18N = SITE / '_i18n'
TODAY = datetime.date.today().isoformat()

# ── партнёрские ссылки по языкам ─────────────────────────────────────────────────────────────
def dc(lang, path=''):  # DiscoverCars: /es/<путь> — по-испански, без префикса — по-английски
    return f'https://www.discovercars.com/{"es/" if lang == "es" else ""}{path}?a_aid=kalmykovgroup'.replace('.com/?', '.com/?')

GOCITY_SALE_END = '2026-12-01'
def gocity(lang):
    en = lang == 'en'
    if TODAY <= GOCITY_SALE_END:
        return ('Go City — Black Friday −10%' if en else 'Go City — Black Friday −10 %',
                'https://kalmykovgroup.com/go/tp/gocity/umxcBnLk' if en else 'https://kalmykovgroup.com/go/tp/gocity/jFa1dnHQ',
                ('City pass for Barcelona or Madrid: museums and tours on one ticket. 10% off selected passes '
                 '27 Nov – 1 Dec, the code is shown after you click') if en else
                ('Pase turístico de Barcelona o Madrid: museos y tours con una sola entrada. 10 % de descuento en pases '
                 'seleccionados del 27 nov al 1 dic, el código aparece al hacer clic'))
    return ('Go City', 'https://kalmykovgroup.com/go/tp/gocity/sjeqWc8B' if en else 'https://kalmykovgroup.com/go/tp/gocity/kYFHa8Ld',
            'City pass for Barcelona or Madrid: museums and tours on one ticket' if en else
            'Pase turístico de Barcelona o Madrid: museos y tours con una sola entrada')

# 28.11.2026 (суббота, ЧАСТЬ Г): акции Travelpayouts Tools → Promo codes, ссылки проектов EN/ES.
# До даты конца — промо-ссылка и подпись со скидкой, потом сама возвращается обычная ссылка и подпись.
YESIM_SALE_END = '2027-02-28'      # Yesim −20% на первую покупку по коду YESIMX. 24.12.2026 проверено в корзине: сам по ссылке код не показывается, поэтому пишем его. В кабинете Travelpayouts срока нет, после этой даты перепроверить
def yesim(lang):
    en = lang == 'en'
    if TODAY <= YESIM_SALE_END:
        return ('Yesim — 20% off, code YESIMX' if en else 'Yesim — 20 % de descuento, código YESIMX',
                'https://kalmykovgroup.com/go/tp/yesim/ryGZk5gU' if en else 'https://kalmykovgroup.com/go/tp/yesim/laKWgO1o',
                ('eSIM data for Spain and 200+ countries. 20% off your first purchase, '
                 'enter the code YESIMX at checkout') if en else
                ('eSIM con datos para España y más de 200 países. 20 % de descuento en la primera compra '
                 'con el código YESIMX al pagar'))
    return ('Yesim', 'https://kalmykovgroup.com/go/tp/yesim/PINKVK34?erid=2VtzqvYUdeo',
            'eSIM data for Spain and 200+ countries' if en else 'eSIM con datos para España y más de 200 países')

BOOKING_SALE_END = '2027-01-06'    # Booking.com Late Escape Deals от −15%, бронь до 07.01.2027 09:59 CET
def booking(lang):
    en = lang == 'en'
    if TODAY <= BOOKING_SALE_END:
        return ('Booking.com — Late Escape Deals' if en else 'Booking.com — Ofertas Late Escape',
                'https://kalmykovgroup.com/go/tp/booking/an89zfmG' if en else 'https://kalmykovgroup.com/go/tp/booking/HGflL3En',
                ('From 15% off at hotels with the Late Escape Deal label, stays until 7 Jan 2027. '
                 'The discount is applied automatically') if en else
                ('Desde un 15 % de descuento en alojamientos con la etiqueta Late Escape Deal, estancias hasta el 7 de enero de 2027. '
                 'El descuento se aplica solo'))
    return ('Booking.com', 'https://booking.tpk.ro/' + ('NT81xF6A' if en else 'UiQARjKq'),
            'Hotels and apartments, often with free cancellation — book in the same visit' if en else 'Hoteles y apartamentos, muchos con cancelación gratuita')

def partners(lang):
    en = lang == 'en'
    return {
        'flights': ('Aviasales', f'https://www.aviasales.com/?marker=809770.{lang}&locale={lang}&currency=eur',
                    'Compare hundreds of airlines and agencies' if en else 'Compara cientos de aerolíneas y agencias'),
        # 18.12.2026 («да» Евгения, главнее 17.12): на EN/ES первым наш поиск отелей, Booking вторым
        'ours': ('Kalmykov Group Hotels', f'https://kalmykovgroup.com/go/oteli?src=site{lang}',
                 'Our own hotel search: live prices with taxes and cancellation terms before you pay' if en else 'Nuestro buscador de hoteles: precios reales con impuestos y condiciones de cancelación antes de pagar'),
        'fallas': ('Hotels for Las Fallas, 15–20 March' if en else 'Hoteles para las Fallas, 15–20 de marzo', f'https://kalmykovgroup.com/go/falyas?src=site{lang}',
                   'Live prices in Valencia for the main days of the festival' if en else 'Precios reales en Valencia para los días grandes'),
        'hotels': booking(lang),   # 17.12.2026 (Евгений): на EN/ES из отельных сервисов только Booking, Trip.com убран
        'car': ('DiscoverCars', dc(lang),
                'All rental companies in one search, free cancellation up to 48 h' if en else 'Todas las empresas de alquiler en una búsqueda, cancelación gratuita hasta 48 h'),
        'car_vlc': ('DiscoverCars', dc(lang, 'spain/valencia/vlc'),
                    'Cars at Valencia Airport, free cancellation' if en else 'Coches en el aeropuerto de Valencia, cancelación gratuita'),
        'transfer': ('Kiwitaxi', 'https://kalmykovgroup.com/go/tp/kiwitaxi/MxN3zjHJ?erid=2VtzqvZxcw9',
                     'Fixed price, driver meets you with a name sign' if en else 'Precio fijo, el conductor te espera con un cartel'),
        'pickup': ('Welcome Pickups', 'https://kalmykovgroup.com/go/tp/_/JMVdf3FU?erid=2VtzqvbScDV',
                   'English-speaking driver waiting at arrivals' if en else 'Conductor esperando en la zona de llegadas'),
        # 28.11.2026: Simbye (Awin, 20 %) с промокодом KALMYKOV −15 % — первым в блоке eSIM
        'simbye': ('Simbye — 15% off, code KALMYKOV' if en else 'Simbye — 15 % de descuento, código KALMYKOV',
                   'https://www.awin1.com/cread.php?awinmid=107814&awinaffid=3169689&clickref=' + lang + '-esim-book&ued=' + ('https%3A%2F%2Fsimbye.com%2Fdiscount%2FKALMYKOV' if en else 'https%3A%2F%2Fsimbye.com%2Fdiscount%2FKALMYKOV%3Fredirect%3D%2Fes'),
                   'eSIM for Spain and 190+ countries. The discount is applied through this link' if en else 'eSIM para España y más de 190 países. El descuento se aplica con este enlace'),
        'esim': yesim(lang),   # 28.11.2026: до 28.02.2027 — акция −20%
        'esim2': ('Airalo', 'https://kalmykovgroup.com/go/tp/airalo/VEBEeOcy?erid=2VtzqveQanB',
                  'The best-known eSIM store: Spain or all of Europe' if en else 'La tienda de eSIM más conocida: España o toda Europa'),
        'booking': booking(lang),   # 28.11.2026: до 06.01.2027 — Late Escape Deals
        'tours2': ('Viator', 'https://viator.tpk.ro/' + ('UFudzZpf' if en else 'VGcVd3bS'),
                   'Tours and day trips from Tripadvisor\'s booking site' if en else 'Tours y excursiones de la plataforma de Tripadvisor'),
        'tours': ('GetYourGuide', 'https://kalmykovgroup.com/go/tp/getyourguide/YzOdxjGC?erid=2VtzqwNw26b',
                  'Tours, tickets and day trips with free cancellation' if en else 'Tours, entradas y excursiones con cancelación gratuita'),
        # 29.12.2026 (Евгений): по компенсациям первый AirHelp (адрес и язык — в sait/functions/go/[key].js), Compensair второй
        'claim': ('AirHelp', f'https://kalmykovgroup.com/go/kompensaciya?src=site{lang}',
                  'Free check: are you owed up to €600? The fee, 35%, is only taken if you win' if en else 'Comprueba gratis si te corresponden hasta 600 €. La comisión, un 35 %, solo se cobra si ganas'),
        'claim2': ('Compensair', 'https://kalmykovgroup.com/go/tp/compensair/lAi8i3Do?erid=2VtzqvygRSf',
                  'Check in 2 minutes if you are owed up to €600' if en else 'Comprueba en 2 minutos si te corresponden hasta 600 €'),
        # 04.12.2026: AirHelp TravelPass (20,8 %, решение Евгения) — годовая защита поездок. Промокод −9 % до 31.12.2026
        # работает ТОЛЬКО через спецссылку из Tools → Promo codes (код TPO9 публично не показывать — правило Travelpayouts).
        # Ссылки своих проектов: EN 605856, ES 605857. После 31.12 — заменить на обычную ссылку программы
        # 10.12.2026: спецссылки с промокодом (airhelp.tpk.ro/ONt7x4Vb, 281jUPyU) перестали открываться — обычные полные ссылки программы, без обещания скидки
        'travelpass': ('AirHelp TravelPass',
                       'https://tp.media/r?campaign_id=120&marker=809770&p=9139&trs=605856&u=https%3A%2F%2Fwww.airhelp.com%2Fen%2F' if en else 'https://tp.media/r?campaign_id=120&marker=809770&p=9139&trs=605857&u=https%3A%2F%2Fwww.airhelp.com%2Fes%2F',
                       'Annual trip protection: delay payouts, lounges and Fast Track, eSIM' if en else
                       'Protección anual de viajes: pagos por retrasos, salas VIP y Fast Track, eSIM'),
        # 26.11.2026: Go City — городские пропуска (музеи и экскурсии одним билетом), ссылки проектов EN/ES.
        # До 01.12.2026 включительно — ссылка с промокодом Чёрной пятницы (−10%, Tools → Promo codes),
        # потом сама переключается на обычную ссылку и обычную подпись
        'citypass': gocity(lang),
        # 30.11.2026: Radical Storage — камеры хранения (гайд «Luggage storage in Valencia»), ставка 10% с 01.12.2026.
        # Ссылки своих проектов: EN 605856, ES 605857
        'storage': ('Radical Storage', 'https://radicalstorage.tpk.ro/' + ('pXSE2KQv' if en else 'HnXUo3lB'),
                    'Leave your bags in a verified shop or café near stations, the Old Town or the port, free cancellation' if en else
                    'Deja tus maletas en una tienda o cafetería verificada cerca de estaciones, el centro o el puerto, cancelación gratuita'),
        # 01.12.2026: Omio (поезда и автобусы, 6%, кука 30 дн.) — проекты EN 605856 / ES 605857, cta: trains
        'trains': ('Omio', 'https://omio.tpk.ro/' + ('scakTqoP' if en else 'qltNwyWX'),
                   'Trains and buses across Spain and Europe in one search' if en else 'Trenes y autobuses por España y Europa en una sola búsqueda'),
        # 06.12.2026: VPN (CJ) — NordVPN 40 %, Surfshark 40 %
        'vpn': ('NordVPN', 'https://www.tkqlhce.com/click-101952002-15545954',
                'Use your home banking, streaming and sites from Spain, and stay safe on public Wi-Fi' if en else
                'Usa la banca, las plataformas y las webs de tu país desde fuera, y navega seguro en wifi pública'),
        'vpn2': ('Surfshark', 'https://www.dpbolvw.net/click-101952002-15438560',
                 'Cheaper VPN, one plan for every device in the family' if en else 'VPN más barata, una suscripción para todos los dispositivos de la familia'),
        # 09.12.2026: покупки — Gshopper (техника), Newchic (одежда, рынок ES), AliExpress (CJ); cta: tech, clothes, ali
        'tech': ('Gshopper', 'https://kalmykovgroup.com/go/tehnika?src=art_' + lang,
                 'Xiaomi, OPPO and Vivo phones, tablets and robot vacuums, including models not sold in Spain. Choose Global Version and compare prices first' if en else
                 'Móviles Xiaomi, OPPO y Vivo, tablets y robots aspiradores, incluso modelos que no se venden en España. Elige Global Version y compara precios'),
        # 30.12.2026: HONOR 5 % вместо Gshopper (с 02.01.2027 платит 2 %)
        'honor': ('HONOR', 'https://kalmykovgroup.com/go/honor?src=art_' + lang,
                  'Official HONOR shop in Spain: phones, tablets, laptops and smartwatches with a Spanish guarantee' if en else
                  'Tienda oficial de HONOR en España: móviles, tablets, portátiles y relojes con garantía española'),
        'clothes': ('Newchic', 'https://kalmykovgroup.com/go/odezhda?src=art_' + lang,
                    "Affordable women's clothing, about $14–42 per item, delivered to Spain" if en else 'Ropa de mujer a buen precio, unos 14–42 dólares por prenda, con envío a España'),
        # 10.12.2026: Tradedoubler — паромы Direct Ferries; cta: ferry, lamps, linen
        'ferry': ('Direct Ferries', 'https://kalmykovgroup.com/go/paromy?src=art_' + lang,
                  'Compare ferry routes and prices to Mallorca, Ibiza, Morocco and Italy, with or without a car' if en else
                  'Compara rutas y precios de ferris a Mallorca, Ibiza, Marruecos e Italia, con o sin coche'),
        'coffee': ("De'Longhi", 'https://kalmykovgroup.com/go/delonghi?src=art_' + lang,
                  'Bean-to-cup, espresso and capsule machines from the official shop in Spain' if en else 'Cafeteras superautomáticas, de bomba y de cápsulas en la tienda oficial'),   # 29.12.2026
        'horeca': ('Expondo', 'https://kalmykovgroup.com/go/expondo?src=art_' + lang,
                  'Equipment for cafés, workshops and salons, free delivery in Spain' if lang == 'en' else 'Equipamiento para hostelería, taller y estética, entrega gratuita en España'),   # 28.12.2026
        'lamps': ('Minspira', 'https://kalmykovgroup.com/go/lampy?src=art_' + lang,
                  'Ceiling, table and floor lamps delivered in Spain' if en else 'Lámparas de techo, mesa y pie con envío en España'),
        'linen': ('Resuinsa Home', 'https://kalmykovgroup.com/go/tekstil?src=art_' + lang,
                  'Bed linen, towels and throws from a Spanish maker' if en else 'Ropa de cama, toallas y mantas de un fabricante español'),
        # 17.12.2026 (совещание с GPT и Muse): блок «по теме» — свои страницы партнёров, они платят больше магазинов
        'lawyers': ('Immigration lawyers — free first consultation' if en else 'Abogados de extranjería — primera consulta gratis',
                    ('/en/lawyers/' if en else '/es/abogados/') + '?src=art_' + lang,
                    'Residence permits, arraigo, nationality and taxes. Free first consultation with the lawyers I work with' if en else
                    'Residencia, arraigo, nacionalidad e impuestos. Primera consulta gratis con los abogados con los que trabajo'),
        'mortgage': ('Mortgage in Spain — a broker compares banks for you' if en else 'Hipoteca en España — un bróker compara bancos por ti',
                     ('/en/mortgage/' if en else '/es/hipoteca/') + '?src=art_' + lang,
                     'Also for non-residents and after a bank has said no' if en else 'También para no residentes y después de un no del banco'),
        'schools': ('Spanish schools in Valencia' if en else 'Escuelas de español en Valencia',
                    ('/en/schools/' if en else '/es/escuelas/') + '?src=art_' + lang,
                    'Courses, DELE exam prep and the student visa, with a form straight to the school' if en else
                    'Cursos, preparación del DELE y visado de estudiante, con formulario directo a la escuela'),
        'light': ('Iberdrola — electricity and gas', 'https://kalmykovgroup.com/go/iberdrola?src=art_' + lang,
                  'Compare your bill with Iberdrola tariffs and switch online in a few minutes' if en else
                  'Compara tu factura con las tarifas de Iberdrola y cámbiate online en unos minutos'),
        'ali': ('AliExpress', 'https://kalmykovgroup.com/go/alinovym?src=art_' + lang,
                'Chargers, cables, accessories and small items, discount on your first order' if en else 'Cargadores, cables, complementos y cosas pequeñas, descuento en el primer pedido'),
        # 06.12.2026: Addrevenue (канал 3472925, все языки) — для гайдов EN/ES
        'insurance2': ('Fit 2 Trip', 'https://addrevenue.io/t?a=987640&c=3472925' + ('&u=https%3A%2F%2Fwww.fit2trip.es%2Fen' if en else ''),
                       'Travel insurance online in a couple of minutes' if en else 'Seguro de viaje online en un par de minutos'),
        'esim3': ('Amigo eSIM', 'https://addrevenue.io/t?a=987928&c=3472925',
                  'Mobile data abroad without roaming' if en else 'Datos móviles en el extranjero sin roaming'),
        'english': ('Talkual',   # ключ старый; это фрукты и овощи, не ставить под темы про английский
                    'https://addrevenue.io/t?a=987553&c=3472925',
                    'Fruit and vegetable boxes from the farm, delivered' if en else 'Cajas de fruta y verdura de la huerta a domicilio'),   # 10.12.2026: Talkual — это фрукты и овощи, не английский
        'waxmuseum': ('Barcelona Wax Museum' if en else 'Museo de Cera de Barcelona', 'https://addrevenue.io/t?a=987700&c=3472925',
                      'Tickets online, on the Ramblas' if en else 'Entradas online, en las Ramblas'),
        'pets': ('Petplan', 'https://addrevenue.io/t?a=986089&c=3472925&l=561',
                 'Dog and cat insurance in Spain' if en else 'Seguro para perros y gatos en España'),
        'pets2': ('Petgood', 'https://addrevenue.io/t?a=985509&c=3472925',
                  'Pet food and supplies delivered in Spain' if en else 'Comida y accesorios para mascotas con envío en España'),
        'car2': ('Economybookings', 'https://kalmykovgroup.com/go/tp/economybookings/P0O35S8l',
                 'Another car rental comparison, airports and cities' if en else 'Otro comparador de alquiler de coches, aeropuertos y ciudades'),
    }
# ── 25.11.2026: на /en/ и /es/ — только ссылки проектов Travelpayouts EN (605856) и ES (605857) ──────
# (правило Евгения 24.11: русские ссылки на EN/ES не ставим). Ссылки русского проекта заменяются после сборки.
# 28.11.2026: EN/ES проекты открыты (44 программы) — GetYourGuide, Trip.com, Economybookings переведены на EN/ES,
# добавлены Booking и Viator (партнёры 'booking', 'tours2'). Welcome Pickups и приложение Aviasales
# пока из русского проекта: в EN/ES их нет или нужна готовая ссылка бренда — заменить, когда откроются
# (файл проекта «Travelpayouts — проекты EN и ES»).
RELINK = {
  'en': {'yesim.tpk.ro/PINKVK34': 'yesim.tpk.ro/P3EoaA79',
         'airalo.tpk.ro/VEBEeOcy': 'airalo.tpk.ro/9SV4RThp', 'airalo.tpk.ro/EhQQaywr': 'airalo.tpk.ro/9SV4RThp',
         'kiwitaxi.tpk.ro/MxN3zjHJ': 'kiwitaxi.tpk.ro/11m18X2U', 'kiwitaxi.tpk.ro/tFXbV8DW': 'kiwitaxi.tpk.ro/11m18X2U',
         'kiwitaxi.tpk.ro/nmvjy52X': 'kiwitaxi.tpk.ro/11m18X2U', 'kiwitaxi.tpk.ro/hZWgyn6u': 'kiwitaxi.tpk.ro/11m18X2U',
         'kiwitaxi.tpk.ro/zHLRijVY': 'kiwitaxi.tpk.ro/11m18X2U', 'kiwitaxi.tpk.ro/gqeFYqIK': 'kiwitaxi.tpk.ro/11m18X2U',
         'compensair.tpk.ro/lAi8i3Do': 'compensair.tpk.ro/yNP2m9JU',
         'getyourguide.tpk.ro/YzOdxjGC': 'getyourguide.tpk.ro/NcNMhyj4',
         'trip.tpk.ro/uSJdIAwK': 'trip.tpk.ro/Tx49R9gG', 'trip.tpk.ro/h7bJ0rc1': 'trip.tpk.ro/Tx49R9gG',
         'economybookings.tpk.ro/P0O35S8l': 'economybookings.tpk.ro/M9vBR2H3'},
  'es': {'yesim.tpk.ro/PINKVK34': 'yesim.tpk.ro/yAGmI4AL',
         'airalo.tpk.ro/VEBEeOcy': 'airalo.tpk.ro/TzviVL3v', 'airalo.tpk.ro/EhQQaywr': 'airalo.tpk.ro/TzviVL3v',
         'kiwitaxi.tpk.ro/MxN3zjHJ': 'kiwitaxi.tpk.ro/4SiOYekY', 'kiwitaxi.tpk.ro/tFXbV8DW': 'kiwitaxi.tpk.ro/4SiOYekY',
         'kiwitaxi.tpk.ro/nmvjy52X': 'kiwitaxi.tpk.ro/4SiOYekY', 'kiwitaxi.tpk.ro/hZWgyn6u': 'kiwitaxi.tpk.ro/4SiOYekY',
         'kiwitaxi.tpk.ro/zHLRijVY': 'kiwitaxi.tpk.ro/4SiOYekY', 'kiwitaxi.tpk.ro/gqeFYqIK': 'kiwitaxi.tpk.ro/4SiOYekY',
         'compensair.tpk.ro/lAi8i3Do': 'compensair.tpk.ro/2RyQeKBg',
         'getyourguide.tpk.ro/YzOdxjGC': 'getyourguide.tpk.ro/Aois9paS',
         'trip.tpk.ro/uSJdIAwK': 'trip.tpk.ro/vyUr1Cnr', 'trip.tpk.ro/h7bJ0rc1': 'trip.tpk.ro/vyUr1Cnr',
         'economybookings.tpk.ro/P0O35S8l': 'economybookings.tpk.ro/lkDQClB0'},
}

def relink_all():
    import re as _re
    n = 0
    for lang, m in RELINK.items():
        for f in (SITE / lang).rglob('*.html'):
            s = f.read_text(encoding='utf-8'); o = s
            for a, b in m.items():
                # erid относится к старой ссылке — убираем его вместе с ней
                s = _re.sub(r'https://' + _re.escape(a) + r'(\?erid=[A-Za-z0-9]+)?', 'https://' + b, s)
                # 10.12.2026: та же ссылка в виде нашего адреса /go/tp/<поддомен>/<код> (tools/kg_v2.py, Avast блокирует tpk.ro)
                ga = 'kalmykovgroup.com/go/tp/' + a.replace('.tpk.ro/', '/')
                gb = 'kalmykovgroup.com/go/tp/' + b.replace('.tpk.ro/', '/')
                s = _re.sub(r'https://' + _re.escape(ga) + r'(\?erid=[A-Za-z0-9]+)?', 'https://' + gb, s)
            if s != o:
                f.write_text(s, encoding='utf-8'); n += 1
    return n

# 04.12.2026: карточка AirHelp TravelPass в полосе акций главной EN/ES — сразу после Compensair, сама скрывается после 31.12
TP_PROMO = {
  'en': ('https://tp.media/r?campaign_id=120&marker=809770&p=9139&trs=605856&u=https%3A%2F%2Fwww.airhelp.com%2Fen%2F', 'Trip protection', 'AirHelp TravelPass: delays, lounges, eSIM'),
  'es': ('https://tp.media/r?campaign_id=120&marker=809770&p=9139&trs=605857&u=https%3A%2F%2Fwww.airhelp.com%2Fes%2F', 'Protección de viajes', 'AirHelp TravelPass: retrasos, salas VIP, eSIM'),
}
def travelpass_promo():
    import re as _re
    n = 0
    for lang, (url, b, sub) in TP_PROMO.items():
        f = SITE / lang / 'index.html'
        if not f.exists(): continue
        s = f.read_text(encoding='utf-8')
        if 'airhelp.tpk.ro' in s or 'campaign_id=120&' in s or 'campaign_id=120&amp;' in s: continue
        card = (f'<a href="{url}" target="_blank" rel="sponsored noopener" data-until="2026-12-31"><span class="fire" '
                'style="background-image:url(https://images.unsplash.com/photo-1436491865332-7a61a109cc05?auto=format&amp;fit=crop&amp;w=120&amp;h=120&amp;q=70)"></span>'
                f'<span><b>{b}</b><br>{sub}</span></a>')
        m = _re.search(r'<a href="https://(?:compensair\.tpk\.ro/|kalmykovgroup\.com/go/tp/compensair/)[^"]+"[^>]*>.*?</a>', s)
        if not m: continue
        s = s[:m.end()] + '\n' + card + s[m.end():]
        f.write_text(s, encoding='utf-8'); n += 1
    return n

CTA_ALIAS = {'hotels': ['ours', 'booking'], 'tours': ['tours', 'tours2'], 'esim': ['simbye', 'esim', 'esim2'], 'transfer': ['transfer', 'pickup'], 'car': ['car', 'car2'],
             'car_vlc': ['car_vlc', 'car2'], 'claim': ['claim', 'claim2', 'travelpass'], 'vpn': ['vpn', 'vpn2'], 'pets': ['pets', 'pets2'], 'insurance': ['insurance2']}

# ── тексты интерфейса ─────────────────────────────────────────────────────────────────────────
UI = {
 'en': dict(
   html_lang='en', og='en_GB', dir='en', art='guides', name='Ievgen Kalmykov',
   title='Kalmykov Group — cheaper travel to and around Spain: flights, hotels, cars, eSIM',
   desc='Practical guides for travelling to and living in Spain from Valencia, plus the booking services we use ourselves: flights, hotels, car rental, airport transfers, eSIM and tours',
   tagline='Valencia, Spain · travel tips and tools',
   subs='<b>20,000+</b> people follow us on social media',
   arts_h='Guides for travelling to Spain', news_h='Spain news for travellers', all_arts='All guides →',
   about_h='About', about='Kalmykov Group is a project by Ievgen Kalmykov, a blogger based in Valencia, Spain. We write practical, up-to-date guides for people travelling to Spain or moving here, and point you to booking services that work well: so you pay less and avoid surprises at the airport, the car rental desk or the hotel.',
   ad='Some links on this site are affiliate links: if you book through them, we may earn a commission at no extra cost to you. This is how the site stays free.',
   legal='Legal notice & privacy', socials='Our social media (in Russian)',
   back='← All guides', home='← Home', updated='Updated', read_also='More guides', book_h='Your next step',
   list_title='Guides for travelling to Spain — Kalmykov Group', list_desc='Airport transfers, car rental, eSIM, trains, flight delays and entry rules — practical guides for Spain',
   news_lbl='News', guide_lbl='Guide', empty='First guides are on the way',
 ),
 'es': dict(
   html_lang='es', og='es_ES', dir='es', art='guias', name='Evgenio Kalmykov',
   title='Kalmykov Group — viajar a España y por España más barato: vuelos, hoteles, coches, eSIM',
   desc='Guías prácticas desde Valencia para viajar a España o mudarte aquí, y los servicios de reserva que usamos nosotros mismos: vuelos, hoteles, alquiler de coches, traslados, eSIM y tours',
   tagline='Valencia, España · viajes y vida en España',
   subs='<b>20 000+</b> personas nos siguen en redes',
   arts_h='Guías para viajar y vivir en España', news_h='Noticias de España', all_arts='Todas las guías →',
   about_h='Quiénes somos', about='Kalmykov Group es el proyecto de Evgenio Kalmykov, bloguero que vive en Valencia (España). Escribimos guías prácticas y actualizadas para quienes viajan a España o se mudan aquí, y te indicamos servicios de reserva que funcionan bien: para que pagues menos y no tengas sorpresas en el aeropuerto, en el mostrador de alquiler o en el hotel.',
   ad='Algunos enlaces de esta web son de afiliados: si reservas a través de ellos, podemos recibir una comisión sin coste adicional para ti. Así la web sigue siendo gratuita.',
   legal='Aviso legal y privacidad', socials='Nuestras redes (en ruso)',
   back='← Todas las guías', home='← Inicio', updated='Actualizado', read_also='Más guías', book_h='Tu siguiente paso',
   list_title='Guías para viajar y vivir en España — Kalmykov Group', list_desc='Aeropuerto, alquiler de coche, eSIM, trenes, vuelos retrasados, nacionalidad: guías prácticas sobre España',
   news_lbl='Noticia', guide_lbl='Guía', empty='Las primeras guías llegan pronto',
 ),
}
# 24.12.2026: /fb, /ig, /tt — это наша главная со счётчиком (для шапок соцсетей), а канала @kalmykov_evgeniy на YouTube нет
SOC = [('Facebook', 'https://www.facebook.com/kalmykov.rieltor.valencia/'), ('Instagram', 'https://www.instagram.com/kalmykov.rieltor.valencia'),
       ('TikTok', 'https://www.tiktok.com/@kalmykov_evgeniy'), ('YouTube', 'https://www.youtube.com/@StartSpainLife')]

def langsw(cur, alts):
    # alts: {'ru': '/', 'ua': '/ua', 'en': '/en/', 'es': '/es/'}
    if len(alts) < 2: return ''
    out = []
    for code, lab, hl in [('ru', 'RU', 'ru'), ('ua', 'UA', 'uk'), ('en', 'EN', 'en'), ('es', 'ES', 'es')]:
        if code not in alts: continue
        on = ' class="on"' if code == cur else ''
        out.append(f'<a{on} href="{alts[code]}" lang="{hl}" hreflang="{hl}">{lab}</a>')
    return '<nav class="langsw" aria-label="Language">' + ''.join(out) + '</nav>'

def hreflang(alts):
    m = {'ru': 'ru', 'ua': 'uk', 'en': 'en', 'es': 'es'}
    s = ''.join(f'<link rel="alternate" hreflang="{m[k]}" href="{BASE}{v}">' for k, v in alts.items())
    if 'en' in alts: s += f'<link rel="alternate" hreflang="x-default" href="{BASE}{alts["en"]}">'
    return s

# ── стили главной (берём из index.html, чтобы дизайн совпадал) ──────────────────────────────
def home_assets():
    # 06.12.2026: русская главная перешла на дизайн-систему kg.css (tools/redesign_apply.py) и больше не несёт
    # inline-стилей и старой разметки «Поездок». EN/ES пока собираются из снимка главной до редизайна
    # (tools/home_legacy.html), чтобы /en/ и /es/ не сломались. Новые акции в «Поездках» для EN/ES — править в снимке.
    legacy = Path(__file__).resolve().parent / 'home_legacy.html'
    s = (legacy if legacy.exists() else SITE / 'index.html').read_text(encoding='utf-8')
    head = s[s.index('<head>'):s.index('</head>')]
    styles = ''.join(re.findall(r'<style\b[^>]*>.*?</style>', head, re.S))
    links = ''.join(re.findall(r'<link rel="(?:preconnect|stylesheet)"[^>]*>', head))
    trip = s[s.index('<!--trip-->'):s.index('<!--/trip-->') + len('<!--/trip-->')]
    # скрипт сразу после блока: карта цен Aviasales (подгрузка при прокрутке), промокоды, сроки акций
    m = re.match(r'\s*<script>.*?</script>', s[s.index('<!--/trip-->') + len('<!--/trip-->'):], re.S)
    if m: trip += m.group(0)
    flf = re.search(r"<script>\(function\(\)\{var f=document.getElementById\('flf'\).*?</script>", s, re.S).group(0)
    return styles, links, trip, flf

def trip_block(lang, trip):
    d = json.loads((I18N / f'{lang}.json').read_text(encoding='utf-8'))
    b, miss = translate(trip, d)
    en = lang == 'en'
    b = re.sub(r'\s*<a href="/strahovka/">.*?</a>', '', b, flags=re.S)                 # страховка — наш личный партнёр
    # 22.11.2026: приложение Aviasales оставляем и на EN/ES (Евгений: «вечный клиент»), тексты переведены в _i18n
    b = b.replace('https://kalmykovgroup.com/go/tp/tripster/tejFlUxc?erid=2Vtzqw2eQ1M', 'https://kalmykovgroup.com/go/tp/getyourguide/YzOdxjGC?erid=2VtzqwNw26b')
    b = re.sub(r'<a class="trip-all".*?</a>', '', b, flags=re.S)   # 26.11.2026: своей страницы сервисов на EN/ES пока нет
    b = re.sub(r'<a class="tg-all".*?</a>', '', b, flags=re.S)
    b = re.sub(r'<a data-r2="1".*?</a>', '', b, flags=re.S)
    import yuristy_build; b = yuristy_build.insert(b, lang).replace('<div class="tw">', '<div class="tw tw6">')  # 26.11.2026: юристы на своём языке       # второй ряд карточек — русский проект Travelpayouts
    b = re.sub(r'<a class="allsv" href="/poezdki/">.*?</a>', '', b, flags=re.S)  # кнопка «Все сервисы» — страницы на EN/ES пока нет
    b = b.replace('href="/poezdki/"', f'href="/{UI[lang]["dir"]}/{UI[lang]["art"]}/"')
    b = b.replace('www.discovercars.com/ru/', 'www.discovercars.com/' + ('' if en else 'es/'))
    b = b.replace('locale=ru', f'locale={lang}')
    b = b.replace('aviasales.tpk.ro/Y9TqwkLa?erid=2VtzqvviSsy', f'www.aviasales.com/?marker=809770.{lang}&amp;locale={lang}&amp;currency=eur')
    b = b.replace('kalmykovgroup.com/go/tp/aviasales/Y9TqwkLa?erid=2VtzqvviSsy', f'www.aviasales.com/?marker=809770.{lang}&amp;locale={lang}&amp;currency=eur')   # 10.12.2026: та же ссылка в виде /go/tp/
    # 28.11.2026: Simbye (Awin, промокод KALMYKOV) — своя метка и язык; HelloSafe (страховка в поездку) и Booking — плитки в полосе акций
    from urllib.parse import quote as _q
    b = re.sub(r'https://www\.awin1\.com/cread\.php\?awinmid=107814&amp;awinaffid=3169689&amp;clickref=ru-promo&amp;ued=[^"]+',
               'https://www.awin1.com/cread.php?awinmid=107814&amp;awinaffid=3169689&amp;clickref=' + lang + '-promo&amp;ued='
               + _q('https://simbye.com/discount/KALMYKOV' + ('' if en else '?redirect=/es'), safe=''), b)
    bk = booking(lang)
    hs = ('https://www.awin1.com/cread.php?awinmid=128757&amp;awinaffid=3169689&amp;clickref=' + lang + '-promo')
    extra = (f'<a href="{bk[1]}" target="_blank" rel="sponsored noopener"><span class="fire" style="background-image:url(https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&amp;fit=crop&amp;w=120&amp;h=120&amp;q=70)"></span><span><b>{esc(bk[0])}</b><br>'
             + ('Hotels and apartments, free cancellation' if en else 'Hoteles y apartamentos, cancelación gratis') + '</span></a>\n'
             # 01.12.2026: HelloSafe (Awin 128757) закрывается — страховка в поездку временно ведёт на /strahovka/ (Анна)
             '<a href="' + ('/en/insurance/' if en else '/es/seguros/') + '"><span class="fire" style="background-image:url(https://images.unsplash.com/photo-1544016768-982d1554f0b9?auto=format&amp;fit=crop&amp;w=120&amp;h=120&amp;q=70)"></span><span><b>'
             + ('Travel insurance</b><br>A specialist in Spain picks the right plan for you' if en else 'Seguro de viaje</b><br>Una especialista en España te ayuda a elegir') + '</span></a>\n')
    b = re.sub(r'(<a href="https://www\.discovercars\.com[^"]*"[^>]*><span class="fire"[^>]*></span>.*?</a>\n)', lambda m: m.group(1) + extra, b, count=1, flags=re.S)
    # 28.11.2026 (Евгений): в карточке «Отели» на главных EN/ES — Booking вместо Trip.com, Trip.com — строкой «сравнить»
    m = re.search(r'<section class="hp" data-p="ho">.*?</section>', b, re.S)
    if m:
        sec = m.group(0)
        sec = re.sub(r'<small>[^<]*</small>', '<small>' + ('Booking.com · hotels &amp; apartments' if en else 'Booking.com · hoteles y apartamentos') + '</small>', sec, count=1)
        trip = re.search(r'https://trip\.tpk\.ro/[\w]+(?:\?erid=\w+)?', sec)
        sec = re.sub(r'https://trip\.tpk\.ro/[\w]+(?:\?erid=\w+)?', bk[1], sec)
        if trip:
            sec = sec.replace('</ul></section>', '<li>' + ('Compare prices on ' if en else 'Compara precios en ')
                              + f'<a href="{trip.group(0)}" target="_blank" rel="sponsored noopener">Trip.com</a></li></ul></section>')
        b = b.replace(m.group(0), sec)
    # 28.11.2026: плитка с фото «Отели» в сетке — тоже Booking
    b = re.sub(r'<a href="https://trip\.tpk\.ro/[^"]*"( target="_blank" rel="sponsored noopener"><i class="tph"[^>]*></i>(?:<em[^>]*>[^<]*</em>)?<b>[^<]*</b><span>)Trip\.com — [^<]*</span>',
               lambda m: f'<a href="{bk[1]}"' + m.group(1) + ('Booking.com — hotels and apartments' if en else 'Booking.com — hoteles y apartamentos') + '</span>', b, count=1)
    # 01.12.2026 (Евгений: «ставим сразу»): Travelpayouts подключил к EN/ES все программы — 6 новых плиток в сетке
    U = 'https://images.unsplash.com/'
    def tile(href, img, title, sub):
        return (f'<a href="{href}" target="_blank" rel="sponsored noopener"><i class="tph" style="background-image:url({U}{img}?auto=format&fit=crop&w=400&h=220&q=70)"></i>'
                f'<b>{title}</b><span>{sub}</span></a>')
    gc = gocity(lang)
    tiles = ''.join([
        tile('https://omio.tpk.ro/' + ('scakTqoP' if en else 'qltNwyWX'), 'photo-1544620347-c4fd4a3d5957',
             'Trains &amp; buses' if en else 'Trenes y autobuses', 'Omio — rail and coach across Spain' if en else 'Omio — tren y bus por España'),
        tile('https://viator.tpk.ro/' + ('UFudzZpf' if en else 'VGcVd3bS'), 'photo-1488646953014-85cb44e25828',
             'Guided tours' if en else 'Tours guiados', 'Viator — Valencia, Barcelona, Madrid'),
        tile('https://tripadvisor.tpk.ro/' + ('nOfuRelA' if en else 'I3ix07fc'), 'photo-1539037116277-4db20889f2d4',
             'Things to do' if en else 'Qué hacer', 'Tripadvisor — top-rated activities' if en else 'Tripadvisor — actividades mejor valoradas'),
        tile(gc[1], 'photo-1583422409516-2895a77efded',
             'Barcelona city pass' if en else 'Pase de Barcelona', 'Go City — top sights on one pass' if en else 'Go City — museos y visitas en un pase'),
        # 17.12.2026: Agoda и Expedia убраны, из отелей на EN/ES только Booking
    ])
    i = b.find('<div class="trip-g">')
    if i >= 0:
        j = b.find('</div>', i)
        b = b[:j] + tiles + b[j:]
    # 01.12.2026: GetYourGuide Black Friday (письмо Travelpayouts 01.12): до −40%, 1–6 декабря
    b = re.sub(r'(<a href="https://getyourguide\.tpk\.ro/[^"]*"[^>]*?)data-until="2026-12-01"(.*?)<b>[^<]*</b><br>[^<]*</span>',
               lambda m: m.group(1) + 'data-until="2026-12-06"' + m.group(2)
               + ('<b>Tours up to −40%</b><br>GetYourGuide, Black Friday, until 6 December</span>' if en
                  else '<b>Tours hasta −40 %</b><br>GetYourGuide, Black Friday, hasta el 6 de diciembre</span>'), b, count=1, flags=re.S)
    miss = [x for x in miss if x in b]
    return b, miss

def write_css():
    # общие стили всех страниц /en/ и /es/: стили главной + стили статей, одним файлом (кэшируется браузером)
    styles, _, _, _ = home_assets()
    css = ''.join(re.findall(r'<style\b[^>]*>(.*?)</style>', styles + ART_CSS, re.S))
    (SITE / 'intl.css').write_text(css, encoding='utf-8')

def page_head(lang, title, desc, canon, alts, extra=''):
    _, links, _, _ = home_assets()
    import hashlib   # 28.11.2026: версия CSS по содержимому — новый стиль приходит сразу, без старого кэша
    links += f'<link rel="stylesheet" href="/intl.css?v={hashlib.md5((SITE / "intl.css").read_bytes()).hexdigest()[:8]}">'
    return (f'<!doctype html>\n<html lang="{UI[lang]["html_lang"]}">\n<head>\n<meta charset="utf-8">\n<meta name="yandex-verification" content="e8fb6e7bd373e00e">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">\n'
            f'<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}">\n'
            f'<link rel="canonical" href="{BASE}{canon}">\n{hreflang(alts)}\n'
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">'
            f'<meta property="og:type" content="website"><meta property="og:locale" content="{UI[lang]["og"]}">'
            f'<meta property="og:url" content="{BASE}{canon}"><meta property="og:image" content="{BASE}/og{"-" + lang if lang in ("en", "es") else ""}.jpg">'
            '<meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
            f'{links}\n{extra}</head>\n')

# ── статьи ────────────────────────────────────────────────────────────────────────────────────
def load(lang):
    src = SITE / lang / '_src'
    items = []
    if not src.exists(): return items
    for p in sorted(src.glob('*.md')):
        text = p.read_text(encoding='utf-8').replace('\r\n', '\n')
        head, _, body = text.partition('\n---\n')
        m = {}
        for l in head.split('\n'):
            if ':' in l:
                k, v = l.split(':', 1); m[k.strip().lower()] = v.strip()
        m['slug'] = p.stem; m['body'] = body.strip()
        m.setdefault('date', TODAY); m.setdefault('kind', 'guide')
        items.append(m)
    items.sort(key=lambda x: x['date'], reverse=True)
    return items

def art_url(lang, slug): return f'/{lang}/{UI[lang]["art"]}/{slug}'

ART_CSS = '''<style>
.art{background:#fff;border-radius:20px;padding:26px 28px;box-shadow:0 2px 10px rgba(22,41,74,.07);margin:16px 0;font-size:17px;line-height:1.65}
.art h1{font-family:var(--display);font-size:30px;line-height:1.2;color:#16294a;margin:4px 0 8px}
.art h2{font-family:var(--display);font-size:21px;color:#16294a;margin:26px 0 8px}
.art h3{font-size:18px;color:#16294a;margin:18px 0 6px}
.art .meta{color:#5f6b7a;font-size:14px;margin:0 0 14px}.art .kind{display:inline-block;background:#0f4c5c;color:#ffd54a;font-weight:700;font-size:12px;border-radius:99px;padding:3px 10px;margin-right:8px}
.art .box{background:#fff8e1;border-left:4px solid #f5b400;border-radius:10px;padding:12px 14px;margin:14px 0}
.art ol.steps{display:block;list-style:decimal;padding-left:26px;margin:10px 0}.art ol.steps li::before{display:none!important;content:none!important}.art ol.steps li{display:list-item;padding:0;background:none;border:0;border-radius:0}.art li{margin:4px 0}
.book{margin:22px 0 4px;padding:18px;border-radius:18px;background:linear-gradient(135deg,#0f4c5c,#13806f);border:3px solid #ffd54a}
.book h2{margin:0 0 10px!important;color:#ffd54a!important;font-size:19px!important}
.book a{display:flex;justify-content:space-between;align-items:center;gap:12px;background:#fff;border-radius:12px;padding:12px 14px;margin:8px 0;text-decoration:none;color:#16233a}
.book a b{font-size:16px}.book a span{font-size:13.5px;color:#5f6b7a}.book a em{font-style:normal;font-weight:800;color:#fff;background:linear-gradient(180deg,#2b2b2b,#0c0c0c);border:2px solid #d4a24c;border-radius:10px;padding:7px 12px;white-space:nowrap}
.adn{font-size:12.5px;color:#7a8594;margin-top:14px}
.alist{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.alist a{display:block;background:#fff;border-radius:14px;padding:14px 16px;text-decoration:none;color:#16233a;box-shadow:0 1px 6px rgba(22,41,74,.07)}
.alist a b{display:block;font-size:16.5px;color:#16294a}.alist a span{display:block;font-size:14px;color:#5f6b7a;margin-top:3px}
.alist small{display:inline-block;font-size:11.5px;font-weight:800;color:#0f4c5c;text-transform:uppercase;letter-spacing:.04em;margin-bottom:2px}
.ifoot{margin:26px 0 10px;padding:18px 4px;color:#5f6b7a;font-size:14px;line-height:1.6;border-top:1px solid #dde3ea}
.ifoot a{color:#16294a;font-weight:700}
.teaser{margin:16px 0;padding:18px 20px;border-radius:18px;background:linear-gradient(180deg,#2b2b2b,#0c0c0c);border:2px solid #d4a24c;color:#e9dcc0}
.teaser b{display:block;color:#ffcf40;font-size:18px;margin-bottom:4px}
.langsw a{text-decoration:none}.topbar{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:14px 0 0}.topbar>a{font-weight:800;text-decoration:none;color:#16294a}.topbar .langsw{position:static;box-shadow:0 1px 4px rgba(0,0,0,.12)}
</style>'''

# 10.12.2026 (Евгений: «магазины в статьи на всех языках, чтобы продавалось с любого языка»): в каждую статью EN/ES
# добавляем партнёров по теме (паромы, дом, техника), а если темы нет — один магазин по кругу, в разных статьях разный
SHOP_RULES = [   # 17.12.2026: границы слов, чтобы «car-rental» не ловил «rent», «flight» — «light», забастовки на Рождество — подарки
    (r'(^|-)(ferry|ferries|mallorca|majorca|ibiza|menorca|formentera|baleares|balearic|morocco|marruecos|tangier|tanger|ceuta|melilla)(-|$)', ['ferry']),
    (r'^(?!.*(car|coche|seguro-alquiler-coche)).*(^|-)(renting|alquilar-piso|alquiler-piso|piso|pisos|apartment|flat|flats|home|hogar|vivienda|moving|mudanza|first-steps|primeros-pasos|landlord|propietario)(-|$)', ['linen', 'lamps']),
    (r'(^|-)(coffee-machine|coffee-machines|cafetera|cafeteras)(-|$)', ['coffee']),   # 29.12.2026 De'Longhi
    (r'(^|-)(open|opening|start|abrir|montar)-(a-|un-|una-)?(cafe|bar|restaurant|restaurante|cafeteria|business|negocio|workshop|taller|salon)(-|$)', ['horeca']),
    (r'(^|-)(blackout|apagon|power|electric|esim|phone|movil|mobile)(-|$)', ['honor']),
    (r'^(?!.*(strike|huelga|airport|aeropuerto|flight|vuelo|vuelos|controladores|ave|renfe|snow|nieve|trips|escapadas)).*(^|-)(christmas|navidad|reyes|gift|gifts|regalo|regalos|black-friday|rebajas|shopping|compras)(-|$)', ['ali', 'clothes']),
]
SHOP_POOL = ['honor', 'clothes', 'ali', 'linen', 'lamps']

# 17.12.2026 (совещание): сначала партнёр по ТЕМЕ статьи (юристы, ипотека, школы, свет), потом магазин, только если тема подходит.
# Случайный магазин «из пула» больше не ставим: в статье про arraigo висела женская одежда
TOPIC_RULES = [
    (r'arraigo|(^|-)(nie|tie)(-|$)|residen|nationalit|nacionalidad|citizenship|ciudadan|visa|visado|empadron|padron|homolog|ccse|dele|temporary-protection|proteccion-temporal|ukrain|tax(?!i)|impuesto|(^|-)renta(-|$)|autonomo|beckham|golden|digital-nomad|nomada|extranjer|regulariz|deport|lawyer|abogad', ['lawyers']),
    (r'mortgage|hipoteca|buy(ing)?-?(a-)?(home|flat|property|house)|comprar-(piso|casa|vivienda)|property-tax|itp|notar', ['mortgage', 'lawyers']),
    (r'student|estudiante|spanish-course|curso-de-espanol|learn-spanish|aprender-espanol|school|escuela|dele', ['schools']),
    (r'electric|luz|light-bill|factura|power|apagon|blackout|gas-', ['light']),
]
def topic_keys(slug):
    out = []
    for rx, ks in TOPIC_RULES:
        if re.search(rx, slug):
            for k in ks:
                if k not in out: out.append(k)
    return out

def shop_keys(slug):
    for rx, ks in SHOP_RULES:
        if re.search(rx, slug): return ks
    return []

VLC_TOURS = {'tours': {'en': 'https://tp.media/r?campaign_id=108&marker=809770&p=3965&trs=605856&u=https%3A%2F%2Fwww.getyourguide.com%2Fvalencia-l49%2F',
                       'es': 'https://tp.media/r?campaign_id=108&marker=809770&p=3965&trs=605857&u=https%3A%2F%2Fwww.getyourguide.es%2Fvalencia-l49%2F'},
             'tours2': {'en': 'https://tp.media/r?campaign_id=47&marker=809770&p=1922&trs=605856&u=https%3A%2F%2Fwww.viator.com%2FValencia%2Fd811-ttd',
                        'es': 'https://tp.media/r?campaign_id=47&marker=809770&p=1922&trs=605857&u=https%3A%2F%2Fwww.viator.com%2Fes-ES%2FValencia%2Fd811-ttd'}}

def book_box(lang, cta, slug=''):
    P = partners(lang)
    keys = []
    for c in [x.strip() for x in cta.split(',') if x.strip()]:
        for k in CTA_ALIAS.get(c, [c]):
            if k in P and k not in keys: keys.append(k)
    for k in topic_keys(slug.lower()) + shop_keys(slug.lower()):
        if k in P and k not in keys: keys.append(k)
    if not keys: return ''
    if re.search(r'valencia|fallas|albufera|city-of-arts|ciudad-artes', slug) and not re.search(r'madrid|barcelona|road-trip|ruta-en-coche', slug):   # 26.12.2026: в статьях про Валенсию экскурсии открывают Валенсию (общая ссылка вела на главную Viator)
        for k in ('tours', 'tours2'): P[k] = (P[k][0] + (' in Valencia' if lang == 'en' else ' en Valencia'), VLC_TOURS[k][lang], P[k][2])
        if 'tours2' in keys:   # 29.12.2026 (Евгений): Klook третьей кнопкой, только EN/ES статьи про Валенсию, в рекламу и ролики не ставим. 12 % до 31.03.2027, проверить ставку 01.04
            keys.insert(keys.index('tours2') + 1, 'klook')
            P['klook'] = ('Klook in Valencia' if lang == 'en' else 'Klook en Valencia', 'https://klook.tpk.ro/' + ('eYLcqcYR' if lang == 'en' else 'F87LZS4s'),
                          'Tickets for the Oceanogràfic, Bioparc and Hemisfèric, plus day trips' if lang == 'en' else 'Entradas para el Oceanogràfic, Bioparc y Hemisfèric, y excursiones de un día')
    go = 'Open' if lang == 'en' else 'Ver'
    rows = ''.join(f'<a href="{esc(P[k][1])}" target="_blank" rel="sponsored noopener"><span><b>{esc(P[k][0])}</b><br><span>{esc(P[k][2])}</span></span><em>{go} →</em></a>' for k in keys)
    return f'<div class="book"><h2>{UI[lang]["book_h"]}</h2>{rows}</div>'

def alts_for(lang, a):
    al = {}
    if a.get('alt_ru'): al['ru'] = '/polezno/' + a['alt_ru']
    # 10.12.2026: украинская версия той же статьи — в hreflang и переключатель EN/ES (полная связка 4 языков)
    if a.get('alt_ru') and (SITE / 'polezno/_src_ua' / (a['alt_ru'] + '.md')).exists(): al['ua'] = '/polezno/ua/' + a['alt_ru']
    for l in ('en', 'es'):
        if l == lang: al[l] = art_url(lang, a['slug'])
        elif a.get('alt_' + l): al[l] = art_url(l, a['alt_' + l])
    return al

# 06.12.2026: наши платные гайды и витрина Amazon в статьях EN/ES (Фальяс → гайд 9 €, жильё/переезд → гайд по аренде + витрина)
SHOP_AMZ = 'https://www.amazon.es/shop/kalmykov.rieltor.valencia'
PROMO_TX = {
  'es': dict(fal=('🔥 Guía PDF «Fallas 2027 en Valencia»', 'Calendario día a día, mascletà, ruta de fallas, Nit del Foc y cremà, dónde dormir y cómo moverte. Con fotos reales', '4,95 € hasta el 31/01 (luego 9 €) · Comprar', 'https://buy.stripe.com/fZu8wI4D6geNcbMg8W1wY04?utm_source=site&utm_medium=art_es&prefilled_promo_code=FALLAS2027'),
             ren=('📘 Guía PDF «Alquilar vivienda en España»', 'Qué comprobar antes de pagar: propietario, contrato, fianza, estafas, entrada y salida. Leyes de diciembre de 2026', '19 € · Comprar', 'https://buy.stripe.com/dRmfZa8TmbYx6Rs09Y1wY02?utm_source=site&utm_medium=art_es'),
             etsy=dict(fal=('https://kalmykovgroup.etsy.com/listing/4634074665', '¿Prefieres Etsy? Comprar en Etsy →'),
                       ren=('https://kalmykovgroup.etsy.com/listing/4634077443', '¿Prefieres Etsy? Comprar en Etsy →'),
                       # 11.12.2026: guía de compra y tabla de búsqueda de piso (Etsy)
                       buy=('🏠 Guía Comprar Vivienda en España 2027 + calculadora', 'Guía de 21 páginas y calculadora en Google Sheets: ITP de las 17 comunidades, gastos, hipoteca y dinero propio año por año', '24,90 € · En Etsy', 'https://kalmykovgroup.etsy.com/listing/4636577752'),
                       hunt=('🔑 Tabla para buscar piso de alquiler 2027', 'Compara hasta 30 pisos por puntos, dinero para entrar, preguntas para la visita y documentos del inquilino. Google Sheets', '5,90 € · En Etsy', 'https://kalmykovgroup.etsy.com/listing/4636579210'),
                       ll=('📊 Tabla del Propietario 2027', 'Rentas por meses, gastos, amortización, modelo 210 por trimestres, reparaciones en 15 días y las normas de 2027. Google Sheets para hasta 5 viviendas', '9,90 € · En Etsy', 'https://kalmykovgroup.etsy.com/listing/4637306548'),
                       vl=('🌴 Guía Valencia en 3 días', 'Ruta hora a hora, qué comer, transporte, Fallas 2027, presupuesto y planificador. PDF para imprimir', '6,90 € · En Etsy', 'https://kalmykovgroup.etsy.com/listing/4637309379'),
                       sp=('🗣 Spanish Cheat Sheet for Living in Spain (en inglés)', '100 frases para el médico, el banco, el alquiler, el colegio y extranjería, con pronunciación fácil. PDF para imprimir', '6,90 € · En Etsy', 'https://kalmykovgroup.etsy.com/listing/4637307875'),
                       mov=('🧳 Checklist y Planificador de Mudanza a España 2027', 'De 3 meses antes al primer año: trámites, NIE, TIE, padrón, visita de pisos, presupuesto y calendario. PDF imprimible de 16 páginas', '7,90 € · En Etsy', 'https://kalmykovgroup.etsy.com/listing/4635942282')),
             # 11.12.2026: 5 гайдов ES для латиноамериканцев (оплата Stripe, вторая кнопка Etsy)
             gl=dict(
                       nac=('🇪🇸 Guía PDF «La nacionalidad española en 2 años»', 'Para latinoamericanos: requisitos, CCSE y DELE, documentos por país, tasa, solicitud online y plazos reales', '19 € · Comprar', 'https://buy.stripe.com/aFa9AMfhK1jTejUbSG1wY0d?utm_source=site&utm_medium=art_es', 'https://kalmykovgroup.etsy.com/listing/4637494397'),
                       dele=('🎓 Chuleta PDF «Examen DELE A2 2027» con audios', 'Examen de práctica completo con soluciones, plantillas de correos, 3 fotos con diálogos para la parte oral y plan de 28 días', '7 € · Comprar', 'https://buy.stripe.com/5kQ7sE3z20fP3Fg6ym1wY0n?utm_source=site&utm_medium=art_es'),   # 30.12.2026
                       ccse=('📝 Chuleta PDF «Examen CCSE 2027»', 'Cómo es el examen, datos que más se repiten, plan de estudio de 14 días, fechas de 2027 e inscripción', '7 € · Comprar', 'https://buy.stripe.com/7sY8wId9C0fPdfQf4S1wY0e?utm_source=site&utm_medium=art_es', 'https://kalmykovgroup.etsy.com/listing/4637494276'),
                       arr=('🏠 Guía PDF «Arraigo 2027, los 5 caminos»', 'Sociolaboral, social, socioformativo, familiar y segunda oportunidad: requisitos, cifras de 2026 y documentos', '15 € · Comprar', 'https://buy.stripe.com/6oUcMYb1u7IhfnY2i61wY0f?utm_source=site&utm_medium=art_es', 'https://kalmykovgroup.etsy.com/listing/4637495012'),
                       hom=('🎓 Guía PDF «Homologar tu título en España 2027»', 'Homologación o equivalencia, documentos, apostilla, tasas, plazos y el nuevo real decreto de 2027', '12 € · Comprar', 'https://buy.stripe.com/8x27sEfhK9Qp5No7Cq1wY0g?utm_source=site&utm_medium=art_es', 'https://kalmykovgroup.etsy.com/listing/4637496845'),
                       can=('🚗 Guía PDF «Canje del carnet de conducir 2027»', 'Países con convenio, plazo de 6 meses, cita en la DGT, documentos, exámenes y tasas', '9 € · Comprar', 'https://buy.stripe.com/3cIcMY5Ha7Ihb7I3ma1wY0h?utm_source=site&utm_medium=art_es', 'https://kalmykovgroup.etsy.com/listing/4637497455')),
             amz=('🛒 Primer piso en España: lo que de verdad necesitas', 'Deshumidificador, calefactor, ventilador, burletes, regletas y adaptadores. Nuestra selección en Amazon.es con buenas opiniones', 'Ver en Amazon', 'Enlace de afiliado: el precio es el mismo para ti')),
  'en': dict(fal=('🔥 PDF guide “Las Fallas 2027 in Valencia”', 'Day-by-day calendar, mascletà, falla route, Nit del Foc and cremà, where to stay and getting around. With real photos', '€4.95 until 31 Jan (then €9) · Buy', 'https://buy.stripe.com/bJe9AMc5y6Ed5No8Gu1wY05?utm_source=site&utm_medium=art_en&prefilled_promo_code=FALLAS2027'),
             ren=('📘 PDF guide “Renting a home in Spain”', 'What to check before you pay: landlord, contract, deposit, scams, moving in and out. Spanish law as of December 2026', '€19 · Buy', 'https://buy.stripe.com/4gMdR24D6bYx3Fg7Cq1wY03?utm_source=site&utm_medium=art_en'),
             etsy=dict(fal=('https://kalmykovgroup.etsy.com/listing/4634073821', 'Prefer Etsy? Buy on Etsy →'),
                       ren=('https://kalmykovgroup.etsy.com/listing/4634081214', 'Prefer Etsy? Buy on Etsy →'),
                       # 11.12.2026: home buying guide and apartment hunting spreadsheet (Etsy)
                       buy=('🏠 Home Buying Guide and Calculator Spain 2027', '21-page guide and a Google Sheets calculator: transfer tax in all 17 regions, costs, mortgage and the cash you need year by year', '€24.90 · On Etsy', 'https://kalmykovgroup.etsy.com/listing/4636577037'),
                       hunt=('🔑 Apartment Hunting Spreadsheet Spain 2027', 'Compare up to 30 flats by score, move-in cash, viewing questions and tenant documents. Google Sheets', '€5.90 · On Etsy', 'https://kalmykovgroup.etsy.com/listing/4636578381'),
                       ll=('📊 Landlord Spreadsheet Spain 2027', 'Rent by month, costs, depreciation, Modelo 210 by quarter, 15-day repairs and the 2027 rules. Google Sheets for up to 5 flats', '€9.90 · On Etsy', 'https://kalmykovgroup.etsy.com/listing/4637305474'),
                       vl=('🌴 Valencia in 3 Days Travel Guide', 'Hour by hour route, what to eat, getting around, Fallas 2027, budget and a trip planner. Printable PDF', '€6.90 · Buy', 'https://buy.stripe.com/5kQbIUc5yfaJb7IaOC1wY0m?utm_source=site&utm_medium=art_en', 'https://kalmykovgroup.etsy.com/listing/4637308284'),
                       sp=('🗣 Spanish Cheat Sheet for Living in Spain', '100 phrases for the doctor, the bank, renting, school and the immigration office, with easy pronunciation. Printable PDF', '€6.90 · Buy', 'https://buy.stripe.com/fZu5kw2uY3s18ZA1e21wY0l?utm_source=site&utm_medium=art_en', 'https://kalmykovgroup.etsy.com/listing/4637307875'),
                       mov=('🧳 Moving to Spain Checklist and Planner 2027', 'From 3 months before to year one: visa route, NIE, TIE, padrón, flat viewings, budget and renewal calendar. Printable 16-page PDF', '€7.90 · Buy', 'https://buy.stripe.com/4gM8wI6Le4w51x86ym1wY0k?utm_source=site&utm_medium=art_en', 'https://kalmykovgroup.etsy.com/listing/4635940385'),
                       uk=('🇬🇧🇺🇸 Moving to Spain from the UK or USA 2027', 'Visa routes, documents from home, tax, pensions, healthcare and driving, step by step. Printable 16-page PDF', '€9.90 · On Etsy', 'https://kalmykovgroup.etsy.com/listing/4636346688')),
             gl=dict(
                       nac=('🇪🇸 PDF guide «Spanish citizenship in 2 years» (in Spanish)', 'For Latin Americans: who qualifies, CCSE and DELE, documents by country, fee, online application and real timelines', '€19 · Buy', 'https://buy.stripe.com/aFa9AMfhK1jTejUbSG1wY0d?utm_source=site&utm_medium=art_en', 'https://kalmykovgroup.etsy.com/listing/4637494397'),
                       dele=('🎓 DELE A2 exam cheat sheet 2027 with audio', 'Full mock exam with answers, email templates, 3 photos with dialogues for the speaking part, vocabulary with translations and a 28-day plan. Explained in English', '€7 · Buy', 'https://buy.stripe.com/eVq28k7Pi7Ih1x85ui1wY0o?utm_source=site&utm_medium=art_en'),   # 30.12.2026
                       ccse=('📝 CCSE exam cheat sheet 2027 (in Spanish)', 'Exam format, the facts that come up most, a 14-day study plan, 2027 dates and registration', '€7 · Buy', 'https://buy.stripe.com/7sY8wId9C0fPdfQf4S1wY0e?utm_source=site&utm_medium=art_en', 'https://kalmykovgroup.etsy.com/listing/4637494276'),
                       arr=('🏠 PDF guide «Arraigo 2027, the 5 routes» (in Spanish)', 'Work, social, training, family and second chance arraigo: requirements, 2026 figures and documents', '€15 · Buy', 'https://buy.stripe.com/6oUcMYb1u7IhfnY2i61wY0f?utm_source=site&utm_medium=art_en', 'https://kalmykovgroup.etsy.com/listing/4637495012'),
                       hom=('🎓 PDF guide «Getting your degree recognised in Spain 2027» (in Spanish)', 'Homologación or equivalencia, documents, apostille, fees, timelines and the new 2027 decree', '€12 · Buy', 'https://buy.stripe.com/8x27sEfhK9Qp5No7Cq1wY0g?utm_source=site&utm_medium=art_en', 'https://kalmykovgroup.etsy.com/listing/4637496845'),
                       can=('🚗 PDF guide «Exchanging your driving licence 2027» (in Spanish)', 'Countries with an agreement, the 6-month rule, DGT appointment, documents, exams and fees', '€9 · Buy', 'https://buy.stripe.com/3cIcMY5Ha7Ihb7I3ma1wY0h?utm_source=site&utm_medium=art_en', 'https://kalmykovgroup.etsy.com/listing/4637497455')),
             amz=('🛒 First flat in Spain: what you actually need', 'Dehumidifier, heater, fan, draught excluders, power strips and UK/US plug adapters. Our well-reviewed picks on Amazon.es', 'See on Amazon', 'Affiliate link: same price for you')),
}
def promo_box(lang, a):
    t = PROMO_TX.get(lang)
    if not t: return ''
    key = (a.get('slug', '') + ' ' + a.get('title', '')).lower()
    out = ''
    def card(x, url, rel='noopener'):
        return (f'<a href="{url}" target="_blank" rel="{rel}" style="display:block;background:#fff;border:1px solid #E3E8EF;border-radius:16px;padding:14px 16px;margin:14px 0;text-decoration:none;color:#17243A">'
                f'<b style="display:block;font-size:16px;margin-bottom:4px">{x[0]}</b><span style="display:block;font-size:14px;color:#667085;line-height:1.45">{x[1]}</span>'
                f'<span style="display:inline-block;margin-top:10px;background:#101F3B;color:#fff;border-radius:10px;padding:7px 12px;font-size:13.5px;font-weight:700">{x[2]} →</span></a>')
    E = t.get('etsy', {})
    def ecard(x):  # 24.12.2026: товар продаётся у нас (Stripe), Etsy второй кнопкой; пятое поле — адрес на Etsy
        return card(x, x[3]) + (elink((x[4], ebtn)) if len(x) > 4 else '')
    def elink(x):  # 09.12.2026: вторая кнопка «Купить на Etsy» под нашим гайдом
        return f'<a class="kg-etsy" href="{x[0]}" target="_blank" rel="noopener" style="display:inline-block;margin:-6px 0 14px;font-size:14px;font-weight:700;color:#F1641E;text-decoration:none">{x[1]}</a>'
    G = t.get('gl', {})  # 11.12.2026: гайды ES для латиноамериканцев
    ebtn = 'Prefer Etsy? Buy on Etsy →' if lang == 'en' else '¿Prefieres Etsy? Comprar en Etsy →'
    # 31.12.2026 (план Pinterest, «да» 18:13): первая кнопка — то, что обещал пин
    sp1 = lang == 'en' and 'phrases' in key and 'sp' in E
    if sp1: out += ecard(E['sp'])
    mov0 = lang == 'en' and 'cost-of-living' in key and 'mov' in E
    if mov0: out += ecard(E['mov'])
    for gk, rx in (('dele', r'dele-a2|ccse|nacionalidad|citizenship|cursos-de-espanol|spanish-courses|frases|phrases'), ('nac', r'nacionalidad|citizenship|ciudadan'), ('ccse', r'ccse|nacionalidad|citizenship'), ('arr', r'arraigo|regulariz'),
                   ('hom', r'homolog|equivalencia|degree-recogn|recognis'), ('can', r'canje|carnet|driving-licen|driving licen|permiso de conducir')):
        if gk in G and re.search(rx, key): out += card(G[gk], G[gk][3]) + (elink((G[gk][4], ebtn)) if len(G[gk]) > 4 else '')
    if re.search(r'fall', key): out += card(t['fal'], t['fal'][3]) + (elink(E['fal']) if 'fal' in E else '')
    # 11.12.2026: новые товары Etsy — хозяин, Валенсия за 3 дня, испанские фразы
    if re.search(r'cost-of-buying|comprar-vivienda|buying a home|comprar una vivienda', key) and 'buy' in E: out += card(E['buy'], E['buy'][3])
    if re.search(r'apartment-hunting|buscar-piso', key) and 'hunt' in E: out += card(E['hunt'], E['hunt'][3])
    if re.search(r'landlord|propietario|casero', key) and 'll' in E: out += card(E['ll'], E['ll'][3])
    if re.search(r'3-days|3-dias|in 3 days|en 3 d' + (r'|10-days|road-trip' if lang == 'en' else ''), key) and 'vl' in E: out += ecard(E['vl'])
    if re.search(r'phrases|frases' + (r'|packing|spanish-courses|studying-spanish' if lang == 'en' else ''), key) and 'sp' in E and not sp1: out += ecard(E['sp'])
    mov1 = lang == 'en' and 'moving-to-spain-checklist' in key and 'mov' in E   # 24.12.2026: в статье про чек-лист первым стоит сам чек-лист
    if mov1: out += ecard(E['mov'])
    if re.search(r'\buk\b|brit|brexit|american|usa|\bus\b|90-180|etias|ees', key) and 'uk' in E:
        out += card(E['uk'], E['uk'][3])
    if re.search(r'mudan|moving|move-to|primeros|first-steps|\bnie\b|\btie\b|padron|empadron|visa\b|visado|residen|nomad|tramit|paperwork', key) and 'mov' in E and not mov1 and not mov0:
        out += ecard(E['mov'])
    if re.search(r'alquil|rent|piso|flat|home|vivienda|mudan|moving|primeros|first-steps|dog|perro', key):
        out += card(t['ren'], t['ren'][3]) + (elink(E['ren']) if 'ren' in E else '')
        a2 = t['amz']
        out += card(a2, SHOP_AMZ + '?src=art_' + lang, 'sponsored noopener') + f'<p style="font-size:12.5px;color:#667085;margin:-8px 0 14px">{a2[3]}</p>'
    return out

def promo_top(lang, a):  # 11.12.2026: первая карточка гайда ещё и сразу после первого абзаца
    m = re.search(r'<a href="[^"]*"[^>]*style="display:block;background:#fff.*?</a>', promo_box(lang, a), re.S)
    if not m: return ''
    k = m.group(0).replace('margin:14px 0', 'margin:4px 0 18px').replace('background:#fff;border:1px solid #E3E8EF', 'background:#FFF8DB;border:1px solid #E8D29A', 1)
    o = next((v for u, v in OBRAZEC.items() if u in k), None)   # обложка и страница из самого PDF, чтобы было видно, что покупаешь
    if o:
        alt = 'Cover and a sample page from the PDF' if lang == 'en' else 'Portada y una página del PDF'
        k = k.replace('<span style="display:inline-block;margin-top:10px', f'<img src="/img/pdf/{o}.webp" width="{862}" height="{560}" loading="lazy" alt="{alt}" style="display:block;width:100%;max-width:430px;height:auto;margin-top:12px;border-radius:8px"><span style="display:inline-block;margin-top:10px', 1)
    return k
# 31.12.2026: картинки sait/img/pdf (обложка + одна страница), ключ — номер кнопки Stripe
OBRAZEC = {'4gM8wI6Le4w51x86ym1wY0k': 'en-mov', 'fZu5kw2uY3s18ZA1e21wY0l': 'en-sp', '5kQbIUc5yfaJb7IaOC1wY0m': 'en-vl',
           'bJe9AMc5y6Ed5No8Gu1wY05': 'en-fal', 'fZu8wI4D6geNcbMg8W1wY04': 'es-fal'}

# 16.12.2026 (решение Евгения, Google): новости EN/ES стоят в топе Google — с каждой новости ссылки на вечные гайды,
# чтобы их сила переходила на eSIM, компенсации, аэропорты и Фальяс
PIN = {
 'en': ('Before you travel', [
   ('best-esim-for-spain', 'Best eSIM for Spain: mobile data from the minute you land'),
   ('flight-delay-compensation-spain', 'Flight delayed or cancelled: how to claim up to €600'),
   ('what-are-las-fallas-valencia-explained', 'Las Fallas 2027 in Valencia: dates and what happens each day')],
   {'barcelona': ('barcelona-airport-to-city-centre', 'Barcelona airport to the city centre'),
    'valencia': ('valencia-airport-to-city-centre', 'Valencia airport to the city centre'),
    'alicante|benidorm': ('alicante-airport-to-benidorm', 'Alicante airport to Benidorm')}),
 'es': ('Antes de viajar', [
   ('que-esim-comprar-para-espana', 'Qué eSIM comprar para España: datos desde que aterrizas'),
   ('vuelo-retrasado-indemnizacion-600-euros', 'Vuelo retrasado o cancelado: cómo reclamar hasta 600 €'),
   ('que-son-las-fallas-de-valencia', 'Las Fallas 2027 en Valencia: fechas y qué pasa cada día')],
   {'barcelona': ('aeropuerto-de-barcelona-al-centro', 'Del aeropuerto de Barcelona al centro'),
    'madrid|barajas': ('aeropuerto-de-madrid-al-centro', 'Del aeropuerto de Madrid al centro'),
    'valencia': ('aeropuerto-de-valencia-al-centro', 'Del aeropuerto de Valencia al centro')}),
}
# 22.12.2026 (решение Евгения): в новостях EN/ES услуга по теме стоит в начале текста, после второго абзаца.
# Тему берём из заголовка и адреса. Трагедии пропускаем. Уже стоит карточка гайда (promo_top) — вторую рекламу не ставим
USL = {
 'air': (r'flight|airport|airline|vuelo|aeropuerto|aerol[ií]nea|controlador|air traffic|\batc\b|ryanair|iberia|air europa|equipaj|baggage',
         {'en': [('flights', 'Need a different flight? Compare airlines'), ('claim', 'Delayed or cancelled? Check if you are owed money')],
          'es': [('flights', '¿Necesitas otro vuelo? Compara aerolíneas'), ('claim', '¿Retraso o cancelación? Mira si te deben dinero')]}),
 'rail': (r'train|rail|renfe|\bave\b|ouigo|iryo|\btren(es)?\b|cercan[ií]as',
          {'en': [('trains', 'Compare other trains and buses'), ('car', 'No train? Compare rental cars')],
           'es': [('trains', 'Compara otros trenes y autobuses'), ('car', '¿Sin tren? Compara coches de alquiler')]}),
 'road': (r'\bbus(es)?\b|autob[uú]s|road transport|transporte por carretera|transporte-carretera|coach',
          {'en': [('trains', 'Compare trains and other buses'), ('car', 'Need wheels? Compare rental cars')],
           'es': [('trains', 'Compara trenes y otros autobuses'), ('car', '¿Necesitas coche? Compara alquileres')]}),
 'sea': (r'ferr(y|ies)|storm|borrasca|temporal|wind|snow|nieve|weather',
         {'en': [('ours', 'Stuck for a night? See hotel prices'), ('flights', 'Compare flights for other dates')],
          'es': [('ours', '¿Te quedas una noche más? Mira hoteles'), ('flights', 'Compara vuelos en otras fechas')]}),
}
USL_NET = r'dead|killed|deaths?\b|crash|muert|fallec|v[ií]ctima|accident'
def usluga_top(lang, a, h):
    if a.get('kind') != 'news' or promo_top(lang, a): return h
    key = (a['slug'].replace('-', ' ') + ' ' + a.get('title', '')).lower()
    if re.search(USL_NET, key): return h
    v = next((d[lang] for rx, d in USL.values() if re.search(rx, key)), None)
    ps = [m.end() for m in re.finditer(r'</p>', h)]
    if not v or not ps: return h
    h2 = h.find('<h2'); i = ps[1] if len(ps) > 1 and (h2 < 0 or ps[1] < h2) else ps[0]
    P = partners(lang)
    kn = ''.join(f'<a href="{esc(P[k][1])}" target="_blank" rel="sponsored noopener" style="display:block;background:#101F3B;color:#fff;border-radius:12px;padding:11px 14px;margin:8px 0 0;font-weight:700;font-size:15.5px;text-decoration:none">{esc(t)} →</a>' for k, t in v if k in P)
    kal = {'en': ('spain-strikes-calendar', 'All strike dates in Spain'), 'es': ('huelgas-espana-calendario', 'Todas las fechas de huelga en España')}[lang]
    cal = f'<p style="margin:10px 0 0;font-size:15px"><a href="{art_url(lang, kal[0])}"><b>{kal[1]}</b></a></p>' if re.search(r'strike|huelga|paro', key) else ''
    lbl = 'Partner links' if lang == 'en' else 'Enlaces de socios'
    return h[:i] + f'<div class="usl" style="background:#FFF8DB;border:1px solid #E8D29A;border-radius:16px;padding:12px 16px 14px;margin:6px 0 20px">{kn}{cal}<p style="margin:8px 0 0;font-size:12.5px;color:#667085">{lbl}</p></div>' + h[i:]

def pin_box(lang, a):
    if a.get('kind') != 'news' or lang not in PIN: return ''
    h, base, air = PIN[lang]
    links = []
    key = a['slug'] + ' ' + a.get('title', '').lower()
    for pat, (slug, txt) in air.items():
        if re.search(pat, key) and (SITE / lang / '_src' / (slug + '.md')).exists():
            links.append((slug, txt)); break
    links += [x for x in base if (SITE / lang / '_src' / (x[0] + '.md')).exists()]
    if not links: return ''
    li = ''.join(f'<li><a href="{art_url(lang, s)}"><b>{esc(t)}</b></a></li>' for s, t in links)
    return f'<section class="art"><h2 style="margin-top:0">{h}</h2><ul class="alist">{li}</ul></section>'

# 17.12.2026 (совещание): блок доверия для Google и нейросетей — дата проверки, автор, источники (поле «sources:» в шапке .md,
# «Название | https://…; Название | https://…»)
def trust_box(lang, a):
    en = lang == 'en'
    d = a.get('updated', a['date'])
    src = [x.split('|', 1) for x in a.get('sources', '').split(';') if '|' in x]
    li = ''.join(f'<li><a href="{esc(u.strip())}" target="_blank" rel="noopener nofollow">{esc(n.strip())}</a></li>' for n, u in src)
    who = ('Written by Ievgen Kalmykov. I live in Valencia and explain Spanish news in plain words every day. Founder of Kalmykov Group, '
           'a collection of trusted services for moving to, living in and travelling around Spain') if en else (
           'Escrito por Evgenio Kalmykov. Vivo en Valencia y cada día explico las noticias de España con palabras sencillas. Fundador de Kalmykov Group, '
           'donde reúno servicios de confianza para mudarse, vivir y viajar por España')
    h = 'Where this information comes from' if en else 'De dónde sale esta información'
    chk = ('Checked ' if en else 'Revisado el ') + d
    lst = f'<ul>{li}</ul>' if li else ''
    return f'<div class="trust" style="margin:18px 0 0;padding:14px 16px;border:1px solid #E3E8EF;border-radius:14px;font-size:14.5px"><b style="display:block;margin-bottom:6px">{h}</b><p style="margin:0"><b>{chk}.</b> {who}</p>{lst}</div>'

def svezhee_box(lang, x, gl=False):
    if not x: return ''
    t = 'There is newer information on this story:' if lang == 'en' else 'Hay información más reciente sobre este tema:'
    return f'<p{" data-glavnaya" if gl else ""} style="margin:14px 0;padding:12px 16px;border-left:4px solid #D6B25E;background:#FBF7EC;border-radius:8px">{t} <a href="{art_url(lang, x["slug"])}"><b>{esc(x["title"])}</b></a></p>'

@og_foto
def article_page(lang, a, items):
    import foto_temy, nl_de_build
    # 24.12.2026: одно событие — одна страница. «glavnaya:» в шапке: Google считает главной ту страницу, эту в поиск не просим.
    # «svezhee:» — просто ссылка наверху на новость посвежее. Данные Google: первая страница о забастовке в Барселоне собрала 202 показа, 7 следующих вместе 42
    gl = next((x for x in items if x['slug'] == a.get('glavnaya')), None); sv = gl or next((x for x in items if x['slug'] == a.get('svezhee')), None)
    u = UI[lang]
    canon = art_url(lang, (gl or a)['slug'])
    alts = {} if gl else alts_for(lang, a)
    ld = {"@context": "https://schema.org", "@type": "NewsArticle" if a['kind'] == 'news' else "Article",
          "headline": a['title'], "description": a.get('description', ''), "inLanguage": lang,
          "datePublished": a['date'], "dateModified": a.get('updated', a['date']),
          "author": {"@type": "Person", "name": u['name']}, "publisher": {"@type": "Organization", "name": "Kalmykov Group", "url": BASE},
          "mainEntityOfPage": BASE + canon}
    fq = faq_ld(a['body'])   # 26.11.2026: «## FAQ» / «## Preguntas frecuentes» + «### вопрос» → разметка FAQPage
    if fq: ld = [ld, fq]
    head = page_head(lang, a['title'] + ' | Kalmykov Group', a.get('description', ''), canon, alts,
                     f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')
    import pohozhie   # 24.12.2026: близкие гайды вместо одних и тех же последних статей
    gaidy = [x for x in items if x['kind'] != 'news']
    more = pohozhie.podobrat(a, gaidy, 4) + [x for x in items if x['kind'] == 'news' and x['slug'] != a['slug'] and not x.get('glavnaya')][:1]
    more_html = ''.join(f'<li><a href="{art_url(lang, x["slug"])}"><b>{esc(x["title"])}</b></a></li>' for x in more)
    kind = u['news_lbl'] if a['kind'] == 'news' else u['guide_lbl']
    return (head + '<body class="v-c"><div class="wrap">'
            f'<div class="topbar"><a href="/{lang}/{u["art"]}/" >{u["back"]}</a>{langsw(lang, alts)}</div>'
            f'<article class="art"><p class="meta"><span class="kind">{kind}</span>{u["updated"]}: {a.get("updated", a["date"])}</p>'
            f'<h1>{esc(a["title"])}</h1>{svezhee_box(lang, sv, bool(gl))}{usluga_top(lang, a, after_first_p(render(foto_temy.vstavit(a["slug"], a["body"], lang)), promo_top(lang, a)))}{promo_box(lang, a)}{book_box(lang, a.get("cta", ""), a.get("slug", ""))}{trust_box(lang, a)}{nl_de_build.stroka_en(a["slug"]) if lang == "en" else ""}<p class="adn">{u["ad"]}</p></article>'
            + pin_box(lang, a)
            + (f'<section class="art"><h2 style="margin-top:0">{u["read_also"]}</h2><ul class="alist">{more_html}</ul></section>' if more else '')
            + foot(lang) + '</div></body></html>\n')

def foot(lang):
    u = UI[lang]
    soc = ' · '.join(f'<a href="{h}" target="_blank" rel="noopener">{n}</a>' for n, h in SOC)
    return (f'<footer class="ifoot"><p>{u["ad"]}</p><p>{u["socials"]}: {soc}</p>'
            f'<p>Kalmykov Group · Valencia, España · <a href="/{lang}/legal">{u["legal"]}</a> · <a href="mailto:hola@kalmykovgroup.com">hola@kalmykovgroup.com</a></p></footer>'
            '<script src="/pin.js?v=1"></script>')   # 18.12.2026: метка пина Pinterest — в покупки и в /go/

def alist(lang, items, n=None):
    u = UI[lang]
    if not items: return f'<p>{u["empty"]}</p>'
    rows = ''.join(f'<li><a href="{art_url(lang, x["slug"])}"><small>{u["news_lbl"] if x["kind"] == "news" else u["guide_lbl"]}</small><b>{esc(x["title"])}</b><span>{esc(x.get("description", ""))}</span></a></li>' for x in items[:n] if True)
    return f'<ul class="alist">{rows}</ul>'

def list_page(lang, items):
    u = UI[lang]
    canon = f'/{lang}/{u["art"]}/'
    alts = {'ru': '/polezno/', 'en': '/en/guides/', 'es': '/es/guias/'}
    head = page_head(lang, u['list_title'], u['list_desc'], canon, alts)
    return (head + '<body class="v-c"><div class="wrap">'
            f'<div class="topbar"><a href="/{lang}/" >{u["home"]}</a>{langsw(lang, alts)}</div>'
            f'<section class="art"><h1>{u["arts_h"]}</h1>{alist(lang, [x for x in items if not x.get("glavnaya")])}</section>' + foot(lang) + '</div></body></html>\n')

# 03.12.2026: «Проверенные специалисты» на EN/ES — юристы и ипотечный брокер (Максим работает с испано- и англоязычными)
SPEC = {
 'en': ('Trusted specialists', 'Mortgage broker', 'FREE ASSESSMENT', 'Mortgage in Spain',
        'For residents and non-residents. Compares offers from several banks and takes you all the way to the notary',
        ['Banks compared', 'Non-residents, Digital Nomad', 'Already refused by a bank', 'Financing up to 90–100%'], 'Send a request →', '/en/mortgage/'),
 'es': ('Especialistas de confianza', 'Bróker hipotecario', 'ESTUDIO GRATIS', 'Hipoteca en España',
        'Para residentes y no residentes. Compara ofertas de varios bancos y te acompaña hasta el notario',
        ['Comparativa de bancos', 'No residentes, Nómada Digital', 'Si un banco ya te la denegó', 'Financiación hasta el 90–100 %'], 'Enviar solicitud →', '/es/hipoteca/'),
}
def specialists(lang):
    h, k, f, t, p, chips, b, url = SPEC[lang]
    import yuristy_build
    card = (f'<a class="sp" href="{url}?src=main"><span class="spk">{k}</span><b class="spf">{f}</b><b class="sph">{t}</b>'
            f'<span class="spp">{p}</span><span class="spc">' + ''.join(f'<i>{c}</i>' for c in chips) + f'</span><span class="spb">{b}</span></a>')
    return (f'<section class="pz pzup" aria-labelledby="h-pz"><h2 class="pzh" id="h-pz">{h}</h2><div class="tw">'
            + yuristy_build.insert('<!--lw--><!--/lw-->', lang) + f'<div class="spg">{card}</div></div></section>')

def home_page(lang, items):
    # 06.12.2026: главные EN/ES — новый дизайн kg.css (tools/intl_home.py). Старая сборка ниже — запасная, если новая упадёт.
    try:
        import intl_home
        return intl_home.page(lang, items, sys.modules[__name__])
    except Exception as e:
        print('ОШИБКА intl_home:', lang, repr(e))
        old = SITE / lang / 'index.html'   # 29.12.2026: сборка упала — оставляем живую страницу как есть, старый вид не возвращаем
        if old.exists() and 'glavnaya.css' in old.read_text(encoding='utf-8'): return old.read_text(encoding='utf-8'), []
    return home_page_legacy(lang, items)

def home_page_legacy(lang, items):
    u = UI[lang]
    styles, links, trip, flf = home_assets()
    tb, miss = trip_block(lang, trip)
    flf = flf.replace('locale=ru', f'locale={lang}').replace("marker=809770.form", f"marker=809770.{lang}form")
    alts = {'ru': '/', 'ua': '/ua', 'en': '/en/', 'es': '/es/'}
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "Kalmykov Group", "url": BASE + f'/{lang}/', "inLanguage": lang}
    head = page_head(lang, u['title'], u['desc'], f'/{lang}/', alts,
                     f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')
    guides = [x for x in items if x['kind'] != 'news']; news = [x for x in items if x['kind'] == 'news']
    body = ('<body class="v-c"><div class="wrap"><div>'
            f'<div class="cover">{langsw(lang, alts)}<img src="/cover.jpg" alt="Costa Blanca"></div>'
            f'<div class="profile"><img class="avatar" src="/photo.jpeg" alt="{u["name"]}"><div class="who"><h1>{u["name"]}</h1>'
            f'<p class="path"><b class="brand">Kalmykov Group</b> · {u["tagline"]}</p><p class="subs">{u["subs"]}</p></div></div></div>'
            + specialists(lang) + tb
            + (f'<div class="teaser"><b>{u["teaser_h"]}</b>{u["teaser"]}</div>' if u.get('teaser_h') else '')
            + f'<section class="art" id="guides"><h2 style="margin-top:0">{u["arts_h"]}</h2>{alist(lang, guides, 8)}<p style="margin:12px 0 0"><a href="/{lang}/{u["art"]}/" style="font-weight:700">{u["all_arts"]}</a></p></section>'
            + (f'<section class="art"><h2 style="margin-top:0">{u["news_h"]}</h2>{alist(lang, news, 5)}</section>' if news else '')
            + f'<section class="art"><h2 style="margin-top:0">{u["about_h"]}</h2><p style="margin:0">{u["about"]}</p></section>'
            + foot(lang) + '</div>'
            + '<script>(function(){var h=document.getElementById("hub");if(h){h.querySelectorAll(".hub-tabs button").forEach(function(b){b.addEventListener("click",function(){h.querySelectorAll(".hub-tabs button").forEach(function(x){x.classList.toggle("on",x===b)});h.querySelectorAll(".hp").forEach(function(p){p.classList.toggle("on",p.dataset.p===b.dataset.t)})})})}})()</script>'
            + '<script>(function(){var n=new Date(),M=n.getMonth()+1,D=n.getDate(),q=(location.search.match(/fest=(\\w+)/)||[])[1];'
            + 'if(!(q==="ny"||M===12||(M===11&&D>=28)||(M===1&&D<=6)))return;var b=document.body;b.classList.add("fest2-ny","fest2-on");'
            + 'function sw(el,src){if(!el)return;var p=new Image();p.onload=function(){el.src=src;el.classList.add("fest2img")};p.src=src}'
            + 'sw(document.querySelector(".cover img"),"/prazdniki/cover_ny.jpg");sw(document.querySelector(".avatar"),"/prazdniki/ava_ny.jpg");'
            + 'var s=document.createElement("script");s.src="/prazdniki/ny.js?v=4";b.appendChild(s)})()</script>'
            + flf + '</body></html>\n')
    return head + body, miss

# ── юридическая страница ─────────────────────────────────────────────────────────────────────
LEGAL = {
 'en': ('Legal notice, privacy and cookies', '''## Legal notice
Owner of this website: Ievgen Kalmykov (Kalmykov Group), Valencia, Spain. Contact: hola@kalmykovgroup.com · WhatsApp +34 624 916 605. Tax ID: will be shown after registration as self-employed (autónomo).

This website publishes travel information about Spain and links to third-party booking services (flights, hotels, car rental, transfers, eSIM, tours, flight compensation). We do not sell these services ourselves: bookings, payments and customer service are handled by each provider under its own terms. Information on this site is for guidance only; prices, rules and timetables can change — always check the provider's website before booking.

## Affiliate links
Some links are affiliate links (Travelpayouts network, DiscoverCars and others). If you book through them, we may receive a commission. The price for you is the same as on the provider's website.

## Privacy
This site has no user accounts. If you fill in a request form (language schools, lawyers, mortgage and other services), we receive only what you enter: name, phone number, email, contact preference, your question and, for some language schools, date of birth. We use it to handle your request and pass it to the specialist or school you chose, so they can contact you. The legal basis is your consent (art. 6.1.a GDPR), which you can withdraw at any time. Requests are stored in Google Sheets and sent through Telegram or email, and we keep them only as long as needed to handle the request and settle accounts with the partner.

If you write to us by email or WhatsApp, we use your message only to reply. Card payments for our guides are processed by Stripe, and we never see your card number.

You can ask for access, correction or deletion of your data at the contact above. You can also complain to the Spanish Data Protection Agency (aepd.es).

## Cookies
We use Google Analytics and the Skimlinks and Awin affiliate scripts, and they set cookies only if you accept them in the cookie notice. If you decline, the site and all links work the same way. We also count visits and link clicks in total, without cookies. Some search forms and price maps are loaded from Travelpayouts and may use their own cookies. When you open a provider's website, that provider applies its own cookie policy.

To change your choice, clear this site's data in your browser and the notice will appear again. Details are on the [cookie policy page](/cookies) (in Spanish).'''),
 'es': ('Aviso legal, privacidad y cookies', '''## Aviso legal
Titular de este sitio web: Ievgen Kalmykov (Kalmykov Group), Valencia, España. Contacto: hola@kalmykovgroup.com · WhatsApp +34 624 916 605. NIF/NIE: se indicará tras el alta como autónomo. En cumplimiento de la Ley 34/2002 (LSSI-CE).

Este sitio publica información de viaje sobre España y enlaces a servicios de reserva de terceros (vuelos, hoteles, alquiler de coches, traslados, eSIM, tours, reclamaciones de vuelos). No vendemos estos servicios: las reservas, los pagos y la atención al cliente corren a cargo de cada proveedor según sus propias condiciones. La información es orientativa; precios, normas y horarios pueden cambiar: compruébalos siempre en la web del proveedor antes de reservar.

## Enlaces de afiliados
Algunos enlaces son de afiliados (red Travelpayouts, DiscoverCars y otros). Si reservas a través de ellos, podemos recibir una comisión. El precio para ti es el mismo que en la web del proveedor.

## Privacidad
Este sitio no tiene registro de usuarios. Si rellenas un formulario de solicitud (escuelas de español, abogados, hipoteca y otros servicios), recibimos solo lo que escribes: nombre, teléfono, correo, forma de contacto, tu consulta y, en algunas escuelas, la fecha de nacimiento. Usamos esos datos para gestionar tu solicitud y los enviamos al especialista o a la escuela que has elegido para que te contacte. La base legal es tu consentimiento (art. 6.1.a RGPD), que puedes retirar en cualquier momento. Las solicitudes se guardan en Google Sheets, se envían por Telegram o correo electrónico y se conservan solo el tiempo necesario para gestionarlas y liquidar cuentas con el colaborador.

Si nos escribes por correo o WhatsApp, usamos tu mensaje solo para responderte. Los pagos con tarjeta de nuestras guías los procesa Stripe y nosotros no vemos el número de tu tarjeta.

Puedes pedir acceso, rectificación o supresión de tus datos en el contacto indicado y reclamar ante la Agencia Española de Protección de Datos (aepd.es).

## Cookies
Usamos Google Analytics y los scripts de afiliación de Skimlinks y Awin, que instalan cookies solo si las aceptas en el aviso. Si las rechazas, la web y los enlaces funcionan igual. También contamos el total de visitas y clics, sin cookies. Algunos buscadores y mapas de precios se cargan desde Travelpayouts y pueden usar sus propias cookies. Al abrir la web de un proveedor, se aplica su política de cookies.

Para cambiar tu elección, borra los datos de este sitio en tu navegador y el aviso volverá a aparecer. Más detalles en la [política de cookies](/cookies).'''),
}

def legal_page(lang):
    t, body = LEGAL[lang]
    alts = {'en': '/en/legal', 'es': '/es/legal'}
    return (page_head(lang, t + ' — Kalmykov Group', t, f'/{lang}/legal', alts)
            + f'<body class="v-c"><div class="wrap"><p style="margin:14px 0 0"><a href="/{lang}/" style="font-weight:700;text-decoration:none">{UI[lang]["home"]}</a></p>'
            f'<article class="art"><h1>{t}</h1>{render(body)}</article></div></body></html>\n').replace('<h2>Cookies</h2>', '<h2 id="cookies">Cookies</h2>')

# ── sitemap ───────────────────────────────────────────────────────────────────────────────────
def update_sitemap(all_urls):
    p = SITE / 'sitemap.xml'
    s = p.read_text(encoding='utf-8')
    s = re.sub(r'\s*<url><loc>https://kalmykovgroup\.com/(?:en|es)/[^<]*</loc>.*?</url>', '', s, flags=re.S)
    add = ''.join(f'\n<url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod></url>' for u, d in all_urls)
    s = s.replace('</urlset>', add + '\n</urlset>')
    p.write_text(s, encoding='utf-8')

def main():
    write_css()
    try:  # 22.12.2026: календарь забастовок EN/ES из sait/_i18n/zabastovki.json
        import zabastovki; zabastovki.sobrat()
    except Exception as e: print('zabastovki:', e)
    urls = []
    report = []
    for lang in ('en', 'es'):
        items = load(lang)
        d = SITE / lang; (d / UI[lang]['art']).mkdir(parents=True, exist_ok=True)
        keep = {x['slug'] for x in items}
        for f in (d / UI[lang]['art']).glob('*.html'):
            if f.stem not in keep and f.name != 'index.html': f.unlink()
        for a in items:
            (d / UI[lang]['art'] / f'{a["slug"]}.html').write_text(article_page(lang, a, items), encoding='utf-8')
            if not a.get('glavnaya'): urls.append((art_url(lang, a['slug']), a.get('updated', a['date'])))
        (d / UI[lang]['art'] / 'index.html').write_text(list_page(lang, items), encoding='utf-8')
        h, miss = home_page(lang, items)
        (d / 'index.html').write_text(h, encoding='utf-8')
        (d / 'legal.html').write_text(legal_page(lang), encoding='utf-8')
        urls += [(f'/{lang}/', TODAY), (f'/{lang}/{UI[lang]["art"]}/', TODAY)]
        report.append(f'{lang}: {len(items)} статей' + (f', без перевода в блоке «Поездки»: {miss}' if miss else ''))
    try:  # 06.12.2026: языковые школы на EN/ES (tools/shkoly_intl.py)
        import shkoly_build; shkoly_build.build()   # 29.12.2026: новый вид, 4 языка сразу
        import god_build; god_build.build()   # 01.01.2027: «Год в Испании», 4 языка
        urls += [(god_build.URL[l], TODAY) for l in ('en', 'es')]
        urls += [(shkoly_build.URL[l](s), TODAY) for l in ('en', 'es') for s in ('',) + shkoly_build.SL]
    except Exception as e: print('shkoly_intl:', e)
    try:  # 07.12.2026: страховка (Анна) на EN/ES (tools/strahovka_intl.py)
        import strahovka_intl; strahovka_intl.main()
        urls += [('/en/insurance/', TODAY), ('/es/seguros/', TODAY)]
    except Exception as e: print('strahovka_intl:', e)
    try:  # 24.12.2026: 6 страниц на нидерландском и немецком (tools/nl_de_build.py)
        import nl_de_build; urls += [(x, TODAY) for x in nl_de_build.main()]
    except Exception as e: print('nl_de_build:', e)
    urls += [('/en/lawyers/', TODAY), ('/es/abogados/', TODAY), ('/en/mortgage/', TODAY), ('/es/hipoteca/', TODAY)]  # 26.11.2026: страницы юристов (tools/yuristy_build.py)
    update_sitemap(urls)
    print('; '.join(report))
    print('ссылки EN/ES:', relink_all())
    print('TravelPass в полосе акций:', travelpass_promo())
    try:  # 24.11.2026: счётчик Cloudflare Web Analytics во все страницы сайта (tools/beacon.py)
        import beacon; print('счётчик:', beacon.add_all())
    except Exception as e: print('beacon:', e)
    try:  # 26.11.2026: кнопка «Наверх» на всех страницах (tools/naverh.py)
        import yuristy_build; yuristy_build.main()
        import ipoteka_build; ipoteka_build.main()   # 03.12.2026: форма ипотеки на UA/EN/ES
        import ua_pages; ua_pages.build()   # 16.12.2026: украинские версии страниц партнёров и каталогов
        import naverh; print('наверх:', naverh.add_all())
        import kg_pages; print('kg-pages.css:', kg_pages.add_all())
        import help_yurist; print('кнопка юристов в «Нужна помощь»:', help_yurist.run())   # 16.12.2026   # 06.12.2026: внутренние страницы RU/UA на дизайн-системе
        import ga; print('аналитика:', ga.add_all())   # 26.11.2026: Google Analytics + согласие на cookie (tools/ga.py)
        import partnery; print('партнёрские коды:', partnery.add_all())   # 06.12.2026: Awin + Skimlinks после согласия (tools/partnery.py)
    except Exception as e: print('naverh:', e)
    try:  # 26.11.2026: окошко «имя, фамилия, телефон» перед WhatsApp к партнёру (tools/waform.py)
        import waform; print('окошко WhatsApp:', waform.add_all())
    except Exception as e: print('waform:', e)
    try:  # 10.12.2026: единый вид v2 всех внутренних страниц и статей (tools/kg_v2.py, одобрено Евгением) — последним шагом
        import kg_v2; kg_v2.run_all()
    except Exception as e: print('kg_v2:', e)

if __name__ == '__main__':
    main()

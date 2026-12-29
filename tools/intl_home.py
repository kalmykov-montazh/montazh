#!/usr/bin/env python3
# Главные /en/ и /es/ в новом дизайне kg.css (06.12.2026, решение Евгения: «в этот формат красивый»).
# Что есть на EN/ES: языковые школы, юристы, ипотечный брокер, счёт BBVA с кодом, сервисы для поездок, статьи и новости.
# 06.12.2026 вечер (Евгений): платный гайд по аренде ES/EN 19 € — блок «Наши гайды» в самом верху (guides()), оплата Stripe, PDF со страницы /dl.
# Чего нет (решение Евгения 06.12.2026): консультаций и разбора договоров, эфира с адвокатом, монтажа роликов.
# Страховка (Анна) — только когда подтвердит, что работает с англо- и испаноговорящими: тогда поставить карточку в SPEC_EXTRA.
# Блок «Поездки» берётся из русской главной (между <!--trip--> и <!--/trip-->) и переводится по _i18n/<lang>.json + TRIP_X.
# Вызывается из tools/intl_build.py (home_page).
import re, json
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
I18N = SITE / '_i18n'
U = 'https://images.unsplash.com/'

TRIP_X = {
 'en': {'Путешествия': 'Travel', 'Полезные сервисы для поездок': 'Useful travel services',
        'Билеты, отели, машины, трансферы, eSIM и экскурсии. Цена как на сайте самого сервиса': 'Flights, hotels, car hire, transfers, eSIM and tours. Same price as on the service’s own website',
        'Музеи без очереди': 'Skip-the-line museums', 'Билеты на достопримечательности': 'Tickets to top sights',
        'Камера хранения': 'Luggage storage', 'Оставить чемодан в городе на пару часов': 'Leave your suitcase in town for a few hours',
        'Сравнить цену отеля': 'Compare hotel prices', 'Где тот же отель дешевле': 'Find the same hotel for less',
        'Аудиогид по городу': 'City audio guide', 'Гуляете сами, рассказ в наушниках': 'Explore on your own with a story in your headphones',
        'Куда дёшево из Валенсии': 'Cheap flights from Valencia',
        'Свои сайты, банк и ТВ из Испании': 'Your home banking, sites and TV from abroad',
        # 16.12.2026 новый раздел поездок: наш поиск отелей и сравнение цен
        "Поездки и бронирование": "Travel and bookings",
        "Наш поиск отелей и проверенные сервисы для поездки": "Our hotel search and trusted travel services",
        "Поиск Kalmykov Group": "Kalmykov Group search",
        "Отели и апартаменты": "Hotels and apartments",
        "Найдите жильё для поездки в Испанию и другие направления": "Find a place to stay in Spain and other destinations",
        "Авиабилеты Kalmykov Group": "Kalmykov Group flights",
        "Экскурсии —": "Tours —",
        "скоро": "coming soon",
        "Город или название отеля": "City or hotel name",
        "Заезд": "Check-in",
        "Выезд": "Check-out",
        "Гости и номера": "Guests and rooms",
        "1 гость · 1 номер": "1 guest · 1 room",
        "2 гостя · 1 номер": "2 guests · 1 room",
        "3 гостя · 1 номер": "3 guests · 1 room",
        "4 гостя · 1 номер": "4 guests · 1 room",
        "4 гостя · 2 номера": "4 guests · 2 rooms",
        "5 гостей · 2 номера": "5 guests · 2 rooms",
        "6 гостей · 2 номера": "6 guests · 2 rooms",
        "6 гостей · 3 номера": "6 guests · 3 rooms",
        "Найти жильё": "Find a stay",
        "Поиск от Kalmykov Group.": "Search by Kalmykov Group.",
        "Отели продаёт и бронирует Nuitée Travel Limited (Ирландия): оплата, подтверждение, отмены и поддержка 24/7 у них, vip.support@nuitee.com. Kalmykov Group получает за это вознаграждение. Условия и итоговая стоимость показываются перед оплатой.": "Hotels are sold and booked by Nuitée Travel Limited (Ireland), which handles payment, confirmation, cancellations and 24/7 support at vip.support@nuitee.com. Kalmykov Group receives a commission. Terms and the final price are shown before you pay.",
        "🤖 Подберу 3 отеля на ваши даты в Telegram за минуту →": "🤖 Get 3 hotel picks for your dates in Telegram in a minute →",
        "Не нашли подходящий вариант? Посмотрите ещё на Trip.com →": "Didn’t find the right place? Also check Booking.com →",
        "Сравнили цены на отели в Валенсии": "We compared hotel prices in Valencia",
        "Проверено 16.12.2026": "Checked on 16 Dec 2026",
        "30 января – 1 февраля 2027, 2 ночи, 2 взрослых, самый дешёвый двухместный номер с налогами. Цены за ночь": "30 January – 1 February 2027, 2 nights, 2 adults, the cheapest double room including taxes. Prices per night",
        "121 € против 151 €": "€121 vs €151",
        "125 € против 152 €": "€125 vs €152",
        "129 € против 148,50 €": "€129 vs €148.50",
        "Наш поиск": "Our search",
        "Дешевле на 30 € за ночь": "€30 cheaper per night",
        "Дешевле на 27 € за ночь": "€27 cheaper per night",
        "Дешевле на 19,50 € за ночь": "€19.50 cheaper per night",
        "Casual Socarrat: завтрак включён и у нас, и на Booking. На Booking 302 € за 2 ночи.": "Casual Socarrat: breakfast included on both sites. €302 for 2 nights on Booking.",
        "Petit Palace Ruzafa: двухместный номер, без завтрака. На Booking 304 € за 2 ночи.": "Petit Palace Ruzafa: double room, no breakfast. €304 for 2 nights on Booking.",
        "SH Valencia Palace: пять звёзд, двухместный номер. На Booking 297 € за 2 ночи.": "SH Valencia Palace: five stars, double room. €297 for 2 nights on Booking.",
        "Цена в нашем поиске отелей, Casual Socarrat": "Price in our hotel search, Casual Socarrat",
        "Цена в нашем поиске отелей, Petit Palace Ruzafa": "Price in our hotel search, Petit Palace Ruzafa",
        "Цена в нашем поиске отелей, SH Valencia Palace": "Price in our hotel search, SH Valencia Palace",
        "Цена на Booking, Casual Socarrat, те же даты": "Price on Booking, Casual Socarrat, same dates",
        "Цена на Booking, Petit Palace Ruzafa, те же даты": "Price on Booking, Petit Palace Ruzafa, same dates",
        "Цена на Booking, SH Valencia Palace, те же даты": "Price on Booking, SH Valencia Palace, same dates",
        "Наш поиск Kalmykov Group": "Kalmykov Group search",
        "Booking, те же даты": "Booking, same dates",
        "Цены Booking показаны без входа в аккаунт. Участникам Booking он даёт скидку, но и с ней в этих трёх отелях наша цена ниже. Цены меняются каждый день, поэтому проверьте на свои даты. Нажмите на скриншот, чтобы увеличить": "Booking prices are shown without logging in. Booking gives its members a discount, but even with it our price is lower at these three hotels. Prices change every day, so check your own dates. Tap a screenshot to enlarge it",
        "Проверить цены на свои даты": "Check prices for your dates",
        "Наш поиск перелётов": "Our flight search",
        "Все авиакомпании сразу": "All airlines at once",
        "Водитель встретит с табличкой": "A driver meets you with a name sign",
        "Все сервисы для поездок →": "All travel services →",
        "Музеи без очереди": "Skip-the-line museums",
        },
 'es': {'Путешествия': 'Viajes', 'Полезные сервисы для поездок': 'Servicios útiles para viajar',
        'Билеты, отели, машины, трансферы, eSIM и экскурсии. Цена как на сайте самого сервиса': 'Vuelos, hoteles, coches, traslados, eSIM y excursiones. El mismo precio que en la web del servicio',
        'Музеи без очереди': 'Museos sin colas', 'Билеты на достопримечательности': 'Entradas a los principales monumentos',
        'Камера хранения': 'Consigna de equipaje', 'Оставить чемодан в городе на пару часов': 'Deja la maleta en la ciudad unas horas',
        'Сравнить цену отеля': 'Comparar precios de hotel', 'Где тот же отель дешевле': 'Dónde sale más barato el mismo hotel',
        'Аудиогид по городу': 'Audioguía de la ciudad', 'Гуляете сами, рассказ в наушниках': 'Pasea a tu aire con la historia en los auriculares',
        'Куда дёшево из Валенсии': 'Vuelos baratos desde Valencia',
        'Свои сайты, банк и ТВ из Испании': 'Tu banca, tus webs y tu TV desde fuera',
        # 16.12.2026 новый раздел поездок: наш поиск отелей и сравнение цен
        "Поездки и бронирование": "Viajes y reservas",
        "Наш поиск отелей и проверенные сервисы для поездки": "Nuestro buscador de hoteles y servicios de viaje de confianza",
        "Поиск Kalmykov Group": "Buscador Kalmykov Group",
        "Отели и апартаменты": "Hoteles y apartamentos",
        "Найдите жильё для поездки в Испанию и другие направления": "Encuentra alojamiento en España y otros destinos",
        "Авиабилеты Kalmykov Group": "Vuelos Kalmykov Group",
        "Экскурсии —": "Excursiones —",
        "скоро": "próximamente",
        "Город или название отеля": "Ciudad o nombre del hotel",
        "Заезд": "Entrada",
        "Выезд": "Salida",
        "Гости и номера": "Huéspedes y habitaciones",
        "1 гость · 1 номер": "1 huésped · 1 habitación",
        "2 гостя · 1 номер": "2 huéspedes · 1 habitación",
        "3 гостя · 1 номер": "3 huéspedes · 1 habitación",
        "4 гостя · 1 номер": "4 huéspedes · 1 habitación",
        "4 гостя · 2 номера": "4 huéspedes · 2 habitaciones",
        "5 гостей · 2 номера": "5 huéspedes · 2 habitaciones",
        "6 гостей · 2 номера": "6 huéspedes · 2 habitaciones",
        "6 гостей · 3 номера": "6 huéspedes · 3 habitaciones",
        "Найти жильё": "Buscar alojamiento",
        "Поиск от Kalmykov Group.": "Buscador de Kalmykov Group.",
        "Отели продаёт и бронирует Nuitée Travel Limited (Ирландия): оплата, подтверждение, отмены и поддержка 24/7 у них, vip.support@nuitee.com. Kalmykov Group получает за это вознаграждение. Условия и итоговая стоимость показываются перед оплатой.": "Los hoteles los vende y reserva Nuitée Travel Limited (Irlanda), que se encarga del pago, la confirmación, las cancelaciones y la atención 24/7 en vip.support@nuitee.com. Kalmykov Group recibe una comisión. Las condiciones y el precio final se muestran antes de pagar.",
        "🤖 Подберу 3 отеля на ваши даты в Telegram за минуту →": "🤖 Te propongo 3 hoteles para tus fechas en Telegram en un minuto →",
        "Не нашли подходящий вариант? Посмотрите ещё на Trip.com →": "¿No encuentras lo que buscas? Mira también en Booking.com →",
        "Сравнили цены на отели в Валенсии": "Comparamos precios de hoteles en Valencia",
        "Проверено 16.12.2026": "Comprobado el 16/12/2026",
        "30 января – 1 февраля 2027, 2 ночи, 2 взрослых, самый дешёвый двухместный номер с налогами. Цены за ночь": "Del 30 de enero al 1 de febrero de 2027, 2 noches, 2 adultos, la habitación doble más barata con impuestos. Precios por noche",
        "121 € против 151 €": "121 € frente a 151 €",
        "125 € против 152 €": "125 € frente a 152 €",
        "129 € против 148,50 €": "129 € frente a 148,50 €",
        "Наш поиск": "Nuestro buscador",
        "Дешевле на 30 € за ночь": "30 € menos por noche",
        "Дешевле на 27 € за ночь": "27 € menos por noche",
        "Дешевле на 19,50 € за ночь": "19,50 € menos por noche",
        "Casual Socarrat: завтрак включён и у нас, и на Booking. На Booking 302 € за 2 ночи.": "Casual Socarrat: desayuno incluido en los dos sitios. En Booking, 302 € por 2 noches.",
        "Petit Palace Ruzafa: двухместный номер, без завтрака. На Booking 304 € за 2 ночи.": "Petit Palace Ruzafa: habitación doble sin desayuno. En Booking, 304 € por 2 noches.",
        "SH Valencia Palace: пять звёзд, двухместный номер. На Booking 297 € за 2 ночи.": "SH Valencia Palace: cinco estrellas, habitación doble. En Booking, 297 € por 2 noches.",
        "Цена в нашем поиске отелей, Casual Socarrat": "Precio en nuestro buscador, Casual Socarrat",
        "Цена в нашем поиске отелей, Petit Palace Ruzafa": "Precio en nuestro buscador, Petit Palace Ruzafa",
        "Цена в нашем поиске отелей, SH Valencia Palace": "Precio en nuestro buscador, SH Valencia Palace",
        "Цена на Booking, Casual Socarrat, те же даты": "Precio en Booking, Casual Socarrat, mismas fechas",
        "Цена на Booking, Petit Palace Ruzafa, те же даты": "Precio en Booking, Petit Palace Ruzafa, mismas fechas",
        "Цена на Booking, SH Valencia Palace, те же даты": "Precio en Booking, SH Valencia Palace, mismas fechas",
        "Наш поиск Kalmykov Group": "Buscador Kalmykov Group",
        "Booking, те же даты": "Booking, mismas fechas",
        "Цены Booking показаны без входа в аккаунт. Участникам Booking он даёт скидку, но и с ней в этих трёх отелях наша цена ниже. Цены меняются каждый день, поэтому проверьте на свои даты. Нажмите на скриншот, чтобы увеличить": "Los precios de Booking se muestran sin iniciar sesión. Booking da un descuento a sus miembros, pero incluso con él nuestro precio es más bajo en estos tres hoteles. Los precios cambian cada día, así que compruébalos para tus fechas. Pulsa en una captura para ampliarla",
        "Проверить цены на свои даты": "Ver precios para mis fechas",
        "Наш поиск перелётов": "Nuestro buscador de vuelos",
        "Все авиакомпании сразу": "Todas las aerolíneas a la vez",
        "Водитель встретит с табличкой": "Un conductor te espera con un cartel",
        "Все сервисы для поездок →": "Todos los servicios de viaje →",
        },
}

TX = {
 'en': dict(
   nav=[('#h-shk', 'Spanish schools'), ('#h-pz', 'Specialists'), ('#h-trip', 'Travel'), ('/en/guides/', 'Guides')],
   hero_t='Living in Spain, made easier', hero_d='Spanish schools in Valencia, trusted lawyers and a mortgage broker, plus the travel services we use ourselves',
   b1='Spanish schools', b2='Trusted specialists',
   tag='Valencia, Spain · life and travel in Spain', subs='<b>20,000+</b> people follow us on social media', loc='en-GB',
   shk_eye='Partners · education', shk_h='Study Spanish in Valencia',
   shk_s='Student visa, DELE exam, summer camps for kids and courses for people already living here. Three schools we work with directly',
   shk=[('espanole', 'Españolé International House', 'Official DELE exam centre, courses from age 16, school accommodation, summer camp for kids', 'All-inclusive'),
        ('aip', 'AIP Language Institute', 'One-year course for a student visa and DELE preparation', 'Student visa'),
        ('euroace', 'Euroace', 'Conversational Spanish and private lessons, also in the evening after work', 'For residents')],
   shk_req='Request to', shk_b='Help me choose →', shk_bs='Not sure which one fits? Compare the three schools on one page',
   pz_eye='Partners', pz_h='Trusted specialists',
   bbva=('BBVA bank', 'UP TO €450 BONUS', 'BBVA account with a bonus',
         'Up to €50 for card purchases in the first 45 days and another €400 if a salary or pension of €800+ is paid into the account',
         'Invitation code', 'Copy code', 'Copied ✓', 'Enter the code when you open the account in the BBVA app. The terms are set by the bank'),
   news_h='Spain news', guides_h='Guides for travelling to and living in Spain', all_g='All guides →',
   about_h='About us',
   f_partners='Partners', f_read='Read', f_lawyers='Lawyers', f_mort='Mortgage', f_schools='Language schools', f_guides='Guides', f_city='Valencia, Spain',
 ),
 'es': dict(
   nav=[('#h-shk', 'Escuelas de español'), ('#h-pz', 'Especialistas'), ('#h-trip', 'Viajes'), ('/es/guias/', 'Guías')],
   hero_t='Vivir en España, más fácil', hero_d='Escuelas de español en Valencia, abogados y bróker hipotecario de confianza, y los servicios de viaje que usamos nosotros',
   b1='Escuelas de español', b2='Especialistas de confianza',
   tag='Valencia, España · vida y viajes en España', subs='<b>20 000+</b> personas nos siguen en redes', loc='es-ES',
   shk_eye='Socios · formación', shk_h='Estudiar español en Valencia',
   shk_s='Examen DELE, visado de estudiante, campamentos de verano para niños y cursos para quien ya vive aquí. Tres escuelas con las que trabajamos directamente',
   shk=[('espanole', 'Españolé International House', 'Centro examinador oficial del DELE, cursos desde 16 años, alojamiento y campamento de verano para niños', 'DELE y campamentos'),
        ('aip', 'AIP Language Institute', 'Curso anual para el visado de estudiante y preparación del DELE', 'Visado de estudiante'),
        ('euroace', 'Euroace', 'Español conversacional y clases particulares, también por la tarde', 'Para residentes')],
   shk_req='Solicitud a', shk_b='Ayúdame a elegir →', shk_bs='¿No sabes cuál te conviene? Compara las tres escuelas en una página',
   pz_eye='Socios', pz_h='Especialistas de confianza',
   bbva=('Banco BBVA', 'HASTA 450 € DE BONIFICACIÓN', 'Cuenta BBVA con bonificación',
         'Hasta 50 € por compras con tarjeta en los primeros 45 días y otros 400 € si domicilias una nómina o pensión desde 800 €',
         'Código de invitación', 'Copiar código', 'Copiado ✓', 'Introduce el código al abrir la cuenta en la app de BBVA. Las condiciones las fija el banco'),
   news_h='Noticias de España', guides_h='Guías para viajar y vivir en España', all_g='Todas las guías →',
   about_h='Quiénes somos',
   f_partners='Socios', f_read='Leer', f_lawyers='Abogados', f_mort='Hipoteca', f_schools='Escuelas de español', f_guides='Guías', f_city='Valencia, España',
 ),
}
SCH_DIR = {'en': '/en/schools/', 'es': '/es/escuelas/'}
LAW = {'en': '/en/lawyers/', 'es': '/es/abogados/'}
MORT = {'en': '/en/mortgage/', 'es': '/es/hipoteca/'}
INS = {'en': '/en/insurance/', 'es': '/es/seguros/'}   # 07.12.2026: страховка — Анна (tools/strahovka_intl.py)
INS_CARD = {
 'en': ('Insurance agent', 'IN 6 LANGUAGES', 'Insurance in Spain', 'Home, rented property and unpaid rent, community of owners, health for residency, life. Anna finds the right policy',
        ['Home', 'Unpaid rent', 'Community', 'Health'], 'Write on WhatsApp →'),
 'es': ('Agente de seguros', 'EN 6 IDIOMAS', 'Seguros en España', 'Hogar, vivienda en alquiler e impago, comunidad de propietarios, salud para la residencia, vida. Anna te ayuda a elegir la póliza',
        ['Hogar', 'Impago', 'Comunidad', 'Salud'], 'Escribir por WhatsApp →'),
}
FEST = {
 'en': {"ny1": ["🎄", "Season’s greetings!", "A warm New Year in your home in Spain"], "xm": ["🎄", "¡Feliz Navidad!", "Merry Christmas and a peaceful home"],
        "ny2": ["✨", "Happy New Year!", "May this be your year in Spain"], "re": ["👑", "Día de Reyes", "Happy Three Kings’ Day!"],
        "hw": ["🎃", "Happy Halloween!", "No scary surprises this year"], "fl": ["🎆", "Fallas in Valencia!", "Fireworks, lights and a city-wide party"],
        "ea": ["🌷", "Happy Easter!", "Peace and warmth to your home"]},
 'es': {"ny1": ["🎄", "¡Felices fiestas!", "Un Año Nuevo cálido en tu casa en España"], "xm": ["🎄", "¡Feliz Navidad!", "Que en tu casa haya calma y calor"],
        "ny2": ["✨", "¡Feliz Año Nuevo!", "Que este sea tu año en España"], "re": ["👑", "Día de Reyes", "¡Feliz Día de Reyes!"],
        "hw": ["🎃", "¡Feliz Halloween!", "Sin sustos este año"], "fl": ["🎆", "¡Fallas en Valencia!", "Fuegos, luces y fiesta en toda la ciudad"],
        "ea": ["🌷", "¡Felices Pascuas!", "Paz y calor para tu hogar"]},
}


def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def fire(href, img, title, sub, until=''):
    u = f' data-until="{until}"' if until else ''
    return (f'<a href="{href}" target="_blank" rel="sponsored noopener"{u}><span class="fire" style="background-image:url({U}{img}?auto=format&amp;fit=crop&amp;w=120&amp;h=120&amp;q=70)"></span>'
            f'<span><b>{title}</b><br>{sub}</span></a>\n')


def trip(lang, ru, ib):
    from ua_build import translate
    en = lang == 'en'
    t = ru[ru.index('<!--trip-->'):ru.index('<!--/trip-->') + len('<!--/trip-->')]
    # 13.12.2026: раскрывающиеся разделы поездок (razvorot_main) — только RU/UA; на EN/ES вместо них кнопка на /en/travel/, иначе на главную лезла кириллица
    t = re.sub(r'<!--razv-poezdki-->.*?<!--/razv-poezdki-->', '<a class="trip-all" href="/poezdki/"></a>', t, flags=re.S)
    d = json.loads((I18N / f'{lang}.json').read_text(encoding='utf-8')); d.update(TRIP_X[lang])
    b, miss = translate(t, d)
    # 10.12.2026: свой каталог сервисов на EN/ES — /en/travel/, /es/viajes/ (tools/travel_intl.py), кнопки «Все N сервисов» ведут туда
    import travel_intl
    travel_intl.main()
    n = travel_intl.count(lang); u = travel_intl.DIR[lang]
    b = re.sub(r'<a class="v4all" href="[^"]*"', f'<a class="v4all" href="{u}?src=main"', b, count=1)   # 16.12.2026: «Все сервисы» на каталог своего языка
    b = re.sub(r'<a class="allsv".*?</a>', f'<a class="allsv" href="{u}"><span>' + (f'All {n} services' if en else f'Los {n} servicios') + '</span><span class="arr">➜</span></a>', b, count=1, flags=re.S)
    b = re.sub(r'<a class="trip-all".*?</a>', f'<a class="trip-all" href="{u}"><span></span><span><b>' + (f'All {n} travel services →' if en else f'Los {n} servicios de viaje →')
               + '</b><small>' + ('Flights, hotels, trains, ferries, cars, eSIM, tours and insurance on one page' if en else 'Vuelos, hoteles, trenes, ferris, coches, eSIM, tours y seguro en una página') + '</small></span></a>', b, count=1, flags=re.S)
    # русские экскурсии (Tripster) → Viator; ссылки сервисов на языке страницы
    b = re.sub(r'<a href="https://tripster\.tpk\.ro/[^"]*".*?</a>\n',
               fire('https://viator.tpk.ro/' + ('UFudzZpf' if en else 'VGcVd3bS'), 'photo-1488646953014-85cb44e25828',
                    'Guided tours' if en else 'Tours guiados', 'Viator — Valencia, Barcelona, Madrid'), b, flags=re.S)
    b = b.replace('language=ru&amp;', f'language={lang}&amp;')   # 16.12.2026 наш поиск отелей на языке страницы
    b = b.replace('www.discovercars.com/ru/', 'www.discovercars.com/' + ('' if en else 'es/')).replace('locale=ru', f'locale={lang}')
    b = b.replace('aviasales.tpk.ro/Y9TqwkLa?erid=2VtzqvviSsy', f'www.aviasales.com/?marker=809770.{lang}&amp;locale={lang}&amp;currency=eur')
    b = b.replace('kalmykovgroup.com/go/tp/aviasales/Y9TqwkLa?erid=2VtzqvviSsy', f'www.aviasales.com/?marker=809770.{lang}&amp;locale={lang}&amp;currency=eur')   # 10.12.2026: та же ссылка в виде /go/tp/
    from urllib.parse import quote as _q
    b = re.sub(r'https://www\.awin1\.com/cread\.php\?awinmid=107814&amp;awinaffid=3169689&amp;clickref=ru-promo&amp;ued=[^"]+',
               'https://www.awin1.com/cread.php?awinmid=107814&amp;awinaffid=3169689&amp;clickref=' + lang + '-promo&amp;ued='
               + _q('https://simbye.com/discount/KALMYKOV' + ('' if en else '?redirect=/es'), safe=''), b)
    # GetYourGuide Black Friday — до 6 декабря (письмо Travelpayouts 01.12)
    b = re.sub(r'(<a href="https://getyourguide\.tpk\.ro/[^"]*"[^>]*?)data-until="2026-12-01"(.*?)<b>[^<]*</b><br>[^<]*</span>',
               lambda m: m.group(1) + 'data-until="2026-12-06"' + m.group(2)
               + ('<b>Tours up to −40%</b><br>GetYourGuide, Black Friday, until 6 December</span>' if en
                  else '<b>Tours hasta −40 %</b><br>GetYourGuide, Black Friday, hasta el 6 de diciembre</span>'), b, count=1, flags=re.S)
    # Отели: Booking вместо Trip.com, Trip.com — строкой «сравнить»
    bk = ib.booking(lang)
    # 17.12.2026: менять только запасную (rel="sponsored"), а не первую kgh-alt — первой стоит кнопка бота, её ссылку раньше по ошибке заменяло на Booking
    b = re.sub(r'(<a class="kgh-alt" href=")[^"]+(" target="_blank" rel="sponsored)', lambda mm: mm.group(1) + bk[1] + mm.group(2), b, count=1)   # 16.12.2026 запасная кнопка EN/ES — Booking
    # 20.12.2026: бот отвечает только по-русски, на EN/ES его кнопку не ставим — наш поиск отелей стоит прямо над ней
    b = re.sub(r'<a class="kgh-alt" href="https://t\.me/kalmykov_spain_bot[^"]*"[^>]*>.*?</a>', '', b, flags=re.S)
    m = re.search(r'<section class="hp" data-p="ho">.*?</section>', b, re.S)
    if m:
        sec = m.group(0)
        sec = re.sub(r'<small>[^<]*</small>', '<small>' + ('Booking.com · hotels &amp; apartments' if en else 'Booking.com · hoteles y apartamentos') + '</small>', sec, count=1)
        tr = re.search(r'https://trip\.tpk\.ro/\w+(?:\?erid=\w+)?', sec)
        sec = re.sub(r'https://trip\.tpk\.ro/\w+(?:\?erid=\w+)?', bk[1], sec)
        if tr:
            sec = sec.replace('</ul></section>', '<li>' + ('Compare prices on ' if en else 'Compara precios en ')
                              + f'<a href="{tr.group(0)}" target="_blank" rel="sponsored noopener">Trip.com</a></li></ul></section>')
        b = b.replace(m.group(0), sec)
    # международные сервисы Travelpayouts EN/ES (01.12.2026) — в полосу подборки; лишние скрывает kg-event.js (data-max)
    gc = ib.gocity(lang)
    ours = ib.partners(lang)['ours']
    extra = ''.join([
        fire(ours[1], 'photo-1566073771259-6a8506099945', 'Kalmykov Group Hotels', 'Our search, live prices' if en else 'Nuestro buscador, precios reales'),
        fire(bk[1], 'photo-1566073771259-6a8506099945', esc(bk[0]), 'Hotels and apartments, free cancellation' if en else 'Hoteles y apartamentos, cancelación gratis'),
        fire('https://omio.tpk.ro/' + ('scakTqoP' if en else 'qltNwyWX'), 'photo-1544620347-c4fd4a3d5957',
             'Trains &amp; buses' if en else 'Trenes y autobuses', 'Omio — rail and coach across Spain' if en else 'Omio — tren y bus por España'),
        fire('https://tripadvisor.tpk.ro/' + ('nOfuRelA' if en else 'I3ix07fc'), 'photo-1539037116277-4db20889f2d4',
             'Things to do' if en else 'Qué hacer', 'Tripadvisor — top-rated activities' if en else 'Tripadvisor — actividades mejor valoradas'),
        fire(gc[1], 'photo-1583422409516-2895a77efded', 'Barcelona city pass' if en else 'Pase de Barcelona',
             'Go City — top sights on one pass' if en else 'Go City — museos y visitas en un pase'),
        # 17.12.2026: Agoda и Expedia убраны, из отелей на EN/ES только Booking
    ])
    # Booking и поезда — сразу после машины, остальное — в конец подборки
    if '<div class="v4go">' in b:
        # 16.12.2026: в новом разделе поездок нет полосы «fire» — международные сервисы идут плитками в ряд быстрых ссылок
        go = ''.join(f'<a href="{h}" target="_blank" rel="sponsored noopener"><b>{t}</b><span>{d}</span></a>'
                     for h, t, d in re.findall(r'<a href="([^"]+)"[^>]*><span class="fire"[^>]*></span><span><b>(.*?)</b><br>(.*?)</span></a>', extra))
        i = b.index('<div class="v4go">'); j = b.index('</div>', i)
        b = b[:j] + go + b[j:]
        miss = [x for x in miss if x in b]
        return b, miss
    head, tail = extra.split('\n', 2)[:2], extra.split('\n', 2)[2]
    b = re.sub(r'(<a href="https://www\.discovercars\.com[^"]*"[^>]*><span class="fire".*?</a>\n)', lambda mm: mm.group(1) + '\n'.join(head) + '\n', b, count=1, flags=re.S)
    i = b.index('</div><div class="hub"')
    b = b[:i] + tail + b[i:]
    b = b.replace('data-max="10" data-max-m="6"', 'data-max="16" data-max-m="8"')
    miss = [x for x in miss if x in b]
    return b, miss


def mapdown(lang, ru):
    from ua_build import translate
    m = re.search(r'<div class="kg-block"><div class="mapdown".*?</script>', ru, re.S)
    if not m: return '', []
    d = json.loads((I18N / f'{lang}.json').read_text(encoding='utf-8')); d.update(TRIP_X[lang])
    b, miss = translate(m.group(0), d)
    b = b.replace('locale=ru', f'locale={lang}').replace('shmarker=809770.map', f'shmarker=809770.{lang}map')
    # приложение Aviasales оставляем (решение 22.11.2026), но ссылка русского проекта — на международную
    b = b.replace('https://kalmykovgroup.com/go/tp/aviasales/A5JgFzoU?erid=2VtzqvviSsy', f'https://www.aviasales.com/?marker=809770.{lang}app&amp;locale={lang}')
    return b, miss


def schools(lang):
    x = TX[lang]; base = SCH_DIR[lang]
    cards = ''.join(f'<a class="shkc shkph-on" href="{base}{k}/?src=main"><span class="shkph" style="background-image:url(/img/d/shk{nn}.webp);background-size:cover;background-position:center" aria-hidden="true"></span><b>{n}</b><span>{d}</span><i>{c}</i><em>{x["shk_req"]} {n.split()[0]} →</em></a>' for nn, (k, n, d, c) in enumerate(x['shk'], 1))
    return (f'<section class="shk" aria-labelledby="h-shk"><div class="kg-sh"><div><p class="kg-eye">{x["shk_eye"]}</p><h2 id="h-shk">{x["shk_h"]}</h2>'
            f'<p class="shks">{x["shk_s"]}</p></div></div><div class="shkw">{cards}'
            f'<a class="shkb" href="{base}?src=main">{x["shk_b"]}<small>{x["shk_bs"]}</small></a></div>'
            # 10.12.2026: строка «Clases de inglés… Talkual» убрана — Talkual это фрукты, не английский
            + '</section>')


BB_CSS = ('<style>.pzr2{display:flex;flex-direction:column;gap:14px;min-width:0}.pzr2>.sp{flex:1}'
          '.bbstrip{margin-top:14px;display:grid!important;grid-template-columns:auto 1fr auto auto;align-items:center;gap:6px 20px;padding:16px 22px!important}'
          '.bbstrip>*{order:0!important;margin:0!important}.bbstrip .spk{grid-column:1;grid-row:1}.bbstrip .spf{grid-column:1;grid-row:2}'
          '.bbstrip .sph{grid-column:2;grid-row:1;font-size:18px!important}.bbstrip .spp{grid-column:2;grid-row:2;font-size:13px}'
          '.bbstrip .spcode{grid-column:3;grid-row:1/3;min-width:250px}.bbstrip .spb{grid-column:4;grid-row:1/3;white-space:nowrap}'
          '.bbstrip .spn{grid-column:1/-1;grid-row:3;text-align:left!important}'
          '@media(max-width:900px){.bbstrip{grid-template-columns:1fr!important}.bbstrip>*{grid-column:1!important;grid-row:auto!important}.bbstrip .spcode{min-width:0}}</style>')


def specialists(lang, ib):
    import yuristy_build
    x = TX[lang]
    h, k, f, t, p, chips, btn, url = ib.SPEC[lang]
    mort = (f'<a class="sp" href="{url}?src=main"><span class="spk">{k}</span><b class="spf">{f}</b><b class="sph">{t}</b>'
            f'<span class="spp">{p}</span><span class="spc">' + ''.join(f'<i>{c}</i>' for c in chips) + f'</span><span class="spb">{btn}</span></a>')
    k, f, t, p, cl, cb, ok, n = x['bbva']
    bank = (BB_CSS + f'<div class="sp spbank bbstrip"><span class="spk">{k}</span><b class="spf">{f}</b><b class="sph" id="h-bonus">{t}</b><span class="spp">{p}</span>'
            f'<span class="spcode"><small>{cl}</small><b id="bbvacode">14C70020F574B9</b></span><button type="button" class="spb" id="copybbva">{cb}</button>'
            f'<span class="spn">{n}</span></div>')
    js = ("<script>(function(){var b=document.getElementById('copybbva');if(!b)return;b.addEventListener('click',function(){var c=document.getElementById('bbvacode').textContent;"
          f"function done(){{b.textContent='{ok}';b.classList.add('ok');setTimeout(function(){{b.textContent='{cb}';b.classList.remove('ok')}},1800)}}"
          "try{navigator.clipboard.writeText(c).then(done,done)}catch(e){done()}})})()</script>")
    lw = yuristy_build.insert('<!--lw--><!--/lw-->', lang)
    k2, f2, t2, p2, c2, b2 = INS_CARD[lang]
    ins = (f'<a class="sp" href="{INS[lang]}"><span class="spk">{k2}</span><b class="spf">{f2}</b><b class="sph">{t2}</b>'
           f'<span class="spp">{p2}</span><span class="spc">' + ''.join(f'<i>{c}</i>' for c in c2) + f'</span><span class="spb">{b2}</span></a>')
    return (f'<section class="pz pzup" aria-labelledby="h-pz"><div class="kg-sh"><div><p class="kg-eye">{x["pz_eye"]}</p><h2 class="pzh" id="h-pz">{x["pz_h"]}</h2></div></div>'
            f'<div class="pzrow">{lw}<div class="pzr2">{mort}{ins}</div></div>{bank}</section>' + js)  # 13.12.2026 (Евгений): напротив юристов 2 карточки, BBVA полосой снизу


def reads(lang, items, ib):
    x = TX[lang]; u = ib.UI[lang]
    box = 'style="background:var(--surface);border-radius:20px;padding:20px 24px"'
    def ul(lst): return '<ul style="margin:0;padding-left:20px;line-height:1.6">' + ''.join(f'<li><a href="{ib.art_url(lang, a["slug"])}">{esc(a["title"])}</a></li>' for a in lst) + '</ul>'
    guides = [a for a in items if a['kind'] != 'news'][:6]; news = sorted((a for a in items if a['kind'] == 'news' and not (a.get('glavnaya') or a.get('svezhee'))), key=lambda a: a.get('updated') or a['date'], reverse=True)   # 24.12.2026: устаревшие новости одной истории на главную не ставим
    import datetime as _dt
    _s = (_dt.date.today() - _dt.timedelta(days=12)).isoformat()
    news = ([a for a in news if (a.get('updated') or a['date']) >= _s] + [a for a in news if (a.get('updated') or a['date']) < _s][:0 if sum((a.get('updated') or a['date']) >= _s for a in news) >= 3 else 3])[:5]   # прогноз погоды двухнедельной давности тоже не ставим
    h2 = 'style="margin:0 0 10px;font-family:var(--display);font-size:20px"'
    out = '<div class="kg-reads">'
    out += (f'<section class="newsbox" {box}><h2 {h2}>{x["guides_h"]}</h2>{ul(guides)}'
            f'<p style="margin:12px 0 0"><a href="/{lang}/{u["art"]}/" style="font-weight:700">{x["all_g"]}</a></p></section>')
    if news:
        out += f'<section class="newsbox" {box[:-1]};margin-top:16px"><h2 {h2}>{x["news_h"]}</h2>{ul(news)}</section>'
    out += (f'<section class="newsbox" {box[:-1]};grid-column:1/-1"><h2 {h2}>{x["about_h"]}</h2><div style="margin:0 0 8px;line-height:1.6">{u["about"]}</div>'
            f'<div style="font-size:13px;color:#5b6578">{u["ad"]}</div></section></div>')
    if u.get('teaser_h'):
        out = f'<div class="kg-block"><section class="newsbox" {box}><h2 {h2}>{u["teaser_h"]}</h2><div style="line-height:1.6">{u["teaser"]}</div></section></div>' + out
    return out


def footer(lang, ib):
    x = TX[lang]; u = ib.UI[lang]
    soc = ''.join(f'<a href="{h}" target="_blank" rel="noopener">{n}</a>' for n, h in ib.SOC)
    return (f'<footer><div class="kg-foot"><div><b class="kg-brand">Kalmykov <i>Group</i></b><p>{x["f_city"]}</p>'
            f'<a href="mailto:hola@kalmykovgroup.com">hola@kalmykovgroup.com</a></div>'
            f'<div><b>{x["f_partners"]}</b><a href="{SCH_DIR[lang]}">{x["f_schools"]}</a><a href="{LAW[lang]}">{x["f_lawyers"]}</a><a href="{MORT[lang]}">{x["f_mort"]}</a><a href="{INS[lang]}">{"Insurance" if lang == "en" else "Seguros"}</a></div>'
            f'<div><b>{x["f_read"]}</b><a href="/{lang}/{u["art"]}/">{x["f_guides"]}</a></div>'
            f'<div><b>{u["socials"]}</b>{soc}</div>'
            f'</div><div class="kg-legal"><span>© 2026 Kalmykov Group · {x["f_city"]}</span><span class="legal"><a href="/{lang}/legal.html">{u["legal"]}</a></span></div></footer>')


# 06.12.2026: платные гайды ES/EN — книжки как на русской главной (классы .ng* из kg.css)
GUIDES = {
  'es': dict(eye='Productos de Kalmykov Group', h='Nuestras guías', s='PDF al instante tras el pago. Tarjeta, Apple Pay o Google Pay',
             url='https://buy.stripe.com/dRmfZa8TmbYx6Rs09Y1wY02?utm_source=site&utm_medium=home_es',
             tag='PDF · 19 págs.', small='GUÍA · PDF', cover='Alquilar vivienda en España', title='Alquilar vivienda en España',
             d='Qué comprobar antes de pagar: propietario, contrato, fianza, estafas, entrada y salida. Leyes de diciembre de 2026, contactos y checklist',
             buy='Comprar →', alt='También en inglés', alt_url='https://buy.stripe.com/4gMdR24D6bYx3Fg7Cq1wY03?utm_source=site&utm_medium=home_es_en',
             live2=('ngb3', 'Fallas 2027', 'Guía de las Fallas 2027', 'Calendario día a día, mascletà, ruta de fallas, Nit del Foc y cremà, dónde dormir y cómo moverse. Con fotos reales', '4,95 € hasta 31/01', 'https://buy.stripe.com/fZu8wI4D6geNcbMg8W1wY04?utm_source=site&utm_medium=home_es&prefilled_promo_code=FALLAS2027', 'PDF · 16 págs.'),
             soon=[],  # 11.12.2026: «Próximamente» заменён на 5 настоящих гайдов для латиноамериканцев
             etsy=('ngb1', 'Nacionalidad en 2 años', 'La nacionalidad española en 2 años', 'Para latinoamericanos: requisitos, CCSE y DELE, documentos por país, tasa, solicitud online y plazos reales', '19 €', 'https://buy.stripe.com/aFa9AMfhK1jTejUbSG1wY0d?utm_source=site&utm_medium=home_es', 'PDF · 8 págs.', 'GUÍA · PDF', 'Comprar →'),
             etsy_more=[('ngb4', 'Examen CCSE 2027', 'Chuleta del examen CCSE 2027', 'Cómo es el examen, datos que más se repiten, plan de estudio de 14 días, fechas de 2027 e inscripción', '7 €', 'https://buy.stripe.com/7sY8wId9C0fPdfQf4S1wY0e?utm_source=site&utm_medium=home_es', 'PDF · 6 págs.', 'CHULETA', 'Comprar →'),
                    ('ngb1', 'Arraigo 2027', 'Arraigo 2027, los 5 caminos', 'Sociolaboral, social, socioformativo, familiar y segunda oportunidad. Requisitos, cifras de 2026 y documentos', '15 €', 'https://buy.stripe.com/6oUcMYb1u7IhfnY2i61wY0f?utm_source=site&utm_medium=home_es', 'PDF · 6 págs.', 'GUÍA · PDF', 'Comprar →'),
                    ('ngb2', 'Homologar título', 'Homologar tu título en España 2027', 'Homologación o equivalencia, documentos, apostilla, tasas, plazos y el nuevo real decreto de 2027', '12 €', 'https://buy.stripe.com/8x27sEfhK9Qp5No7Cq1wY0g?utm_source=site&utm_medium=home_es', 'PDF · 5 págs.', 'GUÍA · PDF', 'Comprar →'),
                    ('ngb3', 'Canje del carnet', 'Canje del carnet de conducir 2027', 'Países con convenio, plazo de 6 meses, cita en la DGT, documentos, exámenes y tasas', '9 €', 'https://buy.stripe.com/3cIcMY5Ha7Ihb7I3ma1wY0h?utm_source=site&utm_medium=home_es', 'PDF · 5 págs.', 'GUÍA · PDF', 'Comprar →'),
                    ('ngb2', 'Comprar vivienda 2027', 'Comprar vivienda en España 2027', 'Guía de 21 páginas y calculadora de gastos. Impuestos de las 17 comunidades, hipoteca y comprobaciones antes de las arras', '24,90 €', 'https://kalmykovgroup.etsy.com/listing/4636577752', 'PDF + Google Sheets · en Etsy', 'GUÍA + TABLA', 'Comprar en Etsy →'),
                    ('ngb1', 'Buscar piso', 'Tabla para buscar piso', 'Compara hasta 30 pisos por puntos, dinero para entrar, preguntas en la visita y documentos del inquilino', '5,90 €', 'https://kalmykovgroup.etsy.com/listing/4636579210', 'Google Sheets · en Etsy', 'TABLA', 'Comprar en Etsy →'),
                    ('ngb2', 'Pack alquilar o comprar', 'Pack Alquilar o Comprar Vivienda 2027', 'Guía de compra, calculadora de gastos, tabla para buscar piso y guía de alquiler en un solo pack, más barato que por separado', '29,90 €', 'https://kalmykovgroup.etsy.com/listing/4636714693', 'Pack · 4 archivos · en Etsy', 'PACK', 'Comprar en Etsy →'),
                    ('ngb1', 'Pack mudanza', 'Pack Mudanza a España 2027', 'Guía de alquiler, presupuesto familiar, checklist de mudanza y chuleta de trámites para tus primeros meses en España', '26,90 €', 'https://kalmykovgroup.etsy.com/listing/4635944270', 'Pack · en Etsy', 'PACK', 'Comprar en Etsy →'),
                    ('ngb1', 'Trámites en España', 'Chuleta de Trámites España 2027', 'NIE, TIE, empadronamiento y Seguridad Social en el orden correcto, con los documentos para cada cita', '6,90 €', 'https://kalmykovgroup.etsy.com/listing/4635941919', 'PDF · en Etsy', 'CHULETA', 'Comprar en Etsy →'),
                    ('ngb4', 'Checklist mudanza', 'Checklist de Mudanza a España 2027', 'Planificador imprimible para organizar la mudanza a España paso a paso, sin olvidar nada', '7,90 €', 'https://kalmykovgroup.etsy.com/listing/4635942282', 'PDF imprimible · en Etsy', 'CHECKLIST', 'Comprar en Etsy →'),
                    ('ngb4', 'Presupuesto familiar', 'Presupuesto Familiar 2027', 'Plantilla de Google Sheets para controlar ingresos y gastos de la familia mes a mes, con resumen anual', '6,90 €', 'https://kalmykovgroup.etsy.com/listing/4634077426', 'Google Sheets · en Etsy', 'TABLA', 'Comprar en Etsy →'),
                    ('ngb4', 'Tabla propietario', 'Tabla del Propietario 2027', 'Rentas, gastos, amortización e impuestos de hasta 5 viviendas, con las normas de alquiler de 2027 en una pestaña', '9,90 €', 'https://kalmykovgroup.etsy.com/listing/4637306548', 'Google Sheets · en Etsy', 'TABLA', 'Comprar en Etsy →'),
                    ('ngb3', 'Valencia 3 días', 'Guía Valencia en 3 días', 'Ruta hora a hora, dónde comer, transporte, Fallas 2027, presupuesto y planificador de viaje', '6,90 €', 'https://kalmykovgroup.etsy.com/listing/4637309379', 'PDF · en Etsy', 'GUÍA', 'Comprar en Etsy →')], more='Más guías',
             soon_t='Próximamente',
             etsy_s='En Etsy también el Checklist de Mudanza, la Chuleta de Trámites y el Pack Mudanza'),
  'en': dict(eye='Kalmykov Group products', h='Our guides', s='Instant PDF after payment. Card, Apple Pay or Google Pay',
             url='https://buy.stripe.com/4gMdR24D6bYx3Fg7Cq1wY03?utm_source=site&utm_medium=home_en',
             tag='PDF · 19 pages', small='GUIDE · PDF', cover='Renting a home in Spain', title='Renting a home in Spain',
             d='What to check before you pay: landlord, contract, deposit, scams, moving in and out. Law as of December 2026, contacts and checklist',
             buy='Buy now →', alt='Also in Spanish', alt_url='https://buy.stripe.com/dRmfZa8TmbYx6Rs09Y1wY02?utm_source=site&utm_medium=home_en_es',
             live2=('ngb3', 'Fallas 2027', 'Las Fallas 2027 guide', 'Day-by-day calendar, mascletà, falla route, Nit del Foc and cremà, where to stay and getting around. With real photos', '€4.95 until 31 Jan', 'https://buy.stripe.com/bJe9AMc5y6Ed5No8Gu1wY05?utm_source=site&utm_medium=home_en&prefilled_promo_code=FALLAS2027', 'PDF · 16 pages'),
             soon=[],
             etsy_more=[('ngb2', 'Buying a home 2027', 'Buying a Home in Spain 2027', '21-page guide and a cost calculator. Taxes for all 17 regions, mortgage and checks before the deposit', '€24.90', 'https://kalmykovgroup.etsy.com/listing/4636577037', 'PDF + Google Sheets · on Etsy', 'GUIDE + SHEET', 'Buy on Etsy →'),
                    ('ngb1', 'Apartment search', 'Apartment Search Tracker', 'Compare up to 30 flats by score, move-in money, viewing questions and tenant documents', '€5.90', 'https://kalmykovgroup.etsy.com/listing/4636578381', 'Google Sheets · on Etsy', 'GOOGLE SHEET', 'Buy on Etsy →'),
                    ('ngb2', 'Rent or buy', 'Rent or Buy in Spain Bundle 2027', 'Home buying guide, cost calculator, apartment search tracker and renting guide in one bundle, cheaper than buying them separately', '€29.90', 'https://kalmykovgroup.etsy.com/listing/4636714157', 'Bundle · 4 files · on Etsy', 'BUNDLE', 'Buy on Etsy →'),
                    ('ngb1', 'Moving abroad', 'Moving Abroad Bundle 2027', 'Relocation guide, expat budget spreadsheet and more in one bundle for your first months in Spain', '€26.90', 'https://kalmykovgroup.etsy.com/listing/4635943776', 'Bundle · on Etsy', 'BUNDLE', 'Buy on Etsy →'),
                    ('ngb1', 'Residency paperwork', 'Spain Residency Paperwork Guide 2027', 'NIE, TIE and padrón in the right order, with the documents to bring to each appointment', '€6.90', 'https://kalmykovgroup.etsy.com/listing/4635941435', 'PDF · on Etsy', 'CHEAT SHEET', 'Buy on Etsy →'),
                    ('ngb4', 'Moving checklist', 'Moving to Spain Checklist 2027', 'Printable planner to organise your move to Spain step by step, so nothing gets forgotten', '€7.90', 'https://buy.stripe.com/4gM8wI6Le4w51x86ym1wY0k?utm_source=site&utm_medium=home_en', 'PDF · 16 pages', 'CHECKLIST', 'Buy now →'),
                    ('ngb4', 'Expat budget', 'Expat Budget Spreadsheet 2027', 'Google Sheets template to track family income and spending month by month, with a yearly summary', '€6.90', 'https://kalmykovgroup.etsy.com/listing/4634068799', 'Google Sheets · on Etsy', 'GOOGLE SHEET', 'Buy on Etsy →'),
                    ('ngb4', 'Landlord sheet', 'Landlord Spreadsheet Spain 2027', 'Rent, costs, depreciation and tax for up to 5 flats, with the 2027 rental rules on one tab', '€9.90', 'https://kalmykovgroup.etsy.com/listing/4637305474', 'Google Sheets · on Etsy', 'GOOGLE SHEET', 'Buy on Etsy →'),
                    ('ngb1', 'Spanish for life', 'Spanish Cheat Sheet for Living in Spain', '100 phrases for the doctor, the bank, renting, school and the immigration office, with easy pronunciation', '€6.90', 'https://buy.stripe.com/fZu5kw2uY3s18ZA1e21wY0l?utm_source=site&utm_medium=home_en', 'PDF · 17 pages', 'CHEAT SHEET', 'Buy now →'),
                    ('ngb3', 'Valencia 3 days', 'Valencia in 3 Days Travel Guide', 'Hour by hour route, where to eat, getting around, Fallas 2027, budget and a trip planner', '€6.90', 'https://buy.stripe.com/5kQbIUc5yfaJb7IaOC1wY0m?utm_source=site&utm_medium=home_en', 'PDF · 15 pages', 'GUIDE', 'Buy now →')], more='More guides',
             soon_t='Coming soon',
             etsy=('ngb1', 'Moving from UK/US', 'Moving to Spain from the UK or USA', 'Visa routes, documents from home, tax, pensions, healthcare and driving, with a checklist for every step', '€9.90', 'https://kalmykovgroup.etsy.com/listing/4636346688', 'PDF · 16 pages · on Etsy', 'PLANNER · PDF', 'Buy on Etsy →'),
             etsy_s='Also on Etsy'),
}
ICON = {'ngb4': '<path d="M6 4h36v24H6zM6 12h36M6 20h36M18 4v24M30 4v24"/>', 'ngb2': '<path d="M4 28h40M8 28V15L24 4l16 11v13M18 28v-8h12v8M14 18h4M30 18h4"/>',
        'ngb3': '<path d="M24 3c4 6 8 9 8 15a8 8 0 0 1-16 0c0-4 3-6 4-10 2 3 4 4 4 7M10 28h28"/>',
        'ngb1': '<path d="M2 28h44M6 28V17h6v11M14 28V10l5-4 5 4v18M26 28V14h7v14M35 28V8h3V5h2v3h2v20"/>'}

def guides(lang):
    g = GUIDES[lang]
    def book(cls, small, cover):
        return (f'<div class="ngbk" aria-hidden="true"><div class="ngb {cls}"><small>{small}</small><b>{cover}</b><i class="ngl"></i>'
                f'<svg viewBox="0 0 48 30" aria-hidden="true">{ICON[cls]}</svg><em>Kalmykov Group</em></div></div>')
    main = (f'<a class="ngc" href="{g["url"]}" target="_blank" rel="noopener">{book("ngb2", g["small"], g["cover"])}'
            f'<div><span class="ngt">{g["tag"]}</span><h3>{g["title"]}</h3><p>{g["d"]}</p>'
            f'<div class="ngr"><span class="ngp">{"19 €" if lang == "es" else "€19"}</span><span class="ngk">{g["buy"]}</span></div></div></a>')
    c2, cv2, t2, d2, pr2, u2, tg2 = g['live2']
    main += (f'<a class="ngc" href="{u2}" target="_blank" rel="noopener">{book(c2, g["small"], cv2)}'
             f'<div><span class="ngt">{tg2}</span><h3>{t2}</h3><p>{d2}</p>'
             f'<div class="ngr"><span class="ngp">{pr2}</span><span class="ngk">{g["buy"]}</span></div></div></a>')
    # 09.12.2026: товары, которые продаются только на Etsy (Великобритания и США), и ссылка на магазин Etsy
    if g.get('etsy'):
        c3, cv3, t3, d3, pr3, u3, tg3, sm3, b3 = g['etsy']
        main += (f'<a class="ngc" href="{u3}" target="_blank" rel="noopener">{book(c3, sm3, cv3)}'
                 f'<div><span class="ngt">{tg3}</span><h3>{t3}</h3><p>{d3}</p>'
                 f'<div class="ngr"><span class="ngp">{pr3}</span><span class="ngk">{b3}</span></div></div></a>')
    soon = ''.join(f'<div class="ngc">{book(c, g["small"], cv)}<div><span class="ngt">{g["soon_t"]}</span><h3>{t}</h3><p>{d}</p>'
                   f'<div class="ngr"><span class="ngp">{pr}</span><span class="ngk soon">{g["soon_t"]}</span></div></div></div>' for c, cv, t, d, pr in g['soon'])
    # 10.12.2026: 3 карточки на виду, остальные в свёрнутом блоке (покупка жилья и таблица поиска — на Etsy)
    more = ''
    for c4, cv4, t4, d4, pr4, u4, tg4, sm4, b4 in g.get('etsy_more', []):
        more += (f'<a class="ngc" href="{u4}" target="_blank" rel="noopener">{book(c4, sm4, cv4)}'
                 f'<div><span class="ngt">{tg4}</span><h3>{t4}</h3><p>{d4}</p>'
                 f'<div class="ngr"><span class="ngp">{pr4}</span><span class="ngk">{b4}</span></div></div></a>')
    if more:
        n = more.count('class="ngc"')
        lbl = {'More guides': 'See more guides and planners', 'Más guías': 'Ver más guías y tablas'}.get(g["more"], g["more"])
        more = f'<details class="ngmore"><summary><span class="ngcnt">+{n}</span>{lbl}</summary><div class="ngw">{more}</div></details>'
    # 22.12.2026: бесплатное на EN/ES, как на русской главной. Бот отвечает только по-русски и по-украински, поэтому здесь сразу PDF со счётчиком
    fr = {'en': (('Checklist', '10 things to check before you sign', 'Free · PDF', 'Rental checklist: 10 things to check before you sign', 'Owner, deposit, notice, rent increases and inventory on one page', '/go/cheken?src=home_en', 'Download PDF'),
                 ('Calculator', 'Your electricity bill', 'Free · Online', 'Electricity bill calculator for Spain', 'Enter the figures from your bill and see what you are paying for', '/en/calculators/electricity-bill-spain/', 'Open calculator')),
          'es': (('Lista', '10 puntos antes de firmar', 'Gratis · PDF', 'Alquiler: 10 puntos que revisar antes de firmar el contrato', 'Propietario, fianza, preaviso, subidas e inventario en una página', '/go/chekes?src=home_es', 'Descargar PDF'),
                 ('Calculadora', 'Tu factura de la luz', 'Gratis · Online', 'Calculadora de la factura de la luz', 'Pon los datos de tu factura y mira qué estás pagando', '/es/calculadoras/factura-luz/', 'Abrir la calculadora'))}[lang]
    def fm(c, k):
        e, bt, tag, h, d, u, b = c; ex = ' target="_blank" rel="noopener"' if u.startswith('/go/') else ''
        return (f'<article class="fm fm-{k}"><div class="fm-st" aria-hidden="true"><div class="bk bk-{k}"><div class="bk-c"><span class="bk-e">{e}</span><i class="bk-r"></i><b class="bk-t">{bt}</b><span class="bk-ln"><i></i><i></i><i></i></span><span class="bk-f">Kalmykov Group</span></div></div></div>'
                f'<div class="fm-tx"><span class="fm-k">{tag}</span><h2>{h}</h2><p>{d}</p><a class="fm-b" href="{u}"{ex}><span>{b}</span></a></div></article>')
    free = f'<div class="fmcol fmrow">{fm(fr[0], "a")}{fm(fr[1], "z")}</div>'
    return (f'<div class="kg-block kg-own"><section class="ng" aria-labelledby="h-ng"><div class="kg-sh"><div><p class="kg-eye">{g["eye"]}</p>'
            f'<h2 id="h-ng">{g["h"]}</h2><p class="ngs">{g["s"]} · <a href="{g["alt_url"]}" target="_blank" rel="noopener">{g["alt"]}</a> · <a class="kg-etsy" href="https://kalmykovgroup.etsy.com" target="_blank" rel="noopener">{g["etsy_s"]}</a></p></div></div>'
            f'<div class="ngw">{main}{soon}</div>{more}</section>{free}</div>')

# 09.12.2026: блок «Покупки» на EN/ES главных (Евгений: «все, что подключается, — на сайт»). Только магазины с доставкой по Испании.
SHOP = {
 'en': ('Shopping', 'Shop in Spain for less', 'Electronics, clothes, gifts and home items. Online shops that work well in Spain',
        [('tehnika', '📱', 'Xiaomi, OPPO and Vivo gadgets', 'Including models not sold in Spain · Gshopper'),
         ('honor', '📱', 'HONOR phones and watches', 'Official shop in Spain · HONOR'),
         ('odezhda', '👗', "Affordable women's clothing", 'Delivered across Spain · Newchic'),
         ('alinovym', '🛍', 'AliExpress', 'First-order discount, Spanish warehouse'),
         ('amazon', '🛒', 'First flat in Spain', 'Our picks on Amazon.es'),
         ('nordpass', '🔑', 'All your passwords in one place', 'Bank, tax office, school · NordPass')],
        'Ad. Affiliate links, the price is the same for you'),
 'es': ('Compras', 'Compra más barato en España', 'Tecnología, ropa, regalos y cosas para casa. Tiendas online que funcionan bien en España',
        [('tehnika', '📱', 'Gadgets de Xiaomi, OPPO y Vivo', 'Incluso modelos que no se venden en España · Gshopper'),
         ('honor', '📱', 'Móviles y relojes HONOR', 'Tienda oficial en España · HONOR'),
         ('odezhda', '👗', 'Ropa de mujer a buen precio', 'Envío a toda España · Newchic'),
         ('alinovym', '🛍', 'AliExpress', 'Descuento en el primer pedido, almacén en España'),
         ('amazon', '🛒', 'Tu primer piso en España', 'Nuestra selección en Amazon.es'),
         ('nordpass', '🔑', 'Todas tus contraseñas en un sitio', 'Banco, Hacienda, colegio · NordPass')],
        'Publicidad. Enlaces de afiliado, para ti el precio es el mismo'),
}
def shop(lang):
    # 10.12.2026: весь список магазинов с фото, как на русской главной (tools/shop_build.py, SHOP_X)
    import shop_build
    return shop_build.intl_home_block(lang)

def shop_old(lang):
    eye, h, lead, cards, note = SHOP[lang]
    rows = ''.join(f'<a href="/go/{k}?src=home_{lang}" target="_blank" rel="sponsored noopener"><span class="fire" style="display:flex;align-items:center;justify-content:center;font-size:24px;background:#F3F5F9">{e}</span><span><b>{t}</b><br>{d}</span></a>\n' for k, e, t, d in cards)
    return (f'<section class="trip" aria-labelledby="h-shop" style="margin-top:16px"><div class="trip-h"><div><p class="kg-eye">{eye}</p><h2 id="h-shop">{h}</h2><p class="lead">{lead}</p></div></div>'
            f'<div class="promo">\n{rows}</div><p class="trip-n">{note}</p></section>')

def mark_trip(ru):
    """16.12.2026: после песочного редизайна на русской главной нет меток <!--trip-->.
    Находим раздел поездок <section class="v4trip"> по парным тегам и ставим метки сами."""
    if '<!--trip-->' in ru: return ru
    i = ru.find('<section class="v4trip"')
    if i < 0: return ru
    depth, pos = 0, i
    for m in re.finditer(r'<section\b|</section>', ru[i:]):
        depth += 1 if m.group(0) != '</section>' else -1
        if depth == 0:
            pos = i + m.end(); break
    return ru[:i] + '<!--trip-->' + ru[i:pos] + '<!--/trip-->' + ru[pos:]


INTL_SAND = ('<style id="intl-sand">/* 16.12.2026: блоки, которых нет на русской главной, — в тот же песочный стиль */'
  '.shk{background:#FBF8F2!important;border:1px solid #E4D9C6!important;color:#1E2A3A!important;box-shadow:none!important}'
  '.shk h2,.shk .shks,.shk .kg-sh p{color:#1E2A3A!important}.shk .shks{color:#4F5560!important}'
  'aside.lw{background:#fff!important;color:#1E2A3A!important;border:1px solid #E4D9C6!important;border-top:3px solid #D6B15C!important;box-shadow:0 1px 2px rgba(60,45,20,.04),0 10px 28px rgba(60,45,20,.08)!important}'
  'aside.lw *{text-shadow:none!important}aside.lw,aside.lw h2,aside.lw h3,aside.lw .lwfree{color:#1E2A3A!important}aside.lw p,aside.lw .lwfs,aside.lw .lwlg{color:#4F5560!important}'
  'aside.lw .lwk{background:#F3E7C8!important;color:#7A5C1E!important;border:0!important;box-shadow:none!important}'
  'aside.lw .lwhl{background:#FBF3DF!important;border:1px solid #E4D3A8!important}aside.lw .lwhl b{color:#8A6A1E!important}aside.lw .lwhl span{color:#4F5560!important;opacity:1!important}'
  'aside.lw .lwch span{background:#F6F2E9!important;border:1px solid #E4D9C6!important;color:#1E2A3A!important}aside.lw .lwtr{color:#1E2A3A!important}aside.lw a:not(.lwform):not([href*="wa.me"]){color:#1E2A3A!important;border-color:#E0D3BB!important}'
  'a.allsv{background:#EFE6D6!important;color:#1E2A3A!important;border:1px solid #E0D0B0!important}a.allsv *{color:#1E2A3A!important}a.allsv .arr{background:#D6B15C!important}'
  'a.trip-all{background:#EFE6D6!important;color:#1E2A3A!important;border:1px solid #E0D0B0!important;box-shadow:none!important}a.trip-all *{color:#1E2A3A!important}a.trip-all small{color:#5A5F68!important}'
  '.kg-legal,.kg-legal span,.kg-legal a{color:#5A5F68!important}'
  '.kg-reads p>a[href$="/guides/"],.kg-reads p>a[href$="/guias/"]{background:#D6B15C!important;color:#1E2A3A!important;border-color:#D6B15C!important}'
  '</style>')


def new_style(ru):
    """16.12.2026: песочно-золотой стиль RU (блоки <style id="v6|v8|v9">) — тот же на EN/ES."""
    return ''.join(m.group(0) for m in re.finditer(r'<style id="v\d+"[^>]*>.*?</style>|<style>/\*(?:v4 |13\.12\.2026 фото школ).*?</style>', ru, re.S)) + INTL_SAND


def page(lang, items, ib):
    """29.12.2026: главные EN/ES в новом дизайне собирает tools/glavnaya_intl.py (как RU и UA)."""
    import glavnaya_intl
    return glavnaya_intl.page(lang, items, ib), []


def page_old(lang, items, ib):   # прежний вид до 29.12.2026, нигде не вызывается
    x = TX[lang]; u = ib.UI[lang]
    # 29.12.2026: русская и украинская главные переехали на новый дизайн (glavnaya.css). EN/ES пока в прежнем виде,
    # поэтому поездки, стили и скрипты для них берём из снимка прежней русской главной, пока не сделаем EN/ES в новом дизайне
    snap = Path(__file__).resolve().parent / 'home_intl_src.html'
    ru = mark_trip((snap if snap.exists() else SITE / 'index.html').read_text(encoding='utf-8'))
    alts = {'ru': '/', 'ua': '/ua', 'en': '/en/', 'es': '/es/'}
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "Kalmykov Group", "url": ib.BASE + f'/{lang}/', "inLanguage": lang}
    links = re.findall(r'<link rel="(?:preconnect|stylesheet)"[^>]*>', ru[:ru.index('</head>')])
    title = u['title'].split(' — ')[0] + ' — ' + ('Spanish schools, lawyers, mortgage and travel in Spain' if lang == 'en' else 'escuelas de español, abogados, hipoteca y viajes en España')
    desc = x['hero_d']
    head = (f'<!doctype html>\n<html lang="{lang}">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            f'<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}">\n'
            f'<link rel="canonical" href="{ib.BASE}/{lang}/">\n{ib.hreflang(alts)}\n'
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">'
            f'<meta property="og:type" content="website"><meta property="og:locale" content="{u["og"]}">'
            f'<meta property="og:url" content="{ib.BASE}/{lang}/"><meta property="og:image" content="{ib.BASE}/og-{lang}.jpg">'
            '<meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
            + ''.join(links) + new_style(ru) + f'\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n</head>\n')
    nav = ''.join(f'<a href="{h}">{t}</a>' for h, t in x['nav'])
    top = (f'<header class="kg-top"><a class="kg-logo" href="/{lang}/"><img src="/favicon.svg" alt="" width="30" height="30"><span>Kalmykov <i>Group</i></span></a>'
           f'<nav class="kg-nav" aria-label="Sections">{nav}</nav>{ib.langsw(lang, alts)}</header>')
    # 16.12.2026: первый экран как на русской — песочный, без фото (решение Евгения: весь сайт в песочно-золотом стиле)
    hero = ('<style>.ihero{margin:18px 0 0;padding:38px 42px;border-radius:24px;background:linear-gradient(150deg,#FBF6EC 0%,#EFE6D6 100%);border:1px solid #E4D9C6;box-shadow:0 1px 2px rgba(60,45,20,.04),0 10px 28px rgba(60,45,20,.07)}'
            '.ihero .kg-hero-k{margin:0 0 10px;font:800 12.5px/1.2 var(--font,Manrope,sans-serif);letter-spacing:.16em;text-transform:uppercase;color:#9A7A33}'
            '.ihero .kg-hero-t{margin:0 0 12px;font-size:clamp(28px,3.6vw,44px);line-height:1.12;font-weight:800;color:#1E2A3A;letter-spacing:-.02em;max-width:22ch}'
            '.ihero .kg-hero-d{margin:0 0 22px;font-size:18px;line-height:1.55;color:#4F5560;max-width:60ch}'
            '.ihero .kg-hero-b{display:flex;gap:12px;flex-wrap:wrap}.ihero .kg-btn{position:static}'
            '.ihero .kg-ghost{background:#fff!important;color:#1E2A3A!important;border:1px solid #D9C9A6!important}'
            '@media(max-width:640px){.ihero{padding:24px 18px;border-radius:18px}.ihero .kg-hero-d{font-size:16px}}</style>'
            f'<div><section class="ihero"><p class="kg-hero-k">Kalmykov Group</p>'
            f'<p class="kg-hero-t">{x["hero_t"]}</p><p class="kg-hero-d">{x["hero_d"]}</p><div class="kg-hero-b">'
            f'<a class="kg-btn kg-gold" href="#h-shk">{x["b1"]}</a><a class="kg-btn kg-ghost kg-btn-2" href="#h-pz">{x["b2"]}</a></div></section>'
            f'<div class="profile" style="grid-template-columns:auto minmax(0,1fr)"><img class="avatar" src="/photo.jpeg" alt="{u["name"]}"><div class="who"><h1>{u["name"]}</h1>'
            f'<p class="path"><b class="brand">Kalmykov Group</b> · {x["tag"]}</p><p class="subs">{x["subs"]}</p></div></div></div>')
    tb, miss = trip(lang, ru, ib)
    after = re.match(r'\s*<script>.*?</script>', ru[ru.index('<!--/trip-->') + len('<!--/trip-->'):], re.S)
    if after:
        tb += after.group(0).replace("'Скопировано'", "'" + ('Copied' if lang == 'en' else 'Copiado') + "'")
    mp, miss2 = mapdown(lang, ru)
    # общий скрипт главной: вкладки «Поездок», счётчик подписчиков, плавное появление блоков
    js = [m.group(0) for m in re.finditer(r'<script>\(function\(\)\{\nvar h=document\.getElementById\(\'hub\'\).*?</script>', ru, re.S)]
    js = js[0].replace("'ru-RU'", f"'{x['loc']}'") if js else ''
    flf = [m.group(0) for m in re.finditer(r"<script>\(function\(\)\{var f=document\.getElementById\('flf'\).*?</script>", ru, re.S)]
    flf = flf[0].replace('locale=ru', f'locale={lang}').replace('marker=809770.form', f'marker=809770.{lang}form') if flf else ''
    fest = [m.group(0) for m in re.finditer(r'<script>\s*\(function\(\)\{\s*/\* праздники v2.*?</script>', ru, re.S)]
    if fest:
        fest = re.sub(r'var T=\{.*?\};', 'var T=' + json.dumps(FEST[lang], ensure_ascii=False) + ';', fest[0], count=1, flags=re.S)
        fest = fest.replace("'prazdniki/", "'/prazdniki/").replace('/* праздники v2: сам включается по дате. Проверка: ?fest=ny / hw / fl / ea */', '')
        fest = fest.replace("document.body.classList.add('fest2-on');", "document.body.classList.add('fest2-on');if(f==='ny'){var s=document.createElement('script');s.src='/prazdniki/ny.js?v=5';document.body.appendChild(s)}")
    else:
        fest = ''
    body = ('<body class="v-c">\n<div class="wrap">\n' + top + hero
            + guides(lang) + schools(lang) + specialists(lang, ib) + tb + shop(lang)
            + reads(lang, items, ib) + mp + footer(lang, ib) + '\n</div>\n'
            + '<script src="/kg-event.js?v=4" defer></script>' + js + flf + fest + '\n</body></html>\n')
    return head + body, miss + miss2

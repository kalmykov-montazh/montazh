#!/usr/bin/env python3
"""Главные /en/ и /es/ в дизайне 29.12.2026 (как RU и UA): тот же верх, стили sait/glavnaya.css, программа из sait/index.html.
Состав свой: юристы, магазины (главный блок, рисунок GPT), поездки, 3 школы, ипотека, страховка, BBVA, гайды, статьи.
Чего здесь нет по решению Евгения: Дубай, растаможка, жильё, управление, перевод денег, разбор договора, соцсети — только внизу.
page(lang, items) зовёт tools/intl_home.py. shops(lang) — блок магазинов для любого языка (ru, ua, en, es)."""
import re, json, html, sys
from pathlib import Path
SITE = Path(__file__).resolve().parent.parent / 'sait'
sys.path.insert(0, str(Path(__file__).resolve().parent))
esc = lambda s: html.escape(s, quote=True)
WA = 'https://wa.me/34624916605'
TP = 'https://kalmykovgroup.com/go/tp/'

V_KONEC = {'tehnika'}   # 30.12.2026: платят меньше всех в разделе, показываем последними (Gshopper 2 %)
# разделы магазинов: ключ, фото, разделы из shop_build.SHOP, дополнительные ключи
RAZ = [('tech', ['Техника'], ['alitech', 'audible', 'nordpass']), ('home', ['Для дома'], ['alidom', 'talkual']), ('clothes', ['Одежда', 'Спорт'], []),
       ('beauty', ['Красота'], []), ('pets', ['Питомцы'], []), ('gifts', ['Подарки', 'Еда'], [])]
SH = {
 'ru': dict(h='Покупки в Испании дешевле', all='Все %s', dir='/pokupki/?src=main', src='home', kit='/polezno/chto-derzhat-doma-na-sluchay-otklyucheniya-sveta',
            m=[('AliExpress', 'До <strong>−70%</strong> на первый заказ', 'Забрать скидку'), ('Amazon Испании', 'Скидки дня', 'Смотреть скидки'), ('Если отключат свет', 'Зарядные станции и радио', 'Выбрать')],
            r=['Техника', 'Для дома', 'Одежда', 'Красота', 'Питомцы', 'Подарки'], note='Реклама, партнёрские ссылки. Для вас цена как на сайте магазина'),
 'en': dict(h='Shop in Spain for less', all='All %d shops', dir='/en/shopping/?src=main', src='home_en', kit='/en/guides/power-outage-emergency-kit-spain',
            m=[('AliExpress', 'Up to <strong>−70%</strong> on your first order', 'Get the discount'), ('Amazon Spain', 'Deals of the day', 'See deals'), ('Power cut kit', 'Power stations and radios', 'Choose')],
            r=['Tech', 'For home', 'Clothes', 'Beauty', 'Pets', 'Gifts'], note='Ad. Affiliate links, you pay the same price as on the shop’s website'),
 'es': dict(h='Compra más barato en España', all='Las %d tiendas', dir='/es/compras/?src=main', src='home_es', kit='/es/guias/kit-apagon-que-tener-en-casa',
            m=[('AliExpress', 'Hasta <strong>−70 %</strong> en tu primer pedido', 'Quiero el descuento'), ('Amazon España', 'Ofertas del día', 'Ver ofertas'), ('Kit para apagones', 'Estaciones de energía y radios', 'Elegir')],
            r=['Tecnología', 'Para casa', 'Ropa', 'Belleza', 'Mascotas', 'Regalos'], note='Publicidad. Enlaces de afiliado, pagas lo mismo que en la web de la tienda'),
}

T = {
 'en': dict(name='Ievgen Kalmykov', title='Kalmykov Group: lawyers, shops, travel and Spanish schools in Spain',
  desc='Everything for life in Spain on one site: a free first consultation with a lawyer, %d online shops, hotels and flights, Spanish schools in Valencia, mortgage and insurance',
  nav=[('vnzh', 'Lawyers'), ('shops', 'Shops'), ('poezdki', 'Travel'), ('shkoly', 'Spanish schools'), ('dengi', 'Mortgage and insurance'), ('gaidy', 'Guides'), ('novosti', 'News')],
  wa='Message us on WhatsApp', menu='Menu', h1='Everything for life in Spain on one site', by='By Ievgen Kalmykov, living in Valencia', ph='What do you need?', find='Search', sl='Find a service',
  qk=['buying a home', 'hotel', 'mortgage', 'Spanish courses'], big=('Lawyers', 'First consultation is free', 'Find out more →'),
  tiles=[('p-shop', 'Shops', '%d online shops', '#shops', 'gl-p-shops'), ('p-nomer-oranzh', 'Hotels', 'our own search', '#hub', 'gl-p-oteli'), ('p-poezdki', 'Travel', 'flights, cars, eSIM', '#poezdki', 'gl-p-poezdki'), ('p-shk3', 'Spanish', 'courses and visa', '#shkoly', 'gl-p-shkoly'),
         ('p-ipoteka', 'Mortgage', 'free assessment', '#dengi', 'gl-p-ipoteka'), ('p-vrach', 'Insurance', 'home and health', '#dengi', 'gl-p-strah'), ('p-bank', 'BBVA account', 'up to €450', '#dengi', 'gl-p-bbva'), ('g', 'Guides', 'some are free', '#gaidy', 'gl-p-gaidy')],
  law=('Buying a home, moving or paying tax in Spain?', 'The first consultation with a lawyer is free.', 'The team: 10 years in Spain, 35+ lawyers and tax advisers, 4,000+ cases. They speak English', 'Message the lawyers on WhatsApp →'),
  f1=('Your situation', [('Уже живёт в Испании', 'I live in Spain'), ('Собирается переехать в Испанию', 'I am planning to move'), ('Есть жильё в Испании, живёт в другой стране', 'I own a home there'), ('Другая ситуация', 'Something else')]),
  f2=('Do you work?', [('', 'Choose'), ('Трудовой контракт', 'Employed'), ('Autónomo', 'Self-employed'), ('Удалённо на иностранную компанию', 'Remotely, for a foreign company'), ('Пенсионер', 'Retired'), ('Пока не работаю', 'Not working')]),
  f3=('What do you need?', [('Покупка жилья', 'Buying a home'), ('ВНЖ и модификация защиты|виза или ВНЖ', 'Visa or residency'), ('Аутономо и налоги', 'Taxes, self-employment'), ('Открыть компанию', 'Setting up a company'), ('Наследство', 'Inheritance'), ('Другое', 'Something else')]),
  next='Continue →', fn='First and last name', fnp='What should we call you', ft='Phone', fh='Where should they reply?', fg='Telegram username', fgp='@username', send='Send request →', back='← Back',
  ok='I agree that my contact details are passed to the partner law firm so they can reply to my request', done='Request sent ✅ The lawyer will contact you as soon as they see it',
  sch=('Spanish courses and student visa', 'Compare the three schools →', '/en/schools/', 'Send a request →', [('shk1', 'All-inclusive', 'Españolé International House', 'Courses from age 16, school accommodation, summer camp', 'espanole'), ('shk2', 'Student visa', 'AIP Language Institute', 'One-year course for a student visa and DELE preparation', 'aip'), ('shk3', 'For residents', 'Euroace', 'Conversational Spanish and private lessons, evenings too', 'euroace')]),
  den='Mortgage, insurance and bank', mo=('Free assessment', 'Mortgage in Spain', 'For residents and non-residents. Compares offers from several banks and stays with you all the way to the notary', 'Send a request', '/en/mortgage/?src=main'),
  ins=('In 6 languages', 'Insurance in Spain', 'Home, rented property and unpaid rent, health for residency, life', 'Send a request', '/en/insurance/?src=main'),
  bb=('BBVA account', 'up to €450', 'bonus for new customers', '€50 for card purchases and up to €400 for a salary or pension from €800', 'Code:', 'Copy'),
  tr=('Travel', 'Hotels, flights and car hire worldwide', 'All travel services', '/en/travel/?src=main'), sf=('City', 'Valencia', 'Check-in', 'Check-out', 'Guests', 'Find a stay'),
  g=['1 guest, 1 room', '2 guests, 1 room', '3 guests, 1 room', '4 guests, 1 room', '4 guests, 2 rooms', '5 guests, 2 rooms', '6 guests, 2 rooms', '6 guests, 3 rooms'], ci=['Valencia', 'Alicante', 'Madrid', 'Barcelona', 'Malaga', 'Seville', 'Benidorm', 'Torrevieja'],
  ot=('per night', 'Casual Socarrat, Valencia', '30 January – 1 February 2027', 'Room for two, breakfast included', 'With us', 'Booking', 'Booking with Genius', 'Find your hotel', 'Prices checked on 28 December 2026, rounded to the euro', '€{}'),
  q=[('Flights', 'Our search', 'Aviasales'), ('Car hire', 'DiscoverCars, free cancellation'), ('Airport transfers', 'A driver meets you with a name sign'), ('eSIM and insurance', 'eSIM', 'travel cover')], and_='and',
  nu='Hotels are booked by Nuitée Travel Limited (Ireland), which handles payment and 24/7 support. Ad, affiliate links',
  gd=('Guides and checklists', '%d more guides and planners →', 'Free'), nw=('News from Spain', 'All →', 'Guides', '/en/guides/'),
  me='I live in Valencia and explain news from Spain in plain words every day. I founded Kalmykov Group, which brings together trusted services for moving, living and travelling in Spain', so='Social media, in Russian',
  fq=('Questions', [('What happens after I send a request?', 'It goes straight to the specialist you need. They will write or call you wherever it suits you best'), ('Are you a lawyer?', 'No. Partner lawyers handle the paperwork, and the first consultation with them is free'), ('Do the shops deliver across Spain?', 'Yes, we only list online shops that work well in Spain. You pay on the shop’s own website')]),
  ad=('Want to advertise on this site?', 'If you run a service, a shop or a business in Spain, I will feature you on the site. You only pay for results', 'Let’s talk →'),
  ft_=('Valencia, Spain', 'Legal notice and privacy', '/en/legal.html'), bar=('Free lawyer consultation', 'Shops'), up='Back to top', close='Close', buy='Buy',
  aria=('Sections', 'Language', 'City of Arts and Sciences in Valencia', 'Sea view from a terrace', 'Room at Casual Socarrat hotel')),
 'es': dict(name='Evgenio Kalmykov', title='Kalmykov Group: abogados, tiendas, viajes y escuelas de español en España',
  desc='Todo para vivir en España en una sola web: primera consulta gratis con un abogado, %d tiendas online, hoteles y vuelos, escuelas de español en Valencia, hipoteca y seguros',
  nav=[('vnzh', 'Abogados'), ('shops', 'Tiendas'), ('poezdki', 'Viajes'), ('shkoly', 'Escuelas de español'), ('dengi', 'Hipoteca y seguros'), ('gaidy', 'Guías'), ('novosti', 'Noticias')],
  wa='Escríbenos por WhatsApp', menu='Menú', h1='Todo para vivir en España en una sola web', by='Por Evgenio Kalmykov, desde Valencia', ph='¿Qué necesitas?', find='Buscar', sl='Buscar un servicio',
  qk=['arraigo', 'nacionalidad', 'hotel', 'hipoteca'], big=('Abogados', 'La primera consulta es gratis', 'Ver mis opciones →'),
  tiles=[('p-shop', 'Tiendas', '%d tiendas online', '#shops', 'gl-p-shops'), ('p-nomer-oranzh', 'Hoteles', 'nuestro buscador', '#hub', 'gl-p-oteli'), ('p-poezdki', 'Viajes', 'vuelos, coches, eSIM', '#poezdki', 'gl-p-poezdki'), ('p-shk3', 'Español', 'cursos, DELE y visado', '#shkoly', 'gl-p-shkoly'),
         ('p-ipoteka', 'Hipoteca', 'estudio gratis', '#dengi', 'gl-p-ipoteka'), ('p-vrach', 'Seguros', 'hogar y salud', '#dengi', 'gl-p-strah'), ('p-bank', 'Cuenta BBVA', 'hasta 450 €', '#dengi', 'gl-p-bbva'), ('g', 'Guías', 'algunas gratis', '#gaidy', 'gl-p-gaidy')],
  law=('¿Residencia, arraigo o nacionalidad española?', 'La primera consulta con un abogado es gratis.', 'El equipo: 10 años en España, más de 35 abogados y asesores fiscales, más de 4000 casos', 'Escribir a los abogados por WhatsApp →'),
  f1=('¿Cuál es tu situación?', [('Есть ВНЖ в Испании', 'Tengo residencia'), ('Пока без документов в Испании', 'Estoy en España sin papeles'), ('Учебная виза или студенческий ВНЖ', 'Tengo visado de estudiante'), ('Ещё не в Испании', 'Aún no estoy en España'), ('Гражданин Испании или ЕС', 'Soy español o de la UE')]),
  f2=('¿Trabajas?', [('', 'Elige'), ('Трудовой контракт', 'Con contrato'), ('Autónomo', 'Soy autónomo'), ('Пока не работаю', 'De momento no'), ('Другое', 'Otra situación')]),
  f3=('¿Qué necesitas?', [('ВНЖ и модификация защиты|ВНЖ или арраиго', 'Residencia o arraigo'), ('ВНЖ и модификация защиты|гражданство', 'Nacionalidad española'), ('ВНЖ и модификация защиты|продление', 'Renovar la residencia'), ('Аутономо и налоги', 'Autónomo e impuestos'), ('Покупка жилья', 'Comprar vivienda'), ('Другое', 'Otra consulta')]),
  next='Continuar →', fn='Nombre y apellidos', fnp='¿Cómo te llamas?', ft='Teléfono', fh='¿Dónde prefieres la respuesta?', fg='Usuario de Telegram', fgp='@usuario', send='Enviar solicitud →', back='← Volver',
  ok='Acepto que mis datos de contacto se pasen al despacho de abogados colaborador para responder a mi solicitud', done='Solicitud enviada ✅ El abogado te contactará en cuanto la vea',
  sch=('Cursos de español, DELE y visado', 'Comparar las tres escuelas →', '/es/escuelas/', 'Enviar solicitud →', [('shk1', 'DELE y campamentos', 'Españolé International House', 'Cursos desde 16 años, alojamiento, campamento de verano', 'espanole'), ('shk2', 'Visado de estudiante', 'AIP Language Institute', 'Curso anual para el visado de estudiante y preparación del DELE', 'aip'), ('shk3', 'Para residentes', 'Euroace', 'Español conversacional y clases particulares, también por la tarde', 'euroace')]),
  den='Hipoteca, seguros y banco', mo=('Estudio gratis', 'Hipoteca en España', 'Para residentes y no residentes. Compara ofertas de varios bancos y te acompaña hasta el notario', 'Enviar solicitud', '/es/hipoteca/?src=main'),
  ins=('En 6 idiomas', 'Seguros en España', 'Hogar, vivienda en alquiler e impago, salud para la residencia, vida', 'Enviar solicitud', '/es/seguros/?src=main'),
  bb=('Cuenta BBVA', 'hasta 450 €', 'para nuevos clientes', '50 € por compras con tarjeta y hasta 400 € por una nómina o pensión desde 800 €', 'Código:', 'Copiar'),
  tr=('Viajes', 'Hoteles, vuelos y alquiler de coches en todo el mundo', 'Todos los servicios de viaje', '/es/viajes/?src=main'), sf=('Ciudad', 'Valencia', 'Entrada', 'Salida', 'Huéspedes', 'Buscar'),
  g=['1 huésped, 1 habitación', '2 huéspedes, 1 habitación', '3 huéspedes, 1 habitación', '4 huéspedes, 1 habitación', '4 huéspedes, 2 habitaciones', '5 huéspedes, 2 habitaciones', '6 huéspedes, 2 habitaciones', '6 huéspedes, 3 habitaciones'], ci=['Valencia', 'Alicante', 'Madrid', 'Barcelona', 'Málaga', 'Sevilla', 'Benidorm', 'Torrevieja'],
  ot=('por noche', 'Casual Socarrat, Valencia', '30 de enero – 1 de febrero de 2027', 'Habitación para dos, desayuno incluido', 'Con nosotros', 'Booking', 'Booking con Genius', 'Buscar mi hotel', 'Precios comprobados el 28 de diciembre de 2026, redondeados al euro', '{} €'),
  q=[('Vuelos', 'Nuestro buscador', 'Aviasales'), ('Alquiler de coches', 'DiscoverCars, cancelación gratis'), ('Traslados', 'El conductor te espera con un cartel'), ('eSIM y seguro', 'eSIM', 'seguro de viaje')], and_='y',
  nu='Las reservas de hotel las gestiona Nuitée Travel Limited (Irlanda), que se encarga del pago y de la atención 24/7. Publicidad, enlaces de afiliado',
  gd=('Guías y listas', '%d guías y tablas más →', 'Gratis'), nw=('Noticias de España', 'Todas →', 'Guías', '/es/guias/'),
  me='Vivo en Valencia y cada día explico las noticias de España con palabras sencillas. Fundé Kalmykov Group, que reúne servicios de confianza para mudarse, vivir y viajar por España', so='Redes sociales, en ruso',
  fq=('Preguntas frecuentes', [('¿Qué pasa después de enviar la solicitud?', 'Llega directamente al especialista que necesitas. Te escribirá o te llamará donde te resulte más cómodo'), ('¿Eres abogado?', 'No. De los trámites se encargan los abogados colaboradores, y la primera consulta con ellos es gratis'), ('¿Las tiendas envían a toda España?', 'Sí, solo incluimos tiendas online que funcionan bien en España. Pagas en la web de la propia tienda')]),
  ad=('¿Quieres anunciarte en esta web?', 'Si tienes un servicio, una tienda o un negocio en España, hablaré de ti en la web. Solo pagas por resultados', 'Hablemos →'),
  ft_=('Valencia, España', 'Aviso legal y privacidad', '/es/legal.html'), bar=('Consulta con abogado', 'Tiendas'), up='Volver arriba', close='Cerrar', buy='Comprar',
  aria=('Secciones', 'Idioma', 'Ciudad de las Artes y las Ciencias de Valencia', 'Vista al mar desde una terraza', 'Habitación del hotel Casual Socarrat')),
}

# подписи внутри программы (sait/index.html): русская строка → перевод
JSX = {
 'en': {'Закрыть': 'Close', 'Меню': 'Menu', 'Такого пока нет. Посмотрите ': 'Nothing yet. Have a look at ', 'все услуги': 'our shops', 'Скопировано': 'Copied', 'Копировать': 'Copy', 'Укажите имя и фамилию': 'Please enter your name',
        'Проверьте номер телефона, лучше с кодом страны': 'Please check your phone number and include the country code', 'Укажите ник в Telegram': 'Please enter your Telegram username', 'Поставьте галочку согласия': 'Please tick the consent box', 'Отправляем…': 'Sending…',
        'Передать заявку →': 'Send request →', 'Не отправилось. Попробуйте ещё раз или напишите в WhatsApp': 'It did not go through. Please try again or message us on WhatsApp',
        r'Здравствуйте! Пишу с сайта.\nМоя ситуация: ': r'Hello! I am writing from your website.\nMy situation: ', r'Реклама.\nЧто рекламируете: \nГде хотите (сайт, YouTube, Instagram, Telegram): ': r'Hello! I would like to advertise on your website.\nMy business: '},
 'es': {'Закрыть': 'Cerrar', 'Меню': 'Menú', 'Такого пока нет. Посмотрите ': 'Todavía no lo tenemos. Mira ', 'все услуги': 'nuestras tiendas', 'Скопировано': 'Copiado', 'Копировать': 'Copiar', 'Укажите имя и фамилию': 'Escribe tu nombre',
        'Проверьте номер телефона, лучше с кодом страны': 'Revisa el teléfono e incluye el prefijo del país', 'Укажите ник в Telegram': 'Escribe tu usuario de Telegram', 'Поставьте галочку согласия': 'Marca la casilla de consentimiento', 'Отправляем…': 'Enviando…',
        'Передать заявку →': 'Enviar solicitud →', 'Не отправилось. Попробуйте ещё раз или напишите в WhatsApp': 'No se ha enviado. Inténtalo otra vez o escríbenos por WhatsApp',
        r'Здравствуйте! Пишу с сайта.\nМоя ситуация: ': r'¡Hola! Escribo desde vuestra web.\nMi situación: ', r'Реклама.\nЧто рекламируете: \nГде хотите (сайт, YouTube, Instagram, Telegram): ': r'¡Hola! Me gustaría anunciarme en vuestra web.\nMi negocio: '},
}
# поиск вверху: название, подпись, куда, слова
POISK = {
 'en': [('Lawyers', 'First consultation is free', '#vnzh', 'lawyer legal visa residency nie tie tax taxes buying home property house inheritance company nomad beckham autonomo citizenship'),
        ('Shops', 'Tech, clothes, home, gifts', '#shops', 'shop shops shopping amazon aliexpress clothes tech phone gifts pets beauty perfume furniture radio power blackout discount'),
        ('Hotels', 'Our own search', '#hub', 'hotel hotels stay apartment room booking accommodation'),
        ('Flights, cars and transfers', 'For your dates', '#poezdki', 'flight flights plane car hire transfer taxi esim internet train ferry travel'),
        ('Spanish courses', 'DELE, student visa, summer camp', '#shkoly', 'spanish course courses school language dele student visa camp learn'),
        ('Mortgage in Spain', 'Free assessment', '#dengi', 'mortgage bank loan buying home'), ('Insurance', 'Home, health, unpaid rent', '#dengi', 'insurance health home life policy'),
        ('BBVA account', 'Bonus up to €450', '#dengi', 'bank account bbva bonus card'), ('Guides and checklists', 'Some are free', '#gaidy', 'guide checklist renting rent moving fallas electricity bill calculator budget')],
 'es': [('Abogados', 'La primera consulta es gratis', '#vnzh', 'abogado abogados residencia arraigo nacionalidad papeles nie tie renovar visado impuestos autónomo autonomo herencia empresa renta'),
        ('Tiendas', 'Tecnología, ropa, casa, regalos', '#shops', 'tienda tiendas comprar compras amazon aliexpress ropa móvil movil tecnología regalos mascotas belleza perfume radio apagón apagon descuento'),
        ('Hoteles', 'Nuestro buscador', '#hub', 'hotel hoteles alojamiento apartamento habitación habitacion booking'),
        ('Vuelos, coches y traslados', 'Para tus fechas', '#poezdki', 'vuelo vuelos avión avion coche alquiler traslado taxi esim internet tren ferry viaje'),
        ('Cursos de español', 'DELE, visado, campamento', '#shkoly', 'español espanol curso cursos escuela idioma dele estudiante campamento clases'),
        ('Hipoteca en España', 'Estudio gratis', '#dengi', 'hipoteca banco préstamo prestamo vivienda comprar casa piso'), ('Seguros', 'Hogar, salud, impago', '#dengi', 'seguro seguros salud hogar vida póliza'),
        ('Cuenta BBVA', 'Hasta 450 € de bonificación', '#dengi', 'cuenta banco bbva tarjeta nómina nomina'), ('Guías y listas', 'Algunas son gratis', '#gaidy', 'guía guia lista alquiler alquilar fallas luz factura calculadora presupuesto homologar carnet ccse')],
}


GOD = {'en': ('/en/year-in-spain/', 'What a year of study costs →'), 'es': ('/es/un-ano-en-espana/', 'Cuánto cuesta un año →')}   # 01.01.2027: страница «Год в Испании» (tools/god_build.py)

def img(n, w, h, alt='', lazy=True): return f'<img src="/img/g/{n}.webp" alt="{esc(alt)}" width="{w}" height="{h}"' + (' loading="lazy"' if lazy else '') + '>'
def pano(n, alt, lazy=True, c=''): return f'<picture><source media="(max-width:700px)" srcset="/img/g/{n}-t.webp"><img src="/img/g/{n}.webp" alt="{esc(alt)}" width="2400" height="773"' + (' loading="lazy"' if lazy else ' fetchpriority="high"') + (f' class="{c}"' if c else '') + '></picture>'
def card(ph, k, t, p, cta, href, dk, c=''): return f'<a class="c{" " + c if c else ""}" href="{href}" data-k="{dk}">{img(ph, 800, 543)}<span class="cx">{f"<i>{k}</i>" if k else ""}<b>{t}</b><small>{p}</small><em>{cta}</em></span></a>'


def shops(lang):
    import shop_build as sb
    x = SH[lang]; n = len(sb.SHOP); E = 0 if lang == 'en' else 3
    row = {s[0]: s for s in sb.SHOP}
    def tx(k):
        s = row[k]
        return (s[2], s[3]) if lang == 'ru' else sb.SHOP_X[k][E + 1:E + 3]
    go = lambda k: f'/go/{k}?src={x["src"]}'
    m = ''.join(f'<a class="mg" href="{h}"{e} data-k="gl-m-{d}">{img(ph, 716, 442)}<span class="cx"><b>{t}</b><small>{p}</small><em>{b}</em></span></a>'
                for ph, h, e, d, (t, p, b) in zip(('m-ali', 'm-amz', 'm-svet'), (go('alinovym'), go('amazonofertas'), x['kit']), (' target="_blank" rel="sponsored noopener"',) * 2 + ('',), ('ali', 'amz', 'svet'), x['m']))
    r = ''.join(f'<button type="button" data-raz="{k}" data-k="gl-m-{k}" aria-expanded="false">{img("r-" + k, 260, 146)}<b>{t}</b></button>' for (k, _, _), t in zip(RAZ, x['r']))
    spis = ''
    for k, secs, extra in RAZ:
        for key in sorted([s[0] for s in sb.SHOP if s[1] in secs] + extra, key=lambda z: z in V_KONEC):
            t, p = tx(key)
            spis += f'<a href="{go(key)}" data-raz="{k}" target="_blank" rel="sponsored noopener" hidden><b>{esc(t)}</b><small>{esc(p)}</small></a>'
    return (f'<!--magaziny--><section class="shp band" id="shops"><div class="h"><h2 id="h-shop">{x["h"]}</h2><a href="{x["dir"]}" data-k="gl-pokupki">{x["all"] % (sb.mag(n) if lang == "ru" else n)} →</a></div>'
            f'<div class="mgs">{m}</div><div class="rzs">{r}</div><div class="rzl" hidden>{spis}</div><p class="fn">{x["note"]}</p></section>'
            '<script>(function(){var s=document.getElementById("shops"),l=s.querySelector(".rzl"),cur="";s.querySelectorAll(".rzs button").forEach(function(b){b.onclick=function(){var k=b.dataset.raz;cur=cur===k?"":k;s.querySelectorAll(".rzs button").forEach(function(x){var o=x.dataset.raz===cur;x.classList.toggle("on",o);x.setAttribute("aria-expanded",o)});l.hidden=!cur;l.querySelectorAll("a").forEach(function(a){a.hidden=a.dataset.raz!==cur})}})})()</script><!--/magaziny-->')


def book(cov, tag, t, p, pr, cta, href, c='', txt=''):
    ext = '' if href.startswith('/') and not href.startswith('/go/') else ' target="_blank" rel="noopener"'
    pic = f'<img src="/img/d/{cov}.webp" alt="" loading="lazy" width="240" height="300">' if cov else ''
    return f'<a class="bk{" " + c if c else ""}{"" if cov else " nk"}" href="{esc(html.unescape(href))}" data-k="gl-gaid"{ext}>{pic}<span class="cx">{f"<i>{tag}</i>" if tag else ""}<b>{t}</b><small>{p}</small><span class="bp">{pr}<em>{cta}</em></span></span></a>'


def guides(lang):
    import intl_home as ih
    x = T[lang]; g = ih.GUIDES[lang]; l = lang
    fr = {'en': [('c-enchek', '10 things before you sign', 'Rental checklist on one page', '/go/cheken?src=home_en', 'Download PDF →'), ('c-enluz', 'Electricity bill calculator', 'See what you are paying for', '/en/calculators/electricity-bill-spain/', 'Open calculator →')],
          'es': [('c-eschek', '10 puntos antes de firmar', 'La lista del alquiler en una página', '/go/chekes?src=home_es', 'Descargar PDF →'), ('c-esluz', 'Calculadora de la factura de la luz', 'Mira qué estás pagando', '/es/calculadoras/factura-luz/', 'Abrir calculadora →')]}[l]
    free = ''.join(book(c, x['gd'][2], t, p, '', b, h, 'f') for c, t, p, h, b in fr)
    price = '€19' if l == 'en' else '19 €'
    l2 = g['live2']; e = g['etsy']
    p2, _, till = l2[4].partition(' until ' if l == 'en' else ' hasta ')
    till = ('until 31 January' if l == 'en' else 'hasta el 31 de enero') if till else ''
    paid = [('arenda', f'c-{l}arenda', '', g['title'], g['d'].split('. ')[0].split(':')[0] + ('' if l == 'en' else ''), price, g['url'], ''),
            ('fallas', f'c-{l}fallas', '', l2[2], l2[3].split(', ')[0] + (', routes and where to stay' if l == 'en' else ', rutas y dónde dormir'), p2, l2[5], till),
            ('nac', f'c-{l}etsy', '', e[2], (e[3].split(': ')[-1][:1].upper() + e[3].split(': ')[-1][1:]) if l == 'es' else e[3], e[4], e[5], '')]
    # 30.12.2026 (Евгений): DELE и CCSE по очереди, одна неделя с DELE, другая с CCSE. Кого сейчас нет в витрине, тот первым в списке «ещё»
    med = f'?utm_source=site&utm_medium=home_{l}'
    paid += [('dele', 'c-endele', '', 'DELE A2 exam 2027', 'Spanish for citizenship. Full mock exam with audio and answers', '€7', 'https://buy.stripe.com/eVq28k7Pi7Ih1x85ui1wY0o' + med, ''),
             ('ccse', 'c-esccse', '', 'CCSE exam 2027', 'Questions about Spain for citizenship. Cheat sheet in Spanish', '€7', 'https://buy.stripe.com/7sY8wId9C0fPdfQf4S1wY0e' + med, '')] if l == 'en' else [
             ('dele', 'c-esdele', '', 'Examen DELE A2 2027', 'Español para la nacionalidad. Examen completo con audios y soluciones', '7 €', 'https://buy.stripe.com/5kQ7sE3z20fP3Fg6ym1wY0n' + med, ''),
             ('ccse', 'c-esccse', '', 'Examen CCSE 2027', 'Datos que más se repiten y plan de estudio de 14 días', '7 €', 'https://buy.stripe.com/7sY8wId9C0fPdfQf4S1wY0e' + med, '')]
    N = [['dele', 'arenda', 'fallas'], ['ccse', 'arenda', 'nac']] if l == 'en' else [['dele', 'nac', 'fallas'], ['ccse', 'nac', 'arenda']]
    kn = {k: book(c, tg, t, p, f'<strong>{pr}</strong>' + (f'<small class="till">{tl}</small>' if tl else ''), x['buy'], u).replace('<a class="bk"', f'<a class="bk" data-g="{k}"', 1) for k, c, tg, t, p, pr, u, tl in paid}
    pd = ''.join(kn[k] for k in N[0]); rest = ''.join(v for k, v in kn.items() if k not in N[0])
    krug = ('<script>(function(){var N=' + json.dumps(N, separators=(',', ':')) + ',s=document.getElementById("gaidy"),m=s.querySelector(".gb .pd"),e=s.querySelector("#ngm .pd"),'
            't=N[Math.max(0,Math.floor((Date.now()-Date.UTC(2026,11,27,23))/6048e5))%N.length],c=function(k){return s.querySelector("[data-g="+k+"]")};'
            'if(!t.every(c))return;[].slice.call(m.children).reverse().forEach(function(x){e.insertBefore(x,e.firstChild)});t.forEach(function(k){m.appendChild(c(k))})})()</script>')
    more = ''.join(book('', m[7].capitalize(), m[2], m[3], f'<strong>{m[4]}</strong>', x['buy'] + (' · Etsy' if 'etsy' in m[5] else ''), m[5]) for m in g['etsy_more'])
    return (f'<section id="gaidy"><div class="h"><h2 id="h-ng">{x["gd"][0]}</h2><a href="#ngm" id="ngo">{x["gd"][1] % (len(g["etsy_more"]) + len(paid) - 3)}</a></div><div class="gb"><div class="fr">{free}</div><div class="pd">{pd}</div></div>'
            f'<div class="ngm" id="ngm" hidden><div class="pd">{rest}{more}</div></div></section>{krug}')


def script(lang):
    import ua_build
    ru = (SITE / 'index.html').read_text(encoding='utf-8')
    a = ru.index('<script>(function(){var $='); js = ru[a:ru.index('</script>', a) + 9]
    i = js.index('var L=['); j = js.index(']];', i) + 3
    js = js[:i] + 'var L=' + json.dumps([list(r) for r in POISK[lang]], ensure_ascii=False) + ';' + js[j:]
    # строки, которые уходят юристам, остаются русскими
    js, _ = ua_build.translate(js, JSX[lang])
    js = js.replace("lang:'ru'", f"lang:'{lang}'").replace("n.href='#vse'", "n.href='#shops'")
    v = "q[1]?'Вопрос: продление или смена ВНЖ':''"; assert v in js   # юристы видят, что человек выбрал: арраиго, гражданство, продление
    js = js.replace(v, "q[1]?'Вопрос: '+q[1]:''")
    k = js.index('/* видео о сайте */'); m = js.index('/* каталог специалистов */')
    js = js[:k] + js[m:]
    tail = ru[ru.index('</script>', a) + 9:]
    return js + tail


def page(lang, items, ib):
    import shop_build as sb
    n = len(sb.SHOP); x = {**T[lang], 'desc': T[lang]['desc'] % n}; alts = {'ru': '/', 'ua': '/ua', 'en': '/en/', 'es': '/es/'}
    ru = (SITE / 'index.html').read_text(encoding='utf-8'); rh = ru[:ru.index('<body')]
    ga = rh[rh.index('<!-- GA4'):rh.rindex('</head>')]
    css = re.search(r'<link rel="stylesheet" href="/glavnaya\.css[^>]*>', rh)[0]
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "Kalmykov Group", "url": ib.BASE + f'/{lang}/', "inLanguage": lang}
    og = {'en': 'en_GB', 'es': 'es_ES'}[lang]
    head = (f'<!doctype html>\n<html lang="{lang}">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<title>{x["title"]}</title>\n<meta name="description" content="{x["desc"]}">\n'
            f'<link rel="canonical" href="{ib.BASE}/{lang}/">\n{ib.hreflang(alts)}\n<meta property="og:title" content="{x["title"]}"><meta property="og:description" content="{x["desc"]}"><meta property="og:type" content="website"><meta property="og:locale" content="{og}">'
            f'<meta property="og:url" content="{ib.BASE}/{lang}/"><meta property="og:image" content="{ib.BASE}/og-{lang}.jpg"><meta name="twitter:card" content="summary_large_image">\n'
            '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap">\n'
            f'{css}\n<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<meta name="theme-color" content="#FFFCF7">\n'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n{ga}</head>\n')
    A = x['aria']
    nav = ''.join(f'<a href="#{h}">{t}</a>' for h, t in x['nav'])
    lsw = ''.join(f'<a{" class=" + chr(34) + "on" + chr(34) if c == lang else ""} href="{alts[c]}" lang="{hl}" hreflang="{hl}">{lb}</a>' for c, lb, hl in (('ru', 'RU', 'ru'), ('ua', 'UA', 'uk'), ('en', 'EN', 'en'), ('es', 'ES', 'es')))
    tiles = ''
    for ph, t, s, h, k in x['tiles']:
        im = f'<img src="/img/d/c-{lang}arenda.webp" alt="" class="tk" width="136" height="136">' if ph == 'g' else img(ph, 136, 136, '', False)
        tiles += f'<a class="t" href="{h}" data-k="{k}">{im}<span><b>{t}</b><small>{s % n if "%d" in s else s}</small></span></a>'
    opt = lambda o: ''.join(f'<option value="{v}">{t}</option>' for v, t in o)
    sel = lambda i, f: f'<label>{f[0]}<select id="{i}">{opt(f[1])}</select></label>'
    L = x['law']; lq = f'&amp;lang={lang}'
    law = (f'<section class="vn" id="vnzh"><div class="vh" id="vnzh-forma"><div><h2 id="h-pz">{L[0]}</h2><p>{L[1]} <span>{L[2]}</span></p></div><a class="wa" href="/p/yuristy-wa?src=hero{lq}" data-k="gl-vnzhwa" target="_blank" rel="noopener">{L[3]}</a></div>'
           f'<form id="vfF" novalidate><div class="vf" id="s1">{sel("vfSt", x["f1"])}{sel("vfWk", x["f2"])}{sel("vfQ", x["f3"])}<button class="go" type="button" id="nx" data-k="gl-vnzh1">{x["next"]}</button></div>'
           f'<div id="s2" hidden><div class="vf"><label>{x["fn"]}<input type="text" id="vfNm" autocomplete="name" placeholder="{x["fnp"]}"></label><label>{x["ft"]}<input type="tel" id="vfTl" autocomplete="tel" placeholder="+34 600 000 000"></label><label>{x["fh"]}<select id="vfHow"><option>WhatsApp</option><option>Telegram</option></select></label><button class="go" type="submit" id="vfGo">{x["send"]}</button><label class="vtg" id="vfTgW" hidden>{x["fg"]}<input type="text" id="vfTg" placeholder="{x["fgp"]}"></label></div>'
           f'<input type="text" id="vfWs" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true"><div class="vo"><div><label class="ok"><input type="checkbox" id="vfOk"> {x["ok"]}</label><p class="vf-er" id="vfEr" role="alert"></p></div><button class="bk0" type="button" id="bk">{x["back"]}</button></div></div></form><p class="vdn" id="vfDn" role="status">{x["done"]}</p></section>')
    S = x['sch']
    sch = f'<section id="shkoly" class="sea"><div class="h"><h2 id="h-shk">{S[0]}</h2><span class="h2l"><a href="{GOD[lang][0]}?src=main" data-k="gl-shkoly">{GOD[lang][1]}</a><a href="{S[2]}?src=main">{S[1]}</a></span></div><div class="g3">' + ''.join(card(p, k, t, d, S[3], f'{S[2]}{u}/?src=main', 'gl-shkoly') for p, k, t, d, u in S[4]) + '</div></section>'
    b = x['bb']
    den = (f'<section id="dengi"><div class="h"><h2>{x["den"]}</h2></div><div class="mny">' + card('ipoteka', *x['mo'], 'gl-ipoteka', 'btn') + card('vrach', *x['ins'], 'gl-strah', 'btn')
           + f'<div class="bb">{img("bank", 800, 543)}<div class="cx"><b id="h-bonus">{b[0]}</b><p class="bn">{b[1]}<small>{b[2]}</small></p><small>{b[3]}</small><button type="button" id="cc" data-k="gl-bbva">{b[4]} <b id="bbvacode">14C70020F574B9</b><span>{b[5]}</span></button></div></div></div></section>')
    R = x['tr']; f = x['sf']; o = x['ot']; q = x['q']; eur = o[9].format
    gv = ['1-1', '2-1', '3-1', '4-1', '4-2', '5-2', '6-2', '6-3']
    fl = f'https://hotels.kalmykovgroup.com/flights?language={lang}&amp;currency=EUR'
    av = {'en': 'https://www.aviasales.com/?marker=809770.en&amp;locale=en&amp;currency=eur', 'es': 'https://www.aviasales.com/?marker=809770.es&amp;locale=es&amp;currency=eur'}[lang]
    old = (SITE / lang / 'index.html').read_text(encoding='utf-8') if (SITE / lang / 'index.html').exists() else ''
    m = re.search(r'https://www\.aviasales\.com/\?marker=809770\.' + lang + r'[^"]*', old); av = m[0] if m else av
    kw = {'en': '11m18X2U', 'es': '4SiOYekY'}[lang]
    m = re.search(r'https://kalmykovgroup\.com/go/tp/kiwitaxi/[A-Za-z0-9]+', old); kiwi = m[0] if m else TP + 'kiwitaxi/' + kw
    dc = 'https://www.discovercars.com/' + ('es' if lang == 'es' else '') + '?a_aid=kalmykovgroup'
    tdir = R[3].split('?')[0]
    tp_ = SITE / tdir.strip('/') / 'index.html'; tp_ = tp_.read_text(encoding='utf-8') if tp_.exists() else ''
    def anc(*w):   # номер раздела на странице поездок (id="s7") ищем по заголовку, чтобы ссылка не сломалась при перестановке
        for m_ in re.finditer(r'<section class="sec" id="(s\d+)".*?<h2[^>]*>(.*?)</h2>', tp_, re.S):
            if any(z in m_[2].lower() for z in w): return '#' + m_[1]
        return ''
    aes, ast = anc('esim', 'internet'), anc('insurance', 'seguro')
    trip = (f'<section class="trip band" id="poezdki"><div class="tb ph">{pano("poezdki_den", A[3])}<span><b id="h-trip">{R[0]}</b><small>{R[1]}</small><a class="tba" href="{R[3]}" data-k="gl-poezdki"><em>{R[2]}</em></a></span></div>'
            f'<div class="box" id="hub"><form class="sf" data-kgh autocomplete="off"><label>{f[0]}<input name="q" list="kgh-cities" placeholder="{f[1]}"></label><label>{f[2]}<input type="date" name="d1" required></label><label>{f[3]}<input type="date" name="d2" required></label><label>{f[4]}<select name="g">'
            + ''.join(f'<option value="{v}"{" selected" if v == "2-1" else ""}>{t}</option>' for v, t in zip(gv, x['g'])) + f'</select></label><button type="submit" class="go" data-k="gl-oteli">{f[5]}</button><datalist id="kgh-cities">' + ''.join(f'<option value="{c}">' for c in x['ci']) + '</datalist></form></div>'
            f'<div class="ot" data-do="2027-01-29"><div class="otf">{img("nomer-oranzh", 1200, 800, A[4])}<span class="otk"><b>−{eur(30)}</b><small>{o[0]}</small></span></div><div class="ott"><h3>{o[1]}</h3><p>{o[2]}</p><p>{o[3]}</p><div class="otp"><div class="u"><small>{o[4]}</small><b>{eur(121)}</b></div><div><small>{o[5]}</small><b>{eur(151)}</b></div><div><small>{o[6]}</small><b>{eur(136)}</b></div></div><a class="otg" href="#hub" id="otg" data-k="gl-otel">{o[7]}</a></div></div>'
            f'<p class="fn" data-do="2027-01-29">{o[8]}</p><div class="g4 q"><div><a data-kgf href="{fl}" target="_blank" rel="noopener" data-k="gl-bilety"><b>{q[0][0]}</b></a><small><a data-kgf href="{fl}" target="_blank" rel="noopener">{q[0][1]}</a> {x["and_"]} <a href="{av}" target="_blank" rel="sponsored noopener">{q[0][2]}</a></small></div>'
            f'<a href="{dc}" target="_blank" rel="sponsored noopener" data-k="gl-arenda"><b>{q[1][0]}</b><small>{q[1][1]}</small></a><a href="{kiwi}" target="_blank" rel="sponsored noopener" data-k="gl-transfer"><b>{q[2][0]}</b><small>{q[2][1]}</small></a>'
            f'<div><a href="{tdir}?src=main{aes}" data-k="gl-esim"><b>{q[3][0]}</b></a><small><a href="{tdir}?src=main{aes}">{q[3][1]}</a> {x["and_"]} <a href="{tdir}?src=main{ast}">{q[3][2]}</a></small></div></div><p class="fn">{x["nu"]}</p></section>')
    N = x['nw']; dt = lambda a: a.get('updated') or a['date']
    art = [a for a in items if a['kind'] != 'news'][:3]
    news = sorted((a for a in items if a['kind'] == 'news' and not (a.get('glavnaya') or a.get('svezhee'))), key=dt, reverse=True)[:3]
    li = lambda q_: ''.join(f'<li><a href="{ib.art_url(lang, a["slug"])}">{esc(a["title"])}</a></li>' for a in q_)
    nw = (f'<section class="nwb band" id="novosti"><div class="g2 nw"><div class="w"><div class="h"><h2>{N[0]}</h2><a href="{N[3]}">{N[1]}</a></div><!--novosti--><ul>{li(news)}</ul><!--/novosti--></div>'
          f'<div class="w"><div class="h"><h2>{N[2]}</h2><a href="{N[3]}">{N[1]}</a></div><!--gaidy--><ul>{li(art)}</ul><!--/gaidy--></div></div></section>')
    soc = ''.join(f'<a href="{h}" target="_blank" rel="noopener">{t}</a>' for t, h in ib.SOC)
    fq = ''.join(f'<details{" open" if i == 0 else ""}><summary>{a}</summary><p>{c}</p></details>' for i, (a, c) in enumerate(x['fq'][1]))
    F = x['ft_']; D = x['ad']
    body = (f'<body class="intl">\n<header><a class="lg" href="/{lang}/"><u>K<s>G</s></u><span>Kalmykov <i>Group</i></span></a>\n<nav id="nav" aria-label="{A[0]}">{nav}<a class="mw" data-wa="s" href="{WA}" target="_blank" rel="noopener">{x["wa"]}</a></nav>\n'
            f'<nav class="langsw" aria-label="{A[1]}">{lsw}</nav><button type="button" id="mb" aria-expanded="false" aria-controls="nav"><i></i><span>{x["menu"]}</span></button></header>\n<main id="top">\n'
            f'<section class="find">{pano("verh", A[2], False, "bg")}<div class="fi"><div class="ft">{img("ya", 240, 240, x["name"], False)}<div><h1>{x["h1"]}</h1><p>{x["by"]}</p></div></div>'
            f'<div class="fs"><div class="sr"><input id="q" type="search" autocomplete="off" placeholder="{x["ph"]}" aria-label="{x["sl"]}"><button type="button" id="qb">{x["find"]}</button><div id="res" hidden></div></div><p class="qk">' + ''.join(f'<button type="button">{t}</button>' for t in x['qk'])
            + f'</p></div></div></section><div class="ts"><a class="t g" href="#vnzh" data-k="gl-p-vnzh">{img("yurist", 800, 543, "", False)}<span><b>{x["big"][0]}</b><small>{x["big"][1]}</small><em>{x["big"][2]}</em></span></a>{tiles}</div>\n'
            + law + '\n' + shops(lang) + '\n' + sch + '\n' + den + '\n' + trip + '\n' + guides(lang) + '\n' + nw + '\n'
            + f'<section class="g2 ab"><div class="w me">{img("ya", 240, 240, x["name"])}<div><h2>{x["name"]}</h2><p>{x["me"]}</p><small class="sol">{x["so"]}</small><p class="so">{soc}</p></div></div><div class="w fq"><h2 id="h-faq">{x["fq"][0]}</h2>{fq}</div></section>\n'
            f'<a class="cp" href="{WA}" data-wa="r" target="_blank" rel="noopener" data-k="gl-reklama"><b>{D[0]}</b><span>{D[1]}</span><em>{D[2]}</em></a>\n</main><footer><b>Kalmykov Group</b><span>{F[0]}</span><a href="{WA}" data-wa="s" target="_blank" rel="noopener">WhatsApp</a><a href="mailto:hola@kalmykovgroup.com">hola@kalmykovgroup.com</a><a href="{F[2]}">{F[1]}</a></footer>\n'
            f'<button id="naverh" type="button" aria-label="{x["up"]}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M6 11l6-6 6 6"/><path d="M6 18l6-6 6 6"/></svg></button>\n'
            f'<div class="bar"><a href="#vnzh" class="p" data-k="gl-bar">{x["bar"][0]}</a><a href="#shops">{x["bar"][1]}</a></div>\n')
    return head + body + script(lang)


def ru_blok():
    """Блок магазинов на русской главной (метка <!--magaziny-->), зовёт shop_build.main. Украинскую делает ua_build."""
    p = SITE / 'index.html'; s = p.read_text(encoding='utf-8')
    if '<!--magaziny-->' in s: p.write_text(re.sub(r'<!--magaziny-->.*?<!--/magaziny-->', lambda m: shops('ru'), s, count=1, flags=re.S), encoding='utf-8')

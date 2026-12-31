#!/usr/bin/env python3
"""Блок «Покупки в Испании дешевле» на главной + каталог всех магазинов /pokupki/ (10.12.2026, решение Евгения).

- На главной показываем до 10 карточек (на телефоне 6); подборка меняется раз в неделю сама (kg-event.js, rotate),
  чтобы видеть, какие магазины лучше кликают. Клики считаются по /go/<ключ>?src=home.
- Под блоком кнопка «Все N магазинов» → /pokupki/ (все магазины с фото, по разделам).
- Картинки — живые фото (Unsplash), без эмодзи (правило Евгения 03.12 и 10.12.2026).
- Новый магазин: строка в SHOP (ключ /go/ из sait/functions/go/[key].js), запустить python3 tools/shop_build.py,
  потом python3 tools/ua_build.py. Перед этим ОБЯЗАТЕЛЬНО открыть ссылку в Chrome Евгения (правило 10.12.2026).
"""
import re, html
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
U = 'https://images.unsplash.com/%s?auto=format&fit=crop&w=%d&h=%d&q=70'

# (ключ /go/, раздел, заголовок, подпись, фото Unsplash)
SHOP = [
    # 30.12.2026 (решение Евгения): кто платит больше, стоит выше, кто меньше, в конце. HONOR 5 %, Gshopper с 02.01.2027 всего 2 %
    ('honor', 'Техника', 'Телефоны, ноутбуки и часы HONOR', 'Официальный магазин в Испании', 'photo-1511707171634-5f897ff02aa9'),   # 21.12.2026 Awin
    ('amazones', 'Amazon', 'Amazon Испании', 'Всё с доставкой, часто на следующий день', 'photo-1523474253046-8cd2748b5fd2'),
    ('odezhda', 'Одежда', 'Недорогая женская одежда', 'С доставкой по Испании · Newchic', 'photo-1445205170230-053b83016050'),
    ('alinovym', 'AliExpress', 'AliExpress: скидки на первый заказ', 'Для новых покупателей до −70%', 'photo-1607082348824-0a96f2a4b9da'),
    ('amazon', 'Для дома', 'Что купить в съёмную квартиру', 'Наша подборка на Amazon Испании', 'photo-1556228453-efd6c1ff04f6'),
    ('kosmetika', 'Красота', 'Натуральная косметика и наборы', 'Подарки с доставкой · Vixxar', 'photo-1596462502278-27bfdc403348'),
    ('petgood', 'Питомцы', 'Корм и всё для питомца', 'С доставкой по Испании · Petgood', 'photo-1548199973-03cce0bbc87b'),
    ('vino', 'Подарки', 'Вино к праздникам', 'С доставкой по Испании · 8Wines', 'photo-1510812431401-41d2bd2722f3'),
    ('nordpass', 'Сервисы', 'Все пароли в одном месте', 'Банк, Cl@ve, налоговая · NordPass', 'photo-1614064641938-3bbee52942c7'),
    ('amazonofertas', 'Amazon', 'Скидки дня на Amazon', 'Товары со скидкой, меняются каждый день', 'photo-1607082349566-187342175e2f'),
    ('alisklad', 'AliExpress', 'AliExpress в Испании', 'Ищите товары с отправкой из Испании', 'photo-1586528116311-ad8dd3c8310d'),
    ('alidom', 'AliExpress', 'AliExpress: дом и кухня', 'Мелочи для квартиры и сада', 'photo-1556911220-bff31c812dba'),
    ('alitech', 'AliExpress', 'AliExpress: электроника', 'Аксессуары к телефону, гаджеты', 'photo-1498049794561-7780e7231661'),
    ('alirasprodazha', 'AliExpress', 'AliExpress на испанском', 'Акции и купоны меняются каждый день', 'photo-1607083206869-4c7672e72a8a'),
    ('aliavto', 'AliExpress', 'AliExpress: всё для машины', 'Держатели, видеорегистраторы, чехлы', 'photo-1503376780353-7e6692767b70'),
    ('v16', 'Для машины', 'Маячок V16 для машины', 'Обязателен в Испании с 2026 года · Amazon', 'photo-1494976388531-d1058494cdd8'),
    ('podarok', 'Подарки', 'Подарки вместо цветов', 'Наборы с доставкой · En Vez de Flores', 'photo-1513201099705-a9746e1e201f'),
    ('chay', 'Еда', 'Чай из Китая с доставкой', 'Магазин в Барселоне · Мой Чай', 'photo-1556679343-c7306c1976bc'),
    ('talkual', 'Еда', 'Фрукты и овощи с фермы', 'Коробки с доставкой · Talkual', 'photo-1610832958506-aa56368176cf'),
    ('petplan', 'Питомцы', 'Страховка для собаки или кошки', 'Лечение и обязательная ответственность · Petplan', 'photo-1450778869180-41d0601e046e'),
    ('englisharmy', 'Красота', 'Духи, украшения и одежда', 'Известные марки с доставкой по ЕС · English Army', 'photo-1588405748880-12d1d2a59f75'),   # 10.12.2026: это магазин духов, серёжек и одежды, НЕ английский (проверено на english.army)
    # 10.12.2026: Tradedoubler — Minspira 8 %, Resuinsa Home 10 %
    ('tekstil', 'Для дома', 'Постельное бельё и полотенца', 'Испанский производитель · Resuinsa Home', 'photo-1522771739844-6a9f6d5f14af'),
    ('nubbon', 'Для дома', 'Мебель и декор для дома', 'С доставкой по Испании · Nubbon', 'photo-1555041469-a586c61ea9bc'),   # 31.12.2026 Addrevenue, 10 %, кука 45 дней
    ('lampy', 'Для дома', 'Лампы и свет для дома', 'С доставкой по Испании · Minspira', 'photo-1507473885765-e6ed057f782c'),
    # 10.12.2026: Awin — ALLPOWERS 5 %, кука 30 дней
    ('zaryad', 'Для дома', 'Зарядные станции на случай отключения света', 'Свет, роутер и телефоны без электричества · ALLPOWERS', 'photo-1509391366360-2e959784a276'),
    # 10.12.2026 вечер: CJ — NOTINO; Addrevenue — Sangean; Tradedoubler — техника, кухня, питомцы, аудиокниги
    ('notino', 'Красота', 'Духи и косметика NOTINO', 'Больше 80 000 товаров, доставка по Испании', 'photo-1622618991746-fe6004db3a47'),
    ('radio', 'Для дома', 'Радиоприёмники Sangean', 'Есть на батарейках, на случай отключения света', 'photo-1590602847861-f357a9332bbc'),
    ('ecoflow', 'Для дома', 'Зарядные станции EcoFlow', 'Для дома, дачи и кемпинга · EcoFlow', 'photo-1504280390367-361c6d9f38f4'),
    ('electrolux', 'Техника', 'Холодильники, стиральные машины, плиты', 'Официальный магазин Electrolux', 'photo-1584568694244-14fbdf83bd30'),
    ('philips', 'Техника', 'Аэрогрили, кофемашины, утюги', 'Официальный магазин Philips', 'photo-1574269909862-7e1d70bb8078'),
    ('rowenta', 'Техника', 'Пылесосы и утюги Rowenta', 'Официальный магазин в Испании', 'photo-1558317374-067fb5f30001'),
    ('tefal', 'Для дома', 'Сковородки и техника для кухни', 'Официальный магазин Tefal', 'photo-1556909114-f6e7ad7d3136'),
    ('ohgar', 'Для дома', 'Посуда и всё для кухни', 'Известные марки и скидки · Oh\'Gar', 'photo-1610701596007-11502861dcfa'),
    ('tiendanimal', 'Питомцы', 'Корм, игрушки и лежанки', 'Большой магазин для питомцев · Tiendanimal', 'photo-1592194996308-7b43878e84a6'),
    ('audible', 'Сервисы', 'Аудиокниги и подкасты', 'Слушать в дороге и учить язык · Audible', 'photo-1484704849700-f032a568e944'),
    # 11.12.2026: Tradedoubler — Moulinex
    ('moulinex', 'Техника', 'Кофеварки, блендеры и аэрогрили', 'Официальный магазин Moulinex', 'photo-1495474472287-4d71bcdd2085'),
    # 12.12.2026: Addrevenue — Söll
    ('soll', 'Одежда', 'Одежда для лыж и сноуборда', 'Куртки, штаны, термобельё · Söll', 'photo-1551698618-1dfe5d97d256'),
    # 14.12.2026: Addrevenue — Maikai Pets (питомцы)
    ('maikai', 'Питомцы', 'Лакомства и добавки для собак и кошек', 'Натуральные, доставка за 1–2 дня · Maikai Pets', 'photo-1587300003388-59208cc962cb'),
    # 13.12.2026: Addrevenue — Dropply (спортивное питание)
    ('dropply', 'Спорт', 'Протеин, креатин и витамины', 'Для зала и тренировок, доставка по Испании · Dropply', 'photo-1593095948071-474c5cc2989d'),
    # 14.12.2026: Webgains — WattCycle (аккумуляторы LiFePO4), 6 %, кука 30 дней
    ('wattcycle', 'Для дома', 'Аккумуляторы для дома и автодома', 'Свет и холодильник при отключениях, солнечные панели · WattCycle', 'photo-1509391366360-2e959784a276'),
    # 16.12.2026: Iberdrola (Tradedoubler, 70 € за договор), Fortuna Digital (Addrevenue, 5 %)
    ('iberdrola', 'Для дома', 'Свет и газ от Iberdrola', 'Договор онлайн за несколько минут · Iberdrola', 'photo-1473341304170-971dccb5ac1e'),
    ('igry', 'Техника', 'Ключи к компьютерным играм', 'Steam, Epic, GOG со скидками · Fortuna Digital', 'photo-1542751371-adc38448a05e'),
    ('expondo', 'Для бизнеса', 'Оборудование для кафе и мастерской', 'Кухня, инструмент, уборка, мебель для офиса, доставка бесплатная · Expondo', 'photo-1577106263724-2c8e03bfe9cf'),   # 28.12.2026 Webgains 7 %
    ('delonghi', 'Техника', 'Кофемашины и осушители воздуха', 'Официальный магазин De\'Longhi в Испании', 'photo-1510707577719-ae7c14805e3a'),   # 29.12.2026 Tradedoubler
    ('preply', 'Сервисы', 'Уроки языка онлайн с репетитором', 'Испанский, английский и другие · Preply', 'photo-1543269865-cbf427effbad'),
    ('tehnika', 'Техника', 'Телефоны и гаджеты Xiaomi, OPPO', 'Есть модели, которых нет в Испании · Gshopper', 'photo-1511707171634-5f897ff02aa9'),
]

# 10.12.2026 (Евгений: «чтобы продавалось с любого языка, особенно испанский»): EN и ES — тот же список, те же фото.
# ключ: (раздел EN, заголовок EN, подпись EN, раздел ES, заголовок ES, подпись ES)
SHOP_X = {
    'tehnika': ('Tech', 'Xiaomi and OPPO phones and gadgets', 'Including models not sold in Spain · Gshopper', 'Tecnología', 'Móviles y gadgets Xiaomi y OPPO', 'Incluso modelos que no se venden en España · Gshopper'),
    'amazones': ('Amazon', 'Amazon Spain', 'Everything delivered, often next day', 'Amazon', 'Amazon España', 'De todo con envío, a menudo al día siguiente'),
    'odezhda': ('Clothes', "Affordable women's clothing", 'Delivered across Spain · Newchic', 'Ropa', 'Ropa de mujer a buen precio', 'Envío a toda España · Newchic'),
    'alinovym': ('AliExpress', 'AliExpress: first-order discount', 'Up to −70% for new customers', 'AliExpress', 'AliExpress: descuento en el primer pedido', 'Hasta −70 % para nuevos clientes'),
    'amazon': ('For home', 'What to buy for a rented flat', 'Our picks on Amazon Spain', 'Para casa', 'Qué comprar para un piso de alquiler', 'Nuestra selección en Amazon España'),
    'kosmetika': ('Beauty', 'Natural cosmetics and gift sets', 'Delivered gifts · Vixxar', 'Belleza', 'Cosmética natural y sets de regalo', 'Regalos con envío · Vixxar'),
    'petgood': ('Pets', 'Food and everything for your pet', 'Delivered across Spain · Petgood', 'Mascotas', 'Comida y todo para tu mascota', 'Envío a toda España · Petgood'),
    'vino': ('Gifts', 'Wine for the holidays', 'Delivered across Spain · 8Wines', 'Regalos', 'Vino para las fiestas', 'Envío a toda España · 8Wines'),
    'nordpass': ('Services', 'All your passwords in one place', 'Bank, Cl@ve, tax office · NordPass', 'Servicios', 'Todas tus contraseñas en un sitio', 'Banco, Cl@ve, Hacienda · NordPass'),
    'amazonofertas': ('Amazon', 'Amazon deals of the day', 'Discounts that change every day', 'Amazon', 'Ofertas del día en Amazon', 'Descuentos que cambian cada día'),
    'alisklad': ('AliExpress', 'AliExpress in Spain', 'Look for items shipped from Spain', 'AliExpress', 'AliExpress en España', 'Busca productos con envío desde España'),
    'alidom': ('AliExpress', 'AliExpress: home and kitchen', 'Small things for the flat and garden', 'AliExpress', 'AliExpress: hogar y cocina', 'Pequeñas cosas para el piso y el jardín'),
    'alitech': ('AliExpress', 'AliExpress: electronics', 'Phone accessories and gadgets', 'AliExpress', 'AliExpress: electrónica', 'Accesorios para el móvil y gadgets'),
    'alirasprodazha': ('AliExpress', 'AliExpress Spain', 'Deals and coupons change every day', 'AliExpress', 'AliExpress España', 'Ofertas y cupones que cambian cada día'),
    'aliavto': ('AliExpress', 'AliExpress: car accessories', 'Phone holders, dashcams, seat covers', 'AliExpress', 'AliExpress: todo para el coche', 'Soportes, cámaras para coche, fundas'),
    'v16': ('For the car', 'V16 warning light', 'Mandatory in Spain since 2026 · Amazon', 'Para el coche', 'Baliza V16 para el coche', 'Obligatoria en España desde 2026 · Amazon'),
    'podarok': ('Gifts', 'Gifts instead of flowers', 'Delivered gift boxes · En Vez de Flores', 'Regalos', 'Regalos en vez de flores', 'Cajas regalo con envío · En Vez de Flores'),
    'chay': ('Food', 'Tea delivered in Spain', 'Tea shop in Barcelona · Moychay', 'Comida', 'Té con envío en España', 'Tienda de té en Barcelona · Moychay'),
    'talkual': ('Food', 'Fruit and vegetables from the farm', 'Delivered boxes · Talkual', 'Comida', 'Fruta y verdura de la huerta', 'Cajas a domicilio · Talkual'),
    'petplan': ('Pets', 'Dog or cat insurance', 'Vet care and mandatory liability · Petplan', 'Mascotas', 'Seguro para perro o gato', 'Veterinario y responsabilidad obligatoria · Petplan'),
    'englisharmy': ('Beauty', 'Perfume, jewellery and fashion', 'Big brands delivered across the EU · English Army', 'Belleza', 'Perfumes, joyas y moda', 'Grandes marcas con envío a la UE · English Army'),
    'tekstil': ('For home', 'Bed linen and towels', 'Spanish maker · Resuinsa Home', 'Para casa', 'Ropa de cama y toallas', 'Fabricante español · Resuinsa Home'),
    'nubbon': ('For home', 'Furniture and home decor', 'Delivered across Spain · Nubbon', 'Para casa', 'Muebles y decoración', 'Envío a toda España · Nubbon'),
    'lampy': ('For home', 'Lamps and lighting for your home', 'Delivered across Spain · Minspira', 'Para casa', 'Lámparas e iluminación para casa', 'Envío a toda España · Minspira'),
    'zaryad': ('For home', 'Portable power stations for power cuts', 'Lights, router and phones without mains power · ALLPOWERS', 'Para casa', 'Estaciones de energía para un apagón', 'Luz, router y móviles sin corriente · ALLPOWERS'),
    'notino': ('Beauty', 'NOTINO perfume and cosmetics', 'Over 80,000 products, delivery across Spain', 'Belleza', 'Perfumes y cosmética NOTINO', 'Más de 80 000 productos, envío a toda España'),
    'radio': ('For home', 'Sangean radios', 'Battery models too, handy in a power cut', 'Para casa', 'Radios Sangean', 'También a pilas, útiles en un apagón'),
    'ecoflow': ('For home', 'EcoFlow power stations', 'For home, the countryside and camping · EcoFlow', 'Para casa', 'Estaciones de energía EcoFlow', 'Para casa, el campo y el camping · EcoFlow'),
    'electrolux': ('Tech', 'Fridges, washing machines, cookers', 'Official Electrolux shop', 'Tecnología', 'Frigoríficos, lavadoras y placas', 'Tienda oficial de Electrolux'),
    'philips': ('Tech', 'Air fryers, coffee machines, irons', 'Official Philips shop', 'Tecnología', 'Freidoras de aire, cafeteras y planchas', 'Tienda oficial de Philips'),
    'rowenta': ('Tech', 'Rowenta vacuums and irons', 'Official shop in Spain', 'Tecnología', 'Aspiradoras y planchas Rowenta', 'Tienda oficial en España'),
    'tefal': ('For home', 'Pans and kitchen appliances', 'Official Tefal shop', 'Para casa', 'Sartenes y pequeño electrodoméstico', 'Tienda oficial de Tefal'),
    'ohgar': ('For home', 'Cookware and kitchen essentials', "Big brands and deals · Oh'Gar", 'Para casa', 'Menaje y todo para la cocina', "Grandes marcas y ofertas · Oh'Gar"),
    'tiendanimal': ('Pets', 'Food, toys and beds for pets', 'Big pet shop · Tiendanimal', 'Mascotas', 'Comida, juguetes y camas para mascotas', 'Gran tienda de mascotas · Tiendanimal'),
    'audible': ('Services', 'Audiobooks and podcasts', 'Listen on the go and learn a language · Audible', 'Servicios', 'Audiolibros y pódcasts', 'Para escuchar en el camino y aprender idiomas · Audible'),
    'moulinex': ('Tech', 'Coffee makers, blenders and air fryers', 'Official Moulinex shop', 'Tecnología', 'Cafeteras, batidoras y freidoras de aire', 'Tienda oficial de Moulinex'),
    'soll': ('Clothes', 'Ski and snowboard clothing', 'Jackets, trousers, thermal layers · Söll', 'Ropa', 'Ropa de esquí y snowboard', 'Chaquetas, pantalones y térmicas · Söll'),
    'maikai': ('Pets', 'Treats and supplements for dogs and cats', 'Natural, delivered in 1–2 days · Maikai Pets', 'Mascotas', 'Snacks y suplementos para perros y gatos', 'Naturales, entrega en 24/48 h · Maikai Pets'),
    'dropply': ('Sport', 'Protein, creatine and vitamins', 'For the gym, delivered across Spain · Dropply', 'Deporte', 'Proteína, creatina y vitaminas', 'Para el gimnasio, envío a toda España · Dropply'),
    'wattcycle': ('For home', 'Home and campervan batteries', 'Lights and fridge during power cuts, solar setups · WattCycle', 'Para casa', 'Baterías para casa y autocaravana', 'Luz y nevera en un apagón, placas solares · WattCycle'),
    'iberdrola': ('For home', 'Electricity and gas from Iberdrola', 'Sign the contract online in minutes · Iberdrola', 'Para casa', 'Luz y gas de Iberdrola', 'Contrata online en pocos minutos · Iberdrola'),
    'igry': ('Tech', 'PC game keys', 'Steam, Epic, GOG on sale · Fortuna Digital', 'Tecnología', 'Claves de juegos para PC', 'Steam, Epic y GOG en oferta · Fortuna Digital'),
    'honor': ('Tech', 'HONOR phones, laptops and watches', 'Official shop in Spain', 'Tecnología', 'Móviles, portátiles y relojes HONOR', 'Tienda oficial en España'),
    'delonghi': ('Tech', 'Coffee machines and dehumidifiers', "Official De'Longhi shop in Spain", 'Tecnología', 'Cafeteras y deshumidificadores', "Tienda oficial de De'Longhi en España"),
    'expondo': ('For business', 'Equipment for cafés and workshops', 'Kitchen, tools, cleaning, office furniture, free delivery · Expondo', 'Para tu negocio', 'Equipamiento para hostelería y taller', 'Cocina, herramientas, limpieza y oficina, entrega gratuita · Expondo'),
    'preply': ('Services', 'Online language lessons with a tutor', 'Spanish, English and more · Preply', 'Servicios', 'Clases de idiomas online con profesor', 'Español, inglés y más · Preply'),
    # 11.12.2026: Raisin убран с витрины по слову Евгения, ссылка /go/raisin осталась
    'raisin': ('Services', 'Savings deposits in European banks', 'Compare deposit rates online · Raisin', 'Servicios', 'Depósitos en bancos europeos', 'Compara intereses de depósitos online · Raisin'),
}
INTL = {
    'en': dict(dir='/en/shopping/', eye='Shopping', h='Shop in Spain for less', lead='Electronics, clothes, gifts and everything for the home. Online shops that work well in Spain',
               all='All %d shops', all2='All %d shops and services →', small='Tech, clothes, AliExpress, gifts, pets, home and car',
               note='Ad. Affiliate links, the price is the same for you as on the shop website', back='← Home', title='Shop in Spain for less — %d shops and services | Kalmykov Group',
               desc='Online shops that work well in Spain: electronics, clothes, AliExpress from a Spanish warehouse, gifts, pets, home and car. Picked by Kalmykov Group',
               hero='%d shops and services that work well in Spain. Every link is checked, the price is the same as on the shop website',
               note2='Ad. Affiliate links: the price is the same for you, and we earn a small commission'),
    'es': dict(dir='/es/compras/', eye='Compras', h='Compra más barato en España', lead='Tecnología, ropa, regalos y todo para casa. Tiendas online que funcionan bien en España',
               all='Las %d tiendas', all2='Las %d tiendas y servicios →', small='Tecnología, ropa, AliExpress, regalos, mascotas, casa y coche',
               note='Publicidad. Enlaces de afiliado, para ti el precio es el mismo que en la web de la tienda', back='← Inicio', title='Compra más barato en España — %d tiendas y servicios | Kalmykov Group',
               desc='Tiendas online que funcionan bien en España: tecnología, ropa, AliExpress desde almacén en España, regalos, mascotas, casa y coche. Selección de Kalmykov Group',
               hero='%d tiendas y servicios que funcionan bien en España. Todos los enlaces están comprobados y el precio es el mismo que en la web de la tienda',
               note2='Publicidad. Enlaces de afiliado: para ti el precio es el mismo y nosotros recibimos una pequeña comisión'),
}


def intl_rows(lang):
    i = 0 if lang == 'en' else 3
    return [(k, SHOP_X[k][i], SHOP_X[k][i + 1], SHOP_X[k][i + 2], ph) for k, sec, t, sub, ph in SHOP if k in SHOP_X]


def intl_home_block(lang):
    x = INTL[lang]; rows = intl_rows(lang); n = len(rows)
    cards = '\n'.join(card(k, sec, t, sub, ph, 'home_' + lang) for k, sec, t, sub, ph in rows)
    return ('<section class="trip" aria-labelledby="h-shop" style="margin-top:16px"><div class="trip-h"><div><p class="kg-eye">%s</p>'
            '<h2 id="h-shop">%s</h2><p class="lead">%s</p></div><a class="allsv" href="%s"><span>%s</span><span class="arr">➜</span></a></div>'
            '%s<div class="promo" id="shop" data-max="10" data-max-m="6" data-rotate="week">\n%s\n</div>'
            '<a class="trip-all" href="%s"><span></span><span><b>%s</b><small>%s</small></span></a>'
            '<p class="trip-n">%s</p></section>' % (x['eye'], x['h'], x['lead'], x['dir'], x['all'] % n, ticker(lang), cards, x['dir'], x['all2'] % n, x['small'], x['note']))


def intl_catalog_page(lang):
    x = INTL[lang]; rows = intl_rows(lang); n = len(rows)
    items = ''.join(
        '<a class="it" href="/go/%s?src=katalog-%s" target="_blank" rel="sponsored noopener"><span class="ph" style="background-image:url(%s)"></span><i>%s</i><b>%s</b><span>%s</span></a>'
        % (k, lang, html.escape(U % (ph, 480, 270)), html.escape(sec), html.escape(t), html.escape(sub)) for k, sec, t, sub, ph in rows)
    ru = catalog_page()
    css = re.search(r'<style>.*?</style>', ru, re.S).group(0)
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(x['title'] % n)}</title>
<meta name="description" content="{html.escape(x['desc'])}">
<link rel="canonical" href="https://kalmykovgroup.com{x['dir']}">
<link rel="alternate" hreflang="ru" href="https://kalmykovgroup.com/pokupki/"><link rel="alternate" hreflang="en" href="https://kalmykovgroup.com/en/shopping/"><link rel="alternate" hreflang="es" href="https://kalmykovgroup.com/es/compras/">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#101F3B">
<link rel="stylesheet" href="/kg-pages.css?v=1">
{css}</head>
<body><div class="w"><a class="back" href="/{lang}/">{x['back']}</a>
<div class="hero"><h1>{html.escape(x['h'])}</h1><p>{html.escape(x['hero'] % n)}</p></div>
<div class="shg">{items}</div>
<p class="note">{html.escape(x['note2'])}</p>
</div></body></html>
'''


PIN = {'amazones', 'alinovym'}   # всегда на виду (Евгений 10.12.2026: Amazon и AliExpress все знают)


# 10.12.2026 (Евгений: «яркие плашки со скидками, бегущая строка… чтобы человек клацал»). ТОЛЬКО НАСТОЯЩИЕ скидки,
# подтверждённые у партнёра. Скидка кончилась — убрать отсюда (у бегущей строки есть дата «до», после неё строка прячется сама).
DEAL = {'alinovym': '−70%', 'amazonofertas': 'Скидки дня'}   # 10.12.2026: «до −90%» убрано — страница распродажи AliExpress закрыта (wh_offline)
# 10.12.2026: значки на EN/ES главной — на языке страницы (раньше там была кириллица)
DEAL_X = {'en': {'amazonofertas': 'Deals of the day'},
          'es': {'amazonofertas': 'Ofertas del día'}}
# (ключ /go, текст, до какой даты включительно ГГГГ-ММ-ДД или '') — тексты старой бегущей строки (оставлены для истории)
TICKER = [
    ('alinovym', 'AliExpress: до −70% на первый заказ для новых покупателей', ''),
    ('amazonofertas', 'Скидки дня на Amazon Испании — каждый день новые', ''),
    ('simbye', 'eSIM для поездок −15% по промокоду KALMYKOV', ''),
]
# 13.12.2026 (второй дизайнерский проход): красная бегущая строка заменена спокойными промокарточками.
# Скидки и ссылки те же. Карточка с датой «до» прячется сама после этой даты.
# (ключ /go, класс, фото, до какой даты, {язык: (надзаголовок, заголовок, подпись, кнопка)})
PROMOS = [
    ('amazonofertas', 'kp-amz', 'photo-1607082349566-187342175e2f', '', {
        'ru': ('Amazon <i>España</i>', 'Скидки дня на Amazon Испании', 'Каждый день новые предложения, доставка по Испании', 'Смотреть'),
        'en': ('Amazon <i>España</i>', 'Amazon Spain deals of the day', 'New offers every day, delivery across Spain', 'View deals'),
        'es': ('Amazon <i>España</i>', 'Ofertas del día de Amazon España', 'Nuevas ofertas cada día, envío a toda España', 'Ver ofertas')}),
    ('alinovym', 'kp-ali', 'photo-1607082348824-0a96f2a4b9da', '', {
        'ru': ('AliExpress', 'До −70% на первый заказ', 'Скидка для тех, кто ещё не покупал на AliExpress', 'Получить'),
        'en': ('AliExpress', 'Up to −70% on your first order', 'For customers who have never ordered on AliExpress', 'Get it'),
        'es': ('AliExpress', 'Hasta −70 % en tu primer pedido', 'Para quien aún no ha comprado en AliExpress', 'Obtener')}),
    # 16.12.2026: коды Amazon для аудитории до 20.12 (карточки прячутся сами после даты)
    ('anker', 'kp-amz', 'photo-1609091839311-d5365f9ff1c5', '2026-12-20', {
        'ru': ('Amazon <i>· до 20 декабря</i>', 'Anker −10% по коду ANKER10', 'Пауэрбанки, наушники и зарядки, код вводится при оплате', 'Смотреть'),
        'en': ('Amazon <i>· until 20 Dec</i>', 'Anker −10% with code ANKER10', 'Power banks, earbuds and chargers, enter the code at checkout', 'View'),
        'es': ('Amazon <i>· hasta el 20 dic</i>', 'Anker −10 % con el código ANKER10', 'Powerbanks, auriculares y cargadores, código al pagar', 'Ver')}),
    ('medicube', 'kp-amz', 'photo-1596462502278-27bfdc403348', '2026-12-20', {
        'ru': ('Amazon <i>· до 20 декабря</i>', 'Medicube −15% по коду ESMEDICUBE15', 'Корейская косметика, код вводится при оплате', 'Смотреть'),
        'en': ('Amazon <i>· until 20 Dec</i>', 'Medicube −15% with code ESMEDICUBE15', 'Korean skincare, enter the code at checkout', 'View'),
        'es': ('Amazon <i>· hasta el 20 dic</i>', 'Medicube −15 % con el código ESMEDICUBE15', 'Cosmética coreana, código al pagar', 'Ver')}),
    # 13.12.2026 (Евгений): eSIM на главной хватает в «Поездках», здесь — маячок V-16 (обязателен в машине с 2026)
    ('v16', 'kp-esim', 'photo-1494976388531-d1058494cdd8', '', {
        'ru': ('Для машины <i>· Amazon</i>', 'Маячок V-16 вместо треугольников', 'С 2026 года в машине нужен подключённый маячок V-16', 'Выбрать'),
        'en': ('For the car <i>· Amazon</i>', 'V16 warning light instead of triangles', 'A connected V16 light is required in Spain since 2026', 'Choose'),
        'es': ('Para el coche <i>· Amazon</i>', 'Baliza V16 en lugar de triángulos', 'Desde 2026 la baliza V16 conectada es obligatoria', 'Elegir')}),
]
TICK_LABEL = {'ru': 'Скидки сейчас', 'en': 'Deals now', 'es': 'Ofertas ahora'}


def ticker(lang='ru'):
    """Промокарточки над витриной магазинов (имя функции прежнее — его зовут сборщики EN/ES)."""
    import datetime
    today = datetime.date.today().isoformat()
    src = 'tick' if lang == 'ru' else 'tick_' + lang
    cards = ''
    for k, cls, ph, until, tx in PROMOS:
        if until and until < today: continue
        eye, t, sub, go = tx.get(lang, tx['ru'])
        cards += ('<a class="kp %s" href="/go/%s?src=%s" target="_blank" rel="sponsored noopener"%s>'
                  '<span class="kp-ph" style="background-image:url(%s)" aria-hidden="true"></span>'
                  '<span class="kp-tx"><span class="kp-k">%s</span><b class="kp-t">%s</b><span class="kp-s">%s</span></span>'
                  '<span class="kp-go">%s →</span></a>') % (cls, k, src, (' data-until="%s"' % until) if until else '',
                                                           html.escape(U % (ph, 160, 160)), eye, t, html.escape(sub), html.escape(go))
    js = ('<script>(function(){var d=new Date().toISOString().slice(0,10);document.querySelectorAll(".kp[data-until]").forEach(function(a){if(a.dataset.until<d)a.remove()})})()</script>')
    return '<div class="kp-row" aria-label="%s">%s</div>%s' % (TICK_LABEL[lang], cards, js)


def card(k, sec, t, sub, ph, src='home'):
    lx = DEAL_X.get(src.rsplit('_', 1)[-1], {})
    deal = ('<span class="deal">%s</span>' % html.escape(lx.get(k, DEAL[k]))) if k in DEAL else ''
    return ('<a href="/go/%s?src=%s" target="_blank" rel="sponsored noopener" data-k="%s"%s>%s<span class="fire" style="background-image:url(%s)"></span>'
            '<span><b>%s</b><br>%s</span></a>' % (k, src, k, ' data-pin' if k in PIN else '', deal, html.escape(U % (ph, 120, 120)), html.escape(t), html.escape(sub)))


def mag(n):
    m = 'магазин' if n % 10 == 1 and n % 100 != 11 else ('магазина' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'магазинов')
    return '%d %s' % (n, m)


def serv(n):   # 22.12.2026: «44 магазина и сервиса», было «и сервисов»
    return mag(n) + ' и ' + ('сервис' if n % 10 == 1 and n % 100 != 11 else ('сервиса' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'сервисов'))


def home_block():
    n = len(SHOP)
    cards = '\n'.join(card(*s) for s in SHOP)
    return ('<!--shop--><section class="trip" aria-labelledby="h-shop" style="margin-top:16px"><div class="trip-h"><div><p class="kg-eye">Покупки</p>'
            '<h2 id="h-shop">Покупки в Испании дешевле</h2><p class="lead">Техника, одежда, подарки и всё для дома. Магазины, которыми удобно пользоваться в Испании</p></div>'
            '<a class="allsv" href="/pokupki/"><span>Все %s</span><span class="arr">➜</span></a></div>@@TICK@@'
            '<div class="promo" id="shop" data-max="10" data-max-m="6" data-rotate="week">\n%s\n</div>'
            '<a class="trip-all" href="/pokupki/"><span></span><span><b>Все %s →</b><small>Техника, одежда, AliExpress, подарки, питомцы, всё для дома и машины</small></span></a>'
            '<p class="trip-n">Реклама. Партнёрские ссылки — для вас цена как на сайте магазина</p></section><!--/shop-->' % (mag(n), cards.replace('%', '%%'), mag(n))).replace('%%', '%').replace('@@TICK@@', ticker())


def catalog_page():
    items = ''.join(
        '<a class="it" href="/go/%s?src=katalog-pokupki" target="_blank" rel="sponsored noopener"><span class="ph" style="background-image:url(%s)"></span><i>%s</i><b>%s</b><span>%s</span></a>'
        % (k, html.escape(U % (ph, 480, 270)), html.escape(sec), html.escape(t), html.escape(sub)) for k, sec, t, sub, ph in SHOP)
    body = '<div class="shg">%s</div>' % items
    nav = ''
    n = len(SHOP)
    return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Покупки в Испании дешевле — {serv(n)} | Kalmykov Group</title>
<meta name="description" content="Магазины, которыми удобно пользоваться в Испании: техника, одежда, AliExpress со склада в Испании, подарки, питомцы, всё для дома и машины. Подборка Kalmykov Group">
<link rel="canonical" href="https://kalmykovgroup.com/pokupki/">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#101F3B">
<link rel="stylesheet" href="/kg-pages.css?v=1">
<style>
.w{{max-width:1240px;margin:0 auto}} .hero h1{{margin:0 0 6px}}
.shs{{margin:0 0 22px;scroll-margin-top:70px}} .shs h2{{margin:0 0 12px;font-size:20px}}
.shg{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}}
.shg .it{{display:flex;flex-direction:column;background:#fff;border:1px solid #E3E8EF;border-radius:14px;overflow:hidden;text-decoration:none;color:#5D6B80;box-shadow:0 1px 2px rgba(16,31,59,.04),0 8px 24px rgba(16,31,59,.05);transition:transform .2s,box-shadow .2s}}
.shg .it:hover{{transform:translateY(-2px);box-shadow:0 2px 6px rgba(16,31,59,.06),0 16px 36px rgba(16,31,59,.10)}}
.shg .ph{{display:block;aspect-ratio:16/9;background:#E8ECF2 center/cover no-repeat}}
.shg i{{display:block;padding:12px 14px 0;font:700 11px/1 Manrope,sans-serif;letter-spacing:.08em;text-transform:uppercase;font-style:normal;color:#8A6A1E}}
.shg b{{display:block;padding:6px 14px 2px;color:#101F3B;font-size:16px;line-height:1.35}}
.shg .it>span:last-child{{display:block;padding:0 14px 14px;font-size:14px;line-height:1.45}}
.note{{font-size:12.5px;color:#718096;margin-top:18px}}
</style></head>
<body><div class="w"><a class="back" href="/">← На главную</a>
<div class="hero"><h1>Покупки в Испании дешевле</h1><p>{serv(n)}, которыми удобно пользоваться в Испании. Все ссылки проверены, цена как на сайте самого магазина</p></div>
{body}
<p class="note">Реклама. Партнёрские ссылки — для вас цена как на сайте магазина, а мы получаем небольшой процент</p>
</div></body></html>
'''


def main():
    p = SITE / 'index.html'
    s = p.read_text(encoding='utf-8')
    s2 = re.sub(r'<!--shop-->.*?<!--/shop-->', lambda m: home_block(), s, count=1, flags=re.S)
    if s2 == s and '<!--shop-->' not in s: pass   # на новой главной блок ставит glavnaya_intl.ru_blok; 22.12.2026: раньше тут скрипт падал, и /pokupki/ не обновлялась
    p.write_text(s2, encoding='utf-8')
    import glavnaya_intl; glavnaya_intl.ru_blok()   # 29.12.2026: магазины на новой главной
    d = SITE / 'pokupki'; d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(catalog_page(), encoding='utf-8')
    sm = SITE / 'sitemap.xml'; t = sm.read_text(encoding='utf-8')
    if '/pokupki/' not in t:
        t = t.replace('</urlset>', '<url><loc>https://kalmykovgroup.com/pokupki/</loc></url>\n</urlset>'); sm.write_text(t, encoding='utf-8')
    # украинские подписи с числом магазинов — сами под текущее число (для tools/ua_build.py)
    import json
    n = len(SHOP); uj = SITE / '_i18n' / 'ua.json'; d = json.loads(uj.read_text(encoding='utf-8'))
    um = 'магазин' if n % 10 == 1 and n % 100 != 11 else ('магазини' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'магазинів')
    d['Все ' + mag(n)] = 'Усі %d %s' % (n, um)
    d['Все %s →' % mag(n)] = 'Усі %d %s →' % (n, um)
    d['Все %s →' % serv(n)] = 'Усі %d %s та сервіси →' % (n, um)
    # 22.12.2026: заголовок и строка страницы /pokupki/ua — тоже сами под текущее число (раньше после каждого нового магазина оставались по-русски)
    d['Покупки в Испании дешевле — %s | Kalmykov Group' % serv(n)] = 'Покупки в Іспанії дешевше — %d %s та сервіси | Kalmykov Group' % (n, um)
    d['%s, которыми удобно пользоваться в Испании. Все ссылки проверены, цена как на сайте самого магазина' % serv(n)] = '%d %s та сервіси, якими зручно користуватися в Іспанії. Усі посилання перевірені, ціна як на сайті самого магазину' % (n, um)
    uj.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    for lang in INTL:
        dd = SITE / INTL[lang]['dir'].strip('/'); dd.mkdir(parents=True, exist_ok=True)
        (dd / 'index.html').write_text(intl_catalog_page(lang), encoding='utf-8')
        t = sm.read_text(encoding='utf-8'); loc = 'https://kalmykovgroup.com' + INTL[lang]['dir']
        if loc not in t: sm.write_text(t.replace('</urlset>', '<url><loc>%s</loc></url>\n</urlset>' % loc), encoding='utf-8')
    missing = [k for k, *_ in SHOP if k not in SHOP_X]
    if missing: print('ВНИМАНИЕ: нет перевода EN/ES для', missing)
    print('покупки: %d магазинов, главная и /pokupki/ обновлены' % len(SHOP))


if __name__ == '__main__':
    main()
    # 29.12.2026: сборка магазинов теряла счётчики, согласие на cookies и «Наверх» — возвращаем сразу
    import beacon, naverh, ga; beacon.add_all(); naverh.add_all(); ga.add_all()
    try:  # единый вид страниц (шапка, стиль) — tools/kg_v2.py
        import kg_v2; kg_v2.run_all()
    except Exception as e: print('kg_v2:', e)

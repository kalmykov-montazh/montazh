#!/usr/bin/env python3
"""Страница «Цены в Валенсии» на 4 языках, один постоянный адрес, обновляется каждый месяц (решение Евгения 17.12 и 22.12.2026).
Данные: sait/_i18n/ceny_valensiya.json (робот tools/ceny_snyat.py + руками rent, now.*). Тексты и таблицы — здесь. Готовые .md руками не править.
До DATA_VYHODA страницы не создаются. Вызывается в начале polezno_build.main() и intl_build.main()."""
import datetime, json, sys
from pathlib import Path
from zoneinfo import ZoneInfo
SAIT = Path(__file__).resolve().parent.parent / 'sait'
DATA_VYHODA = '2026-12-26'
KUDA = {'ru': SAIT / 'polezno/_src/tseny-v-valensii.md', 'ua': SAIT / 'polezno/_src_ua/tseny-v-valensii.md',
        'en': SAIT / 'en/_src/valencia-cost-of-living-prices.md', 'es': SAIT / 'es/_src/precios-en-valencia-coste-de-vida.md'}
MES = {'ru': 'январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь', 'ua': 'січень лютий березень квітень травень червень липень серпень вересень жовтень листопад грудень',
       'en': 'January February March April May June July August September October November December', 'es': 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'}
EDA = {'milk': ('Молоко, 1 л', 'Молоко, 1 л', 'Milk, 1 litre', 'Leche, 1 l'), 'eggs': ('Яйца L, 12 штук', 'Яйця L, 12 штук', 'Eggs, size L, 12', 'Huevos L, 12 unidades'),
       'bread': ('Багет 250 г', 'Багет 250 г', 'Baguette, 250 g', 'Barra de pan, 250 g'), 'oil': ('Оливковое масло extra, 1 л', 'Оливкова олія extra, 1 л', 'Extra virgin olive oil, 1 litre', 'Aceite de oliva virgen extra, 1 l'),
       'rice': ('Рис, 1 кг', 'Рис, 1 кг', 'Rice, 1 kg', 'Arroz, 1 kg'), 'chicken': ('Куриное филе, 1 кг', 'Куряче філе, 1 кг', 'Chicken breast, 1 kg', 'Pechuga de pollo, 1 kg'),
       'potatoes': ('Картошка, 1 кг', 'Картопля, 1 кг', 'Potatoes, 1 kg', 'Patatas, 1 kg'), 'tomatoes': ('Помидоры, 1 кг', 'Помідори, 1 кг', 'Tomatoes, 1 kg', 'Tomates, 1 kg'),
       'bananas': ('Бананы, 1 кг', 'Банани, 1 кг', 'Bananas, 1 kg', 'Bananas, 1 kg'), 'coffee': ('Кофе молотый, 250 г', 'Кава мелена, 250 г', 'Ground coffee, 250 g', 'Café molido, 250 g'),
       'water': ('Вода, 6 л', 'Вода, 6 л', 'Water, 6 litres', 'Agua, 6 l')}
RYBA = {'bream': ('Дорада', 'Дорада', 'Sea bream', 'Dorada'), 'bass': ('Сибас', 'Сибас', 'Sea bass', 'Lubina'), 'cod': ('Треска целая', 'Тріска ціла', 'Whole cod', 'Bacalao entero'),
        'salmon': ('Лосось целиком', 'Лосось цілий', 'Whole salmon', 'Salmón entero'), 'salmon_cut': ('Лосось кусками', 'Лосось шматками', 'Salmon in pieces', 'Salmón en rodajas'), 'shrimp': ('Креветки варёные', 'Креветки варені', 'Cooked prawns', 'Gambas cocidas')}
L = {'ru': 0, 'ua': 1, 'en': 2, 'es': 3}


def chislo(l, v, z=2):
    s = f'{v:,.{z}f}'
    return s if l == 'en' else s.replace(',', ' ').replace('.', ',')
def evro(l, v, z=2): return ('€' + chislo(l, v, z)) if l == 'en' else chislo(l, v, z) + ' €'
def mesn(l, m, god=True):
    a = MES[l].split()[int(m[5:]) - 1]; return f'{a} de {m[:4]}' if god and l == 'es' else f'{a} {m[:4]}' if god else a
def den(l, d):
    y, m, dd = d.split('-'); R = {'ru': 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря', 'ua': 'січня лютого березня квітня травня червня липня серпня вересня жовтня листопада грудня'}
    n = (R.get(l) or MES[l]).split()[int(m) - 1]; return f'{int(dd)} de {n} de {y}' if l == 'es' else f'{int(dd)} {n} {y}'


def tekst(l, D):
    i, M, N = L[l], D['months'], D['now']; T = lambda *a: a[i]
    pos = lambda k: [m for m in sorted(M, reverse=True) if M[m].get(k)]
    mf = pos('food')[:3][::-1]; mr = pos('rent')[:3][::-1]; mp = pos('power')[:3][::-1]; mg = pos('fuel')[:3][::-1]
    m = mf[-1]; r = M[mr[-1]]['rent']; F = M[m]['food']; korz = sum(F.values()); kv60, kv80 = r * 60, r * 80
    itogo = kv60 + N['bill'] + 2 * N['suma'] + N['groceries']
    god = m[:4] if m[5:] != '12' else str(int(m[:4]) + 1)
    title = T(f'Цены в Валенсии {god}: аренда, продукты, свет{", бензин" if mg else ""} и проезд', f'Ціни у Валенсії {god}: оренда, продукти, світло{", бензин" if mg else ""} і проїзд',
              f'Cost of living in Valencia {god}: rent, food, electricity and transport prices', f'Precios en Valencia {god}: alquiler, comida, luz{", gasolina" if mg else ""} y transporte')
    desc = T(f'Сколько стоит жизнь в Валенсии сейчас. Живые цены на аренду, продукты в Mercadona, свет и проезд, обновляем каждый месяц. Последняя проверка {den(l, D["updated"])}',
             f'Скільки коштує життя у Валенсії зараз. Живі ціни на оренду, продукти в Mercadona, світло і проїзд, оновлюємо щомісяця. Остання перевірка {den(l, D["updated"])}',
             f'What life in Valencia costs right now: rent by district, Mercadona food prices, electricity and transport. Updated every month, last checked {den(l, D["updated"])}',
             f'Cuánto cuesta vivir en Valencia ahora: alquiler por distritos, comida en Mercadona, luz y transporte. Actualizado cada mes, última revisión el {den(l, D["updated"])}')
    src = '; '.join(['Idealista | https://www.idealista.com/sala-de-prensa/informes-precio-vivienda/alquiler/comunitat-valenciana/valencia-provincia/valencia/', 'Fotocasa | https://www.fotocasa.es/es/alquiler/viviendas/valencia-capital/todas-las-zonas/l',
                     'Mercadona | https://tienda.mercadona.es/', 'Red Eléctrica (PVPC) | https://www.ree.es/es/datos/mercados', 'Metrovalencia | https://www.metrovalencia.es/es/nuestras-tarifas-temporales/', 'Hostelería de España y Edenred, menú del día 2026 | https://www.que.es/2026/11/30/precio-menu-del-dia-2026/'])
    h = [f'title: {title}']
    if l == 'ru': h.append('ua_title: ' + f'Ціни у Валенсії {god}: оренда, продукти, світло{", бензин" if mg else ""} і проїзд')
    h += [f'description: {desc}']
    if l != 'ua': h += [f'date: {DATA_VYHODA}', f'updated: {max(DATA_VYHODA, D["updated"])}', 'tema: ' + T('Валенсия', '', 'Living in Valencia', 'Vivir en Valencia')]
    if l in ('en', 'es'): h += ['kind: guide', 'cta: hotels, car', 'alt_ru: tseny-v-valensii', 'alt_es: precios-en-valencia-coste-de-vida' if l == 'en' else 'alt_en: valencia-cost-of-living-prices']
    if l == 'ru': h += ['alt_en: valencia-cost-of-living-prices', 'alt_es: precios-en-valencia-coste-de-vida']
    if l != 'ua': h.append('sources: ' + src)
    b = []
    b += [T(f'Квартира в 60 метров в Валенсии сдаётся в среднем за {evro(l, kv60, 0)} в месяц, а корзина из 11 простых продуктов в Mercadona стоит {evro(l, korz)}. Двоим с арендой, светом, едой и проездом нужно около {evro(l, round(itogo, -1), 0)} в месяц, если готовить дома.',
            f'Квартира на 60 метрів у Валенсії здається в середньому за {evro(l, kv60, 0)} на місяць, а кошик з 11 простих продуктів у Mercadona коштує {evro(l, korz)}. Двом з орендою, світлом, їжею і проїздом потрібно близько {evro(l, round(itogo, -1), 0)} на місяць, якщо готувати вдома.',
            f'A 60 m² flat in Valencia is advertised at about {evro(l, kv60, 0)} a month on average, and a basket of 11 everyday foods at Mercadona costs {evro(l, korz)}. A couple who cook at home need roughly {evro(l, round(itogo, -1), 0)} a month for rent, electricity, food and transport.',
            f'Un piso de 60 m² en Valencia se anuncia de media por unos {evro(l, kv60, 0)} al mes, y una cesta de 11 productos básicos en Mercadona cuesta {evro(l, korz)}. Una pareja que cocina en casa necesita unos {evro(l, round(itogo, -1), 0)} al mes para alquiler, luz, comida y transporte.'), '',
          T('Мы собираем одни и те же цены каждый месяц и дописываем их в таблицы. Так видно, что подорожало, а что подешевело.', 'Ми збираємо ті самі ціни щомісяця і дописуємо їх у таблиці. Так видно, що подорожчало, а що подешевшало.',
            'We record the same prices every month and add them to the tables, so you can see what went up and what went down.', 'Anotamos los mismos precios cada mes y los añadimos a las tablas, así se ve qué sube y qué baja.'), '',
          '## ' + T('Сколько нужно на месяц вдвоём', 'Скільки потрібно на місяць удвох', 'What a couple spends in a month', 'Cuánto gasta una pareja al mes'), '',
          T('| Что | В месяц |', '| Що | На місяць |', '| Item | Per month |', '| Gasto | Al mes |'),
          f'| {T("Аренда 60 м²", "Оренда 60 м²", "Rent, 60 m²", "Alquiler, 60 m²")} | {evro(l, kv60, 0)} |', f'| {T("Свет", "Світло", "Electricity", "Luz")} | {evro(l, N["bill"], 0)} |',
          f'| {T("Продукты", "Продукти", "Groceries", "Comida")} | {evro(l, N["groceries"], 0)} |', f'| {T("Два проездных", "Два проїзні", "Two transport passes", "Dos abonos de transporte")} | {evro(l, 2 * N["suma"], 0)} |',
          f'| {T("**Всего**", "**Усього**", "**Total**", "**Total**")} | **{evro(l, itogo, 0)}** |', '',
          T('Продукты и свет здесь средние по Испании на одну семью, поэтому у вас может выйти иначе. Интернет, вода, кафе и машина сюда не вошли.', 'Продукти і світло тут середні по Іспанії на одну родину, тому у вас може вийти інакше. Інтернет, вода, кафе і машина сюди не увійшли.',
            'Groceries and electricity are Spanish averages per household, so your own figure may differ. Internet, water, eating out and a car are not included.', 'La comida y la luz son medias españolas por hogar, así que tu cifra puede variar. No incluye internet, agua, restaurantes ni coche.'), '']
    b += ['## ' + T('Аренда квартиры', 'Оренда квартири', 'Rent', 'Alquiler'), '', '| ' + ' | '.join([T('За месяц', 'За місяць', 'Month', 'Mes'), T('За 1 м²', 'За 1 м²', 'Per m²', 'Por m²'), T('60 м²', '60 м²', '60 m²', '60 m²'), T('80 м²', '80 м²', '80 m²', '80 m²')]) + ' |']
    b += [f'| {mesn(l, x)} | {evro(l, M[x]["rent"], 1)} | {evro(l, M[x]["rent"] * 60, 0)} | {evro(l, M[x]["rent"] * 80, 0)} |' for x in mr] + ['']
    b += [T(f'Это цены из объявлений на Idealista. У Fotocasa за тот же ноябрь вышло {evro(l, N["rent_fotocasa"])} за метр, потому что у каждого сайта свои объявления. В договоре цена может быть ниже.', f'Це ціни з оголошень на Idealista. У Fotocasa за той самий листопад вийшло {evro(l, N["rent_fotocasa"])} за метр, бо у кожного сайту свої оголошення. У договорі ціна може бути нижчою.',
            f'These are asking prices on Idealista. Fotocasa came out at {evro(l, N["rent_fotocasa"])} per m² for November, because each site has its own listings. The price in a signed contract can be lower.', f'Son precios de los anuncios de Idealista. Fotocasa da {evro(l, N["rent_fotocasa"])} por m² en noviembre, porque cada portal tiene sus propios anuncios. El precio del contrato puede ser menor.'), '',
          '### ' + T('По районам', 'По районах', 'By district', 'Por distritos') + ', ' + mesn(l, N['district_month']), '', T('| Район | За 1 м² | Квартира 60 м² |', '| Район | За 1 м² | Квартира 60 м² |', '| District | Per m² | 60 m² flat |', '| Distrito | Por m² | Piso de 60 m² |')]
    b += [f'| {n} | {evro(l, v, 1)} | {evro(l, v * 60, 0)} |' for n, v in N['districts']] + ['']
    link = {'ru': '/polezno/skolko-deneg-nuzhno-chtoby-zaehat-v-kvartiru-valensiya', 'ua': '/polezno/ua/skolko-deneg-nuzhno-chtoby-zaehat-v-kvartiru-valensiya', 'en': '/en/guides/upfront-cost-renting-flat-valencia', 'es': '/es/guias/cuanto-dinero-para-entrar-piso-alquiler-valencia'}[l]
    b += [T(f'Кроме первого месяца понадобятся гарантия и иногда дополнительные деньги. Подробный расчёт есть в статье [сколько денег нужно, чтобы заехать в квартиру]({link}).', f'Крім першого місяця знадобляться гарантія та інколи додаткові гроші. Докладний розрахунок є у статті [скільки грошей потрібно, щоб заїхати у квартиру]({link}).',
            f'On top of the first month you pay a deposit and sometimes an extra guarantee. The full sum is in our guide to [the money you need upfront]({link}).', f'Además del primer mes se paga la fianza y a veces una garantía extra. El cálculo completo está en la guía sobre [cuánto dinero necesitas para entrar]({link}).'), '']
    b += ['## ' + T('Продукты в Mercadona', 'Продукти в Mercadona', 'Food at Mercadona', 'Comida en Mercadona'), '', f'| {T("Товар", "Товар", "Product", "Producto")} | ' + ' | '.join(mesn(l, x) for x in mf) + ' |']
    b += [f'| {EDA[k][i]} | ' + ' | '.join(evro(l, M[x]['food'][k]) if k in M[x]['food'] else '–' for x in mf) + ' |' for k in EDA]
    b += [f'| **{T("Вся корзина", "Увесь кошик", "Whole basket", "Cesta completa")}** | ' + ' | '.join(f'**{evro(l, sum(M[x]["food"].values()))}**' for x in mf) + ' |', '',
          T('Берём интернет-магазин Mercadona для Валенсии и марку Hacendado, где она есть. В самом магазине цена может немного отличаться.', 'Беремо інтернет-магазин Mercadona для Валенсії і марку Hacendado, де вона є. У самому магазині ціна може трохи відрізнятися.',
            'Prices come from the Mercadona online shop for Valencia, using its own Hacendado brand where there is one. Shelf prices can be slightly different.', 'Son precios de la tienda online de Mercadona para Valencia, con la marca Hacendado cuando existe. En la tienda física puede haber pequeñas diferencias.'), '']
    if len(mf) > 1:
        a, z = M[mf[-2]]['food'], M[mf[-1]]['food']; d = [(k, z[k] - a[k]) for k in EDA if k in a and k in z and abs(z[k] - a[k]) >= .01]
        b += [(T('За месяц изменилось: ', 'За місяць змінилося: ', 'Changes over the month: ', 'Cambios en un mes: ') + '; '.join(f'{EDA[k][i]} {"+" if v > 0 else "−"}{evro(l, abs(v))}' for k, v in d)) if d else T('За месяц ни одна цена не изменилась', 'За місяць жодна ціна не змінилася', 'No price changed over the month', 'Ningún precio cambió en un mes'), '']
    ry = pos('fish')
    if ry:
        x = ry[0]; b += [f'### {T("Рыбный отдел", "Рибний відділ", "Fish counter", "Pescadería")}, {mesn(l, x)}', '', T('| Рыба | За 1 кг |', '| Риба | За 1 кг |', '| Fish | Per kg |', '| Pescado | Por kg |')] + [f'| {RYBA[k][i]} | {evro(l, v)} |' for k, v in M[x]['fish'].items()] + ['',
            T('Эти цены мы сфотографировали на ценниках в Mercadona в Валенсии. Лосось целиком почти вдвое дешевле нарезанного, и продавец разделает его бесплатно.', 'Ці ціни ми сфотографували на цінниках у Mercadona у Валенсії. Лосось цілий майже вдвічі дешевший за нарізаний, і продавець розбере його безкоштовно.',
              'We photographed these price tags in a Mercadona in Valencia. Whole salmon costs almost half as much as cut salmon, and the counter staff will cut it for you.', 'Son precios que fotografiamos en una Mercadona de Valencia. El salmón entero cuesta casi la mitad que en rodajas, y en el mostrador te lo cortan.').replace(' бесплатно', '').replace(' безкоштовно', ''), '']
    b += ['## ' + T('Свет', 'Світло', 'Electricity', 'Luz'), '', f'| {T("Месяц", "Місяць", "Month", "Mes")} | {T("За 1 кВт·ч без налогов", "За 1 кВт·год без податків", "Per kWh before tax", "Por kWh sin impuestos")} |'] + [f'| {mesn(l, x)} | {evro(l, M[x]["power"], 3)} |' for x in mp] + ['',
          T(f'Это регулируемый тариф PVPC, средняя за все часы. Текущий месяц считаем по прошедшим дням. Обычный счёт за ноябрь 2026 вышел {evro(l, N["bill"])} по расчёту OCU, это самый дорогой месяц с сентября 2022 года.', f'Це регульований тариф PVPC, середня за всі години. Поточний місяць рахуємо за днями, що минули. Звичайний рахунок за листопад 2026 вийшов {evro(l, N["bill"])} за розрахунком OCU, це найдорожчий місяць з вересня 2022 року.',
            f'This is the regulated PVPC tariff, averaged over all hours. The current month covers the days so far. A typical bill for November 2026 came to {evro(l, N["bill"])} according to OCU, the highest since September 2022.', f'Es la tarifa regulada PVPC, media de todas las horas. El mes en curso cuenta los días transcurridos. La factura tipo de noviembre de 2026 fue de {evro(l, N["bill"])} según la OCU, la más alta desde septiembre de 2022.'), '']
    if mg: b += ['## ' + T('Бензин и дизель', 'Бензин і дизель', 'Petrol and diesel', 'Gasolina y diésel'), '', f'| {T("Месяц", "Місяць", "Month", "Mes")} | {T("Бензин 95", "Бензин 95", "Petrol 95", "Gasolina 95")} | {T("Дизель", "Дизель", "Diesel", "Diésel")} |'] + [f'| {mesn(l, x)} | {evro(l, M[x]["fuel"]["petrol"], 3)} | {evro(l, M[x]["fuel"]["diesel"], 3)} |' for x in mg] + ['',
          T('Средняя цена литра по заправкам города, данные Министерства экологического перехода.', 'Середня ціна літра на заправках міста, дані Міністерства екологічного переходу.', 'Average price per litre at filling stations in the city, from the Ministry for the Ecological Transition.', 'Precio medio por litro en las gasolineras de la ciudad, datos del Ministerio para la Transición Ecológica.'), '']
    b += ['## ' + T('Проезд и обед в кафе', 'Проїзд і обід у кафе', 'Transport and eating out', 'Transporte y menú del día'), '',
          T('| Что | Сколько |', '| Що | Скільки |', '| Item | Price |', '| Concepto | Precio |'),
          f'| {T("SUMA 10, 10 поездок по городу", "SUMA 10, 10 поїздок містом", "SUMA 10, ten city trips", "SUMA 10, diez viajes, una zona")} | {evro(l, N["suma10"])} |', f'| {T("SUMA на месяц, одна зона", "SUMA на місяць, одна зона", "SUMA monthly, one zone", "SUMA mensual, una zona")} | {evro(l, N["suma"])} |',
          f'| {T("Обед menú del día, среднее по региону", "Обід menú del día, середнє по регіону", "Menú del día, regional average", "Menú del día, media de la Comunitat")} | {evro(l, N["menu"])} |', '',
          T(f'Проезд указан со скидкой, которая действует до 31 декабря 2026 года. Без неё SUMA 10 стоит {evro(l, N["suma10_full"], 0)}, а месяц {evro(l, N["suma_full"], 0)}. На 2027 год скидки обещают сохранить, поэтому цену мы проверим в январе.', f'Проїзд вказаний зі знижкою, яка діє до 31 грудня 2026 року. Без неї SUMA 10 коштує {evro(l, N["suma10_full"], 0)}, а місяць {evro(l, N["suma_full"], 0)}. На 2027 рік знижки обіцяють зберегти, тому ціну ми перевіримо в січні.',
            f'Transport prices include the discount valid until 31 December 2026. Without it SUMA 10 costs {evro(l, N["suma10_full"], 0)} and the monthly pass {evro(l, N["suma_full"], 0)}. The discounts are due to continue in 2027, and we will check the price in January.', f'El transporte incluye el descuento vigente hasta el 31 de diciembre de 2026. Sin él, SUMA 10 cuesta {evro(l, N["suma10_full"], 0)} y el mensual {evro(l, N["suma_full"], 0)}. Está previsto mantener los descuentos en 2027 y revisaremos el precio en enero.') if N.get('suma_do', '2026-12-31') >= D['updated'] else '', '']
    b += ['## ' + T('Частые вопросы', 'Часті питання', 'Frequently asked questions', 'Preguntas frecuentes'), '',
          '### ' + T('Сколько денег нужно на жизнь в Валенсии?', 'Скільки грошей потрібно на життя у Валенсії?', 'How much money do you need to live in Valencia?', '¿Cuánto dinero hace falta para vivir en Valencia?'), '',
          T(f'Паре, которая снимает 60 метров и готовит дома, нужно около {evro(l, round(itogo, -1), 0)} в месяц без интернета, воды, кафе и машины.', f'Парі, яка знімає 60 метрів і готує вдома, потрібно близько {evro(l, round(itogo, -1), 0)} на місяць без інтернету, води, кафе і машини.', f'A couple renting 60 m² and cooking at home need about {evro(l, round(itogo, -1), 0)} a month before internet, water, eating out and a car.', f'Una pareja que alquila 60 m² y cocina en casa necesita unos {evro(l, round(itogo, -1), 0)} al mes, sin contar internet, agua, restaurantes ni coche.'), '',
          '### ' + T('Где в Валенсии дешевле снимать?', 'Де у Валенсії дешевше знімати?', 'Which district of Valencia is cheapest to rent in?', '¿Qué distrito de Valencia es más barato para alquilar?'), '',
          T(f'По данным Idealista, дешевле всего метр в Патрайше, {evro(l, N['districts'][-1][1], 1)}, а дороже всего в старом центре, {evro(l, N['districts'][0][1], 1)}.', f'За даними Idealista, найдешевший метр у Патрайші, {evro(l, N['districts'][-1][1], 1)}, а найдорожчий у старому центрі, {evro(l, N['districts'][0][1], 1)}.', f'According to Idealista, Patraix is the cheapest at {evro(l, N['districts'][-1][1], 1)} per m² and the old town, Ciutat Vella, is the most expensive at {evro(l, N['districts'][0][1], 1)}.', f'Según Idealista, el más barato es Patraix, con {evro(l, N['districts'][-1][1], 1)} por m², y el más caro Ciutat Vella, con {evro(l, N['districts'][0][1], 1)}.'), '',
          '### ' + T('Как часто обновляется страница?', 'Як часто оновлюється сторінка?', 'How often is this page updated?', '¿Cada cuánto se actualiza esta página?'), '',
          T(f'Раз в месяц, в первых числах. Последняя проверка была {den(l, D["updated"])}.', f'Раз на місяць, у перших числах. Остання перевірка була {den(l, D["updated"])}.', f'Once a month, in the first few days. The last check was on {den(l, D["updated"])}.', f'Una vez al mes, en los primeros días. La última revisión fue el {den(l, D["updated"])}.'), '',
          T('Эти цифры можно брать себе на сайт или в статью, просто поставьте ссылку на эту страницу', 'Ці цифри можна брати собі на сайт або в статтю, просто поставте посилання на цю сторінку', 'You are welcome to use these figures on your site or in an article with a link to this page', 'Puedes usar estos datos en tu web o en un artículo con un enlace a esta página')]
    return '\n'.join(h) + '\n---\n' + '\n'.join(b).strip() + '\n'


def sobrat(proba=False):
    if not proba and datetime.datetime.now(ZoneInfo('Europe/Madrid')).date().isoformat() < DATA_VYHODA: return False
    D = json.loads((SAIT / '_i18n/ceny_valensiya.json').read_text(encoding='utf-8'))
    for l, p in KUDA.items():
        if proba: p = Path('/tmp/ceny') / f'{l}.md'; p.parent.mkdir(exist_ok=True)
        p.write_text(tekst(l, D), encoding='utf-8')
    return True


if __name__ == '__main__': print('цены:', sobrat('--proba' in sys.argv))

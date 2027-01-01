#!/usr/bin/env python3
"""Страница «Год в Испании»: расчёт учебного года и одна заявка в школу, 4 языка. Решение Евгения 01.01.2027.
Рамка, шапка и подвал — shkoly_build.ramka, вид — sait/zayavki.css. Заявку принимает sait/functions/p/shkola-zayavka.js, сервер не менялся:
школа espanole требует телефон, aip — почту и дату рождения. Срок, жильё и «пишет родитель» уходят в комментарий.
Цифры: курс — прайсы школ (декабрь 2026), жизнь — статья «9 месяцев в Валенсии», страховка — от 444 € в год для 23–24 лет, деньги для визы — 600 € в месяц.
Запуск: python3 tools/god_build.py"""
import json
import shkoly_build as sb
from shkoly_build import SITE, ico, esc, T as ST, HOME, nazad, GOALS

URL = {'ru': '/god-v-ispanii/', 'ua': '/god-v-ispanii/ua', 'en': '/en/year-in-spain/', 'es': '/es/un-ano-en-espana/'}
FILE = {'ru': 'god-v-ispanii/index.html', 'ua': 'god-v-ispanii/ua.html', 'en': 'en/year-in-spain/index.html', 'es': 'es/un-ano-en-espana/index.html'}
KURS = {6: 3900, 9: 5000, 12: 6000}
MES = dict(room=450, bills=50, food=300, bus=30, tel=15, ins=45, res=950)   # евро в месяц; резиденция с питанием 835–1 145 € (прайсы Rector Peset 2026/27, micampus, Tradere, Saomar)
UR = {'ru': '/yuristy/zayavka/?src=god', 'ua': '/yuristy/zayavka/?src=god&lang=ua', 'en': '/yuristy/zayavka/?src=god&lang=en', 'es': '/yuristy/zayavka/?src=god&lang=es'}

PH = {'ru': '+380 50 000 0000', 'ua': '+380 50 000 0000', 'en': '+44 7400 000000', 'es': '+52 55 0000 0000'}
T = {
'ru': dict(
  title='Год учёбы в Испании: сколько стоит и как поехать | Kalmykov Group',
  desc='Посчитайте, сколько стоит год испанского в Валенсии: курс, жильё, еда, страховка и деньги для визы. Одна заявка, школа сама свяжется с вами',
  h1='Год учёбы в Испании', lead='Испанский в Валенсии по учебной визе, для взрослых от 18 лет. Посчитайте расходы и оставьте одну заявку',
  ch='Сколько это стоит', m='На сколько едете', mu='мес.', w='Где жить', room='Комната', res='Резиденция с питанием',
  tot='Всего за {n} месяцев, примерно', kurs='Курс, 20 часов в неделю', zh='Жизнь в месяц',
  r=dict(room='Комната', res='Резиденция с питанием', bills='Свет, вода, интернет', food='Еда', bus='Проезд', tel='Телефон', ins='Медицинская страховка'),
  iprem='Консульству нужно показать на счёте', ipn='600 € на каждый месяц учёбы',
  cn='Цены декабря 2026 года, один человек. Страховка посчитана для возраста до 35 лет. Билеты, залог за комнату, перевод документов и визовый сбор добавьте отдельно. Точную цену курса назовёт школа',
  fh='Заявка в школу', who='Кто едет учиться?', w1='Я', w2='Сын или дочь', nms='Имя и фамилия студента', bds='Дата рождения студента', sch='Какая школа?', s1='Españolé', s1t='жильё и экзамен в школе', s2='AIP', s2t='годовой курс под визу', age='Учебную визу на курс испанского дают с 18 лет', note='Страница «Год в Испании»', par='пишет родитель', mon='мес.',
  st=('Кто что делает', ['Вы оставляете заявку', 'Школа подбирает курс и даёт письмо для консульства', 'Вы подаёте документы в консульство своей страны']),
  dh='Когда платить и что вернут', dt=[('До визы', 'Письмо для консульства школа даёт после оплаты курса. Платите вы напрямую школе, через нас деньги не идут'),
      ('Отказали в визе', 'Школа возвращает деньги по официальному письму об отказе и оставляет себе 400–500\u00a0€. Возврат может занять до 3 месяцев'),
      ('Визу дали', 'После этого курс уже не возвращают, поэтому срок выбирайте спокойно и заранее')],
  kh='Когда подавать', kt=[('Начало в сентябре', 'школу выбирают в марте и апреле, документы подают с мая до конца июня'), ('Начало в январе', 'школу выбирают в августе и сентябре, документы подают с сентября до начала ноября')],
  fq=('Частые вопросы', [('Визу точно дадут?', 'Этого не обещает никто, решает только консульство. По опыту юристов, людям старше 35 лет на языковой курс отказывают чаще, хотя в законе такого возраста нет'),
      ('Можно отправить ребёнка младше 18?', 'Учебную визу на языковой курс сейчас дают с 18 лет. Для подростков есть летний лагерь, его выбирают на странице школ'),
      ('Можно ли работать?', 'На языковом курсе нужно отдельное разрешение, поэтому рассчитывайте на свои деньги. Студенты университетов могут работать до 30 часов в неделю'),
      ('Что будет через год?', 'Учёбу на языковом курсе можно продлить один раз. Многие после языка поступают в университет, там правила мягче'),
      ('Сколько стоит ваша помощь?', 'Для вас бесплатно. Цена курса такая же, как напрямую в школе')]),
  uh='Сложный случай?', ut='Был отказ, вам больше 35 или нужна помощь с документами. Сначала спросите юриста, первая консультация бесплатная', ub='Спросить юриста',
  more=[('/strahovka/?src=god', 'Страховка для визы'), ('/go/bilety?src=god', 'Билеты в Валенсию'), ('/go/oteli?src=god', 'Жильё на первые недели'), ('/shkoly/?src=god', 'Все школы и летний лагерь')],
  rek='Реклама. Школы и юристы на этой странице мои партнёры'),
'ua': dict(
  title='Рік навчання в Іспанії: скільки коштує і як поїхати | Kalmykov Group',
  desc='Порахуйте, скільки коштує рік іспанської у Валенсії: курс, житло, їжа, страховка і гроші для візи. Одна заявка, школа сама зв’яжеться з вами',
  h1='Рік навчання в Іспанії', lead='Іспанська у Валенсії за навчальною візою, для дорослих від 18 років. Порахуйте витрати й залиште одну заявку',
  ch='Скільки це коштує', m='На скільки їдете', mu='міс.', w='Де жити', room='Кімната', res='Резиденція з харчуванням',
  tot='Усього за {n} місяців, приблизно', kurs='Курс, 20 годин на тиждень', zh='Життя на місяць',
  r=dict(room='Кімната', res='Резиденція з харчуванням', bills='Світло, вода, інтернет', food='Їжа', bus='Проїзд', tel='Телефон', ins='Медична страховка'),
  iprem='Консульству треба показати на рахунку', ipn='600 € на кожен місяць навчання',
  cn='Ціни грудня 2026 року, одна людина. Страховку пораховано для віку до 35 років. Квитки, заставу за кімнату, переклад документів і візовий збір додайте окремо. Точну ціну курсу назве школа',
  fh='Заявка до школи', who='Хто їде вчитися?', w1='Я', w2='Син або донька', nms='Ім’я та прізвище студента', bds='Дата народження студента', sch='Яка школа?', s1='Españolé', s1t='житло й іспит у школі', s2='AIP', s2t='річний курс під візу', age='Навчальну візу на курс іспанської дають з 18 років', note='Страница «Год в Испании», UA', par='пишет родитель', mon='мес.',
  st=('Хто що робить', ['Ви залишаєте заявку', 'Школа підбирає курс і дає лист для консульства', 'Ви подаєте документи до консульства у своїй країні']),
  dh='Коли платити і що повернуть', dt=[('До візи', 'Лист для консульства школа дає після оплати курсу. Платите ви напряму школі, через нас гроші не йдуть'),
      ('Відмовили у візі', 'Школа повертає гроші за офіційним листом про відмову й залишає собі 400–500\u00a0€. Повернення може тривати до 3 місяців'),
      ('Візу дали', 'Після цього курс уже не повертають, тому термін обирайте спокійно й завчасно')],
  kh='Коли подавати', kt=[('Початок у вересні', 'школу обирають у березні та квітні, документи подають із травня до кінця червня'), ('Початок у січні', 'школу обирають у серпні та вересні, документи подають із вересня до початку листопада')],
  fq=('Часті запитання', [('Візу точно дадуть?', 'Цього не обіцяє ніхто, вирішує тільки консульство. Юристи кажуть, що людям старшим за 35 років на мовний курс відмовляють частіше, хоча в законі такого віку немає'),
      ('У мене тимчасовий захист в Іспанії, потрібна віза?', 'Ні, вчитися можна й так. Оберіть звичайний курс на сторінці шкіл'),
      ('Чи можна відправити дитину до 18 років?', 'Навчальну візу на мовний курс зараз дають з 18 років. Для підлітків є літній табір, його обирають на сторінці шкіл'),
      ('Чи можна працювати?', 'На мовному курсі потрібен окремий дозвіл, тому розраховуйте на свої гроші. Студенти університетів можуть працювати до 30 годин на тиждень'),
      ('Що буде через рік?', 'Навчання на мовному курсі можна продовжити один раз. Багато хто після мови вступає до університету, там правила м’якші'),
      ('Скільки коштує ваша допомога?', 'Для вас безкоштовно. Ціна курсу така сама, як напряму у школі')]),
  uh='Складний випадок?', ut='Була відмова, вам більше 35 або потрібна допомога з документами. Спершу запитайте юриста, перша консультація безкоштовна', ub='Запитати юриста',
  more=[('/strahovka/ua?src=god', 'Страховка для візи'), ('/go/bilety?src=god', 'Квитки до Валенсії'), ('/go/oteli?src=god', 'Житло на перші тижні'), ('/shkoly/ua?src=god', 'Усі школи й літній табір')],
  rek='Реклама. Школи та юристи на цій сторінці мої партнери'),
'en': dict(
  title='A year of Spanish in Spain: real costs and how to go | Kalmykov Group',
  desc='Work out what a year of Spanish in Valencia costs: course, housing, food, insurance and the money for the visa. One request and the school contacts you',
  h1='A year of study in Spain', lead='Spanish in Valencia on a student visa, for adults aged 18 and over. Work out the costs and send one request',
  ch='What it costs', m='How long will you stay?', mu='months', w='Where to live', room='Room', res='Residence with meals',
  tot='Total for {n} months, approximately', kurs='Course, 20 hours a week', zh='Living costs per month',
  r=dict(room='Room', res='Residence with meals', bills='Electricity, water, internet', food='Food', bus='Transport', tel='Phone', ins='Health insurance'),
  iprem='Savings the consulate asks to see', ipn='€600 for each month of study',
  cn='December 2026 prices for one person. Insurance is for people under 35. Flights, the room deposit, document translation and the visa fee come on top. The school will confirm the exact course price',
  fh='Contact the school', who='Who is going to study?', w1='Me', w2='My son or daughter', nms='Student’s first and last name', bds='Student’s date of birth', sch='Which school?', s1='Españolé', s1t='housing and exam on site', s2='AIP', s2t='one-year visa course', age='The student visa for a language course starts at age 18', note='Página «Un año en España», EN', par='escribe el padre o la madre', mon='meses',
  st=('Who does what', ['You send a request', 'The school picks a course and issues the letter for the consulate', 'You apply at the Spanish consulate in your country']),
  dh='When you pay and what you get back', dt=[('Before the visa', 'The school issues the consulate letter once the course is paid. You pay the school directly, no money goes through us'),
      ('Visa refused', 'The school refunds you against the official refusal letter and keeps €400–500. The refund can take up to 3 months'),
      ('Visa granted', 'From then on the course is non-refundable, so choose the length with care')],
  kh='When to apply', kt=[('Starting in September', 'choose the school in March or April and apply from May to the end of June'), ('Starting in January', 'choose the school in August or September and apply from September to early November')],
  fq=('Common questions', [('Is the visa guaranteed?', 'Nobody can promise it, the consulate decides. Lawyers say language-course applicants over 35 are refused more often, although the law sets no such age'),
      ('Can my child go before turning 18?', 'The visa for a language course currently starts at 18. For teenagers there is a summer camp on the schools page'),
      ('Can I work?', 'A language course needs a separate work permit, so plan to live on your savings. University students may work up to 30 hours a week'),
      ('What happens after a year?', 'A language course can be extended once. A common next step is a Spanish university, where the rules are softer'),
      ('How much do you charge?', 'Nothing. The course costs the same as booking with the school directly')]),
  uh='A tricky case?', ut='You were refused before, you are over 35 or you need help with the paperwork. Ask a lawyer first, the first consultation is free', ub='Ask a lawyer',
  more=[('/en/insurance/?src=god', 'Insurance for the visa'), ('https://hotels.kalmykovgroup.com/flights?language=en&currency=EUR', 'Flights to Valencia'), ('https://hotels.kalmykovgroup.com/?language=en&currency=EUR', 'Somewhere to stay at first'), ('/en/schools/?src=god', 'All schools and summer camp')],
  rek='Advertising. The schools and lawyers on this page are my partners'),
'es': dict(
  title='Un año de español en España: cuánto cuesta y cómo ir | Kalmykov Group',
  desc='Calcula cuánto cuesta un año de español en Valencia: curso, alojamiento, comida, seguro y el dinero para el visado. Una solicitud y la escuela te contacta',
  h1='Un año de estudios en España', lead='Español en Valencia con visado de estudiante, para mayores de 18 años. Calcula los gastos y envía una sola solicitud',
  ch='Cuánto cuesta', m='¿Cuánto tiempo vas?', mu='meses', w='Dónde vivir', room='Habitación', res='Residencia con comidas',
  tot='Total de {n} meses, aproximado', kurs='Curso, 20 horas a la semana', zh='Gastos de vida al mes',
  r=dict(room='Habitación', res='Residencia con comidas', bills='Luz, agua, internet', food='Comida', bus='Transporte', tel='Teléfono', ins='Seguro médico'),
  iprem='Ahorros que pide ver el consulado', ipn='600 € por cada mes de estudios',
  cn='Precios de diciembre de 2026 para una persona. El seguro está calculado para menores de 35 años. Añade aparte los vuelos, la fianza de la habitación, las traducciones y la tasa del visado. La escuela te confirmará el precio exacto del curso',
  fh='Solicitud a la escuela', who='¿Quién va a estudiar?', w1='Yo', w2='Mi hijo o hija', nms='Nombre y apellidos del estudiante', bds='Fecha de nacimiento del estudiante', sch='¿Qué escuela?', s1='Españolé', s1t='alojamiento y examen allí', s2='AIP', s2t='curso anual para el visado', age='El visado para un curso de idiomas se da desde los 18 años', note='Página «Un año en España», ES', par='escribe el padre o la madre', mon='meses',
  st=('Quién hace qué', ['Tú envías la solicitud', 'La escuela elige el curso y te da la carta para el consulado', 'Tú presentas los documentos en el consulado de tu país']),
  dh='Cuándo se paga y qué se devuelve', dt=[('Antes del visado', 'La escuela da la carta para el consulado cuando el curso está pagado. Pagas a la escuela, el dinero no pasa por nosotros'),
      ('Visado denegado', 'La escuela devuelve el dinero con la carta oficial de denegación y se queda 400–500\u00a0€. La devolución puede tardar hasta 3 meses'),
      ('Visado concedido', 'A partir de ahí el curso no se devuelve, así que elige con calma la duración')],
  kh='Cuándo presentarlo', kt=[('Si empiezas en septiembre', 'elige escuela en marzo o abril y presenta los documentos de mayo a finales de junio'), ('Si empiezas en enero', 'elige escuela en agosto o septiembre y presenta los documentos de septiembre a principios de noviembre')],
  fq=('Preguntas frecuentes', [('¿El visado está garantizado?', 'Nadie puede prometerlo, decide el consulado. Los abogados dicen que a los mayores de 35 años les deniegan más los cursos de idiomas, aunque la ley no fija esa edad'),
      ('¿Y si mi idioma materno es el español?', 'Entonces este visado no sirve, porque el curso tiene que ser de un idioma que no sea el tuyo. Un abogado puede decirte qué otros estudios encajan'),
      ('¿Puede ir mi hijo antes de los 18?', 'El visado para un curso de idiomas se da ahora desde los 18 años. Para adolescentes hay un campamento de verano en la página de escuelas'),
      ('¿Se puede trabajar?', 'Con un curso de idiomas hace falta un permiso aparte, así que cuenta con tus ahorros. Los universitarios pueden trabajar hasta 30 horas a la semana'),
      ('¿Qué pasa después de un año?', 'El curso de idiomas se puede prorrogar una vez. Un paso habitual es entrar en la universidad, donde las reglas son más flexibles'),
      ('¿Cuánto cobráis?', 'Nada. El curso cuesta lo mismo que directamente en la escuela')]),
  uh='¿Un caso complicado?', ut='Te denegaron un visado, tienes más de 35 años o necesitas ayuda con los papeles. Pregunta primero a un abogado, la primera consulta es gratis', ub='Preguntar a un abogado',
  more=[('/es/seguros/?src=god', 'Seguro para el visado'), ('https://hotels.kalmykovgroup.com/flights?language=es&currency=EUR', 'Vuelos a Valencia'), ('https://hotels.kalmykovgroup.com/?language=es&currency=EUR', 'Alojamiento para las primeras semanas'), ('/es/escuelas/?src=god', 'Todas las escuelas y campamento')],
  rek='Publicidad. Las escuelas y los abogados de esta página son mis socios'),
}

CSS = '''<style>
.gd{display:grid;grid-template-columns:1.3fr 1fr;gap:22px 34px;align-items:start}
.gd .oa{grid-area:auto}.gd .zf{grid-area:auto;position:sticky;top:84px}
.gd .oa img{aspect-ratio:3.1}
.ks{background:#fff;border-radius:20px;padding:22px 26px 24px;margin-top:20px;box-shadow:0 2px 10px rgba(80,55,10,.07)}
.ks .lb{display:block;font-weight:700;font-size:16.5px;margin:0 0 8px}
.ks .vy{display:grid;grid-template-columns:1fr 1.25fr;gap:14px 24px}
.sgm{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:8px}
.sgm button{min-height:50px;background:#fff;border:1.5px solid #EDB52F;border-radius:11px;font:inherit;font-size:16.5px;font-weight:600;line-height:1.2;padding:6px 8px;cursor:pointer;color:var(--t)}
.sgm button:hover{background:#FFF9EA}.sgm button.on{background:#FFEFC2;border-color:#C98F0C;box-shadow:inset 0 0 0 1px #C98F0C}
.sgm small{display:block;font-size:14px;font-weight:500;color:var(--t2);margin-top:2px}
.itg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:20px 0 14px}
.itg>div{background:#FFF9EA;border:1.5px solid #F0D796;border-radius:14px;padding:14px 16px}
.itg>div:first-child{background:#FFEFC2;border-color:#EDB52F}
.itg b{display:block;font-size:30px;line-height:1.15;white-space:nowrap;font-variant-numeric:tabular-nums}.itg span{display:block;font-size:15px;line-height:1.3;color:var(--t2);margin-top:3px}
.sm{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:0 30px}
.sm li{display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-top:1px solid var(--l);font-size:16.5px}.sm li b{white-space:nowrap;font-variant-numeric:tabular-nums}
.ipr{display:flex;justify-content:space-between;align-items:center;gap:16px;border-top:1px solid var(--l);padding-top:14px;font-size:17px;font-weight:700}.ipr small{display:block;font-weight:500;font-size:15px;color:var(--t2);margin-top:2px}.ipr>b{font-size:24px;white-space:nowrap}
.ks .cn{font-size:15px;line-height:1.5;color:var(--t2);margin-top:14px}
.gd .age{font-size:15px;color:var(--t2);margin-top:8px}
.d3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}.d2{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.d3>div,.d2>div{background:#fff;border-radius:16px;padding:20px 24px;box-shadow:0 2px 10px rgba(80,55,10,.07)}.d3 b,.d2 b{display:block;font-size:19.5px;margin-bottom:7px}.d3 p,.d2 p{font-size:17px;line-height:1.5;color:var(--t2)}
.blk{margin-top:34px}.ur{display:flex;align-items:center;justify-content:space-between;gap:26px;background:#fff;border:1.5px solid #EDB52F;border-radius:20px;padding:22px 28px;margin-top:34px}.ur h2{margin-bottom:5px!important}.ur p{font-size:17px;line-height:1.5;color:var(--t2);max-width:46em}.ur a{flex:none;display:flex;align-items:center;min-height:54px;padding:0 26px;background:var(--g);border-radius:11px;font-weight:800;font-size:17px}
.mr{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0 10px}.mr a{display:flex;align-items:center;min-height:50px;padding:0 20px;background:#fff;border:1.5px solid #F0D796;border-radius:11px;font-weight:700;font-size:16.5px}.mr a:hover{background:#FFF9EA}.rk{font-size:14.5px;color:var(--t2);margin-top:12px}
@media(max-width:1180px){.sm{grid-template-columns:1fr}.itg b{font-size:25px}.ks .vy{grid-template-columns:1fr}}
@media(max-width:900px){.gd{grid-template-columns:minmax(0,1fr)}.gd .zf{position:static}.d3,.d2{grid-template-columns:1fr;gap:12px}.ur{flex-direction:column;align-items:stretch}.ur a{justify-content:center}}
@media(max-width:700px){.ks{padding:16px 15px 18px;margin-top:14px;border-radius:16px}.itg{grid-template-columns:1fr 1fr;gap:9px;margin:16px 0 12px}.itg>div{padding:12px 13px}.itg>div:first-child{grid-column:1/-1}.itg>div:first-child b{font-size:33px}.itg b{font-size:24px}.itg span{font-size:14.5px}.sgm button{font-size:15.5px}.sm li{font-size:16px}.blk,.ur{margin-top:26px}.d3>div,.d2>div{padding:16px 18px}.ur{padding:18px}.mr a{flex:1 1 100%;justify-content:center}}
@media(min-width:2100px){.ks .lb,.sgm button{font-size:21px}.sgm button{min-height:62px}.sgm small,.itg span,.ipr small,.ks .cn{font-size:18.5px}.itg b{font-size:40px}.sm li,.ipr,.d3 p,.d2 p,.ur p{font-size:22px}.d3 b,.d2 b{font-size:26px}.ur a,.mr a{font-size:22px;min-height:66px}}
</style>'''

JS = r'''<script>(function(){var E=@E,K=@K,M=@M,X=@X,$=function(i){return document.getElementById(i)},q=new URLSearchParams(location.search),src=@SRC.replace(/[^a-z0-9]/gi,'').slice(0,20)||'site',V={m:'9',w:'room',who:'1',sch:'espanole'},how='';
function eur(n){return @EUR}
function calc(){var n=+V.m,res=V.w==='res',mes=(res?M.res:M.room+M.bills+M.food)+M.bus+M.tel+M.ins;$('tot').textContent=eur(Math.round((K[n]+mes*n)/100)*100);$('totl').textContent=X.tot.replace('{n}',n);$('krs').textContent=eur(K[n]);$('zhm').textContent=eur(mes);$('ipr').textContent=eur(600*n);
document.querySelectorAll('.sm li').forEach(function(l){var k=l.dataset.k;l.hidden=k==='res'?!res:(k==='room'||k==='bills'||k==='food')&&res;l.style.display=l.hidden?'none':''})}
function form(){var p=V.who==='2',a=V.sch==='aip';$('nml').textContent=p?X.nms:X.nm;$('bdl').textContent=p?X.bds:X.bd;$('bdw').hidden=!a;$('mlo').hidden=a}
document.querySelectorAll('.sgm').forEach(function(g){var k=g.dataset.g;g.querySelectorAll('button').forEach(function(b){b.onclick=function(){V[k]=b.dataset.v;g.querySelectorAll('button').forEach(function(x){var o=x===b;x.classList.toggle('on',o);x.setAttribute('aria-pressed',o)});calc();form()}})});
document.querySelectorAll('#how button').forEach(function(b){b.onclick=function(){how=how===b.dataset.v?'':b.dataset.v;document.querySelectorAll('#how button').forEach(function(x){var o=x.dataset.v===how;x.classList.toggle('on',o);x.setAttribute('aria-pressed',o)});$('tgw').hidden=how!=='Telegram'}});
calc();form();
function bad(i,t){$('er').textContent=t;if(i)$(i).focus()}
$('frm').onsubmit=function(ev){ev.preventDefault();var a=V.sch==='aip',n=$('nm').value.trim(),m=$('ml').value.trim(),p=$('tl').value.trim(),tg=$('tg').value.trim(),bd=a?$('bd').value:'',d=p.replace(/[^0-9]/g,''),ph='';
if(n.length<2)return bad('nm',E.nm);if(a&&!bd)return bad('bd',E.bd);
if(d.length<8)return bad('tl',E.tl);if(/^\s*\+/.test(p))ph='+'+d;else if(/^00/.test(d))ph='+'+d.slice(2);else if(/^34[6-9]\d{8}$/.test(d))ph='+'+d;else if(/^[6-9]\d{8}$/.test(d))ph='+34'+d;else return bad('tl',E.cc);
if((a||m||how==='Email')&&!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(m))return bad('ml',E.ml);
if(how==='Telegram'&&tg.replace(/[^a-zA-Z0-9_]/g,'').length<3)return bad('tg',E.tg);if(!$('ok').checked)return bad('ok',E.ok);
var g=$('go'),t0=g.textContent,nt=X.note+', '+V.m+' '+X.mon+', '+(V.w==='res'?'residencia':'habitación')+(V.who==='2'?', '+X.par:'')+($('nt').value.trim()?'\n'+$('nt').value.trim():'');$('er').textContent='';g.disabled=true;g.textContent=E.go;
fetch('/p/shkola-zayavka',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({school:V.sch,name:n,born:bd,mail:m,phone:ph,how:how,tgu:tg,goal:@GOAL,note:nt,src:src,ok:true,website:$('ws').value})})
.then(function(r){if(!r.ok)throw 0;$('frm').hidden=true;$('dn').hidden=false;$('zb').remove();$('zayavka').scrollIntoView({block:'start'});try{gtag('event','generate_lead',{partner:'god_'+V.sch})}catch(x){}})
.catch(function(){g.disabled=false;g.textContent=t0;bad('',E.no)})};
var zb=$('zb');if('IntersectionObserver' in window)new IntersectionObserver(function(a){zb.classList.toggle('on',!a[0].isIntersecting)}).observe($('zayavka'))})()</script>'''


def page(lang):
    t, x = T[lang], ST[lang]
    eur = (lambda n: f'€{n:,}') if lang == 'en' else (lambda n: (f'{n:,}'.replace(',', '.' if lang == 'es' else '\u00a0') if n >= 1000 else str(n)) + '\u00a0€')
    sgm = lambda g, it, on: f'<div class="sgm" data-g="{g}" role="group">' + ''.join(f'<button type="button" data-v="{v}" aria-pressed="{"true" if v == on else "false"}"{" class=" + chr(34) + "on" + chr(34) if v == on else ""}>{b}</button>' for v, b in it) + '</div>'
    mes = MES['room'] + MES['bills'] + MES['food'] + MES['bus'] + MES['tel'] + MES['ins']
    rows = ''.join(f'<li data-k="{k}"{" style=" + chr(34) + "display:none" + chr(34) if k == "res" else ""}><span>{t["r"][k]}</span><b>{eur(MES[k])}</b></li>' for k in ('room', 'res', 'bills', 'food', 'bus', 'tel', 'ins'))
    calc = (f'<section class="ks"><h2>{t["ch"]}</h2><div class="vy"><div><span class="lb">{t["m"]}</span>' + sgm('m', [(str(n), f'{n} {t["mu"]}') for n in (6, 9, 12)], '9') + f'</div><div><span class="lb">{t["w"]}</span>' + sgm('w', [('room', t['room']), ('res', t['res'])], 'room') + '</div></div>'
            f'<div class="itg" aria-live="polite"><div><b id="tot">{eur(round((KURS[9] + mes * 9) / 100) * 100)}</b><span id="totl">{t["tot"].format(n=9)}</span></div><div><b id="krs">{eur(KURS[9])}</b><span>{t["kurs"]}</span></div><div><b id="zhm">{eur(mes)}</b><span>{t["zh"]}</span></div></div>'
            f'<ul class="sm">{rows}</ul><div class="ipr"><span>{t["iprem"]}<small>{t["ipn"]}</small></span><b id="ipr">{eur(5400)}</b></div><p class="cn">{t["cn"]}</p></section>')
    how = ''.join(f'<button type="button" data-v="{v}" aria-pressed="false">{ico(k)}{n}</button>' for v, k, n in (('WhatsApp', 'wa', 'WhatsApp'), ('Telegram', 'tg', 'Telegram'), ('Звонок', 'tel', x['call']), ('Email', 'mail', 'Email')))
    opt = {'ru': 'по желанию', 'ua': 'за бажанням', 'en': 'optional', 'es': 'opcional'}[lang]
    form = (f'<section class="zf" id="zayavka"><h2>{t["fh"]}</h2><form id="frm" novalidate><p class="lb">{t["who"]}</p>' + sgm('who', [('1', t['w1']), ('2', t['w2'])], '1') + f'<p class="age">{t["age"]}</p>'
            f'<p class="lb">{t["sch"]}</p>' + sgm('sch', [('espanole', f'{t["s1"]}<small>{t["s1t"]}</small>'), ('aip', f'{t["s2"]}<small>{t["s2t"]}</small>')], 'espanole')
            + f'<label for="nm" id="nml">{x["nm"]}</label><input type="text" id="nm" autocomplete="name" maxlength="80"><div id="bdw" hidden><label for="bd" id="bdl">{x["bd"]}</label><input type="date" id="bd"></div>'
            f'<label for="tl">{x["tl"]}</label><input type="tel" id="tl" autocomplete="tel" inputmode="tel" maxlength="22" placeholder="{PH[lang]}"><label for="ml">{x["ml"]} <span class="opt" id="mlo">{opt}</span></label><input type="email" id="ml" autocomplete="email" maxlength="120">'
            f'<p class="lb" id="hl">{x["how"]}</p><div class="hw" id="how" role="group" aria-labelledby="hl">{how}</div><div id="tgw" hidden><label for="tg">{x["tg"]}</label><input type="text" id="tg" maxlength="41" placeholder="@username"></div>'
            f'<details class="dop"><summary>{x["nt"]}</summary><div><textarea id="nt" aria-label="{x["nt"]}" maxlength="800" placeholder="{x["ntp"]}"></textarea></div></details><input type="text" id="ws" tabindex="-1" autocomplete="off" aria-hidden="true" class="lov">'
            f'<label class="sgl"><input type="checkbox" id="ok"><span>{x["ok"]}. <a href="{x["polu"]}" target="_blank">{x["pol"]}</a></span></label><p class="er" id="er" role="alert"></p><button class="go" type="submit" id="go">{x["send"]}</button><p class="sam">{x["self_"]}</p></form>'
            f'<p class="gt" id="dn" role="status" hidden><b>{x["done"]}</b>{x["done2"]}</p></section>')
    st = f'<section class="sg blk"><h2>{t["st"][0]}</h2><ol>' + ''.join(f'<li>{ico(k)}<b>{s}</b></li>' for k, s in zip(('pen', 'cap', 'book'), t['st'][1])) + '</ol></section>'
    kart = lambda c, h, it: f'<section class="blk"><h2>{h}</h2><div class="{c}">' + ''.join(f'<div><b>{a}</b><p>{b}</p></div>' for a, b in it) + '</div></section>'
    fq = f'<section class="fv blk"><h2>{t["fq"][0]}</h2>' + ''.join(f'<details><summary>{a}</summary><p>{b}</p></details>' for a, b in t['fq'][1]) + '</section>'
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in t['fq'][1]]}
    body = (CSS + f'\n{nazad(lang)}\n<div class="gd"><div><div class="oa"><img src="/img/g/shkoly-verh.webp" alt="{x["alt"]}" width="2004" height="720" fetchpriority="high"><h1>{t["h1"]}</h1><p>{t["lead"]}</p></div>{calc}</div>\n{form}</div>\n{st}\n{kart("d3", t["dh"], t["dt"])}\n{kart("d2", t["kh"], t["kt"])}\n'
            f'<section class="ur"><div><h2>{t["uh"]}</h2><p>{t["ut"]}</p></div><a href="{esc(UR[lang])}">{t["ub"]}</a></section>\n{fq}\n<div class="mr">' + ''.join(f'<a href="{esc(u)}">{n}</a>' for u, n in t['more']) + f'</div><p class="rk">{t["rek"]}</p>\n<a class="zb" id="zb" href="#zayavka">{x["bar"]}</a>\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')
    J = lambda o: json.dumps(o, ensure_ascii=False)
    jeur = "'€'+String(n).replace(/\\B(?=(\\d{3})+$)/g,',')" if lang == 'en' else "String(n).replace(/\\B(?=(\\d{3})+$)/g,'%s')+'\\u00a0€'" % ('.' if lang == 'es' else '\\u00a0')
    js = JS.replace('@SRC', x['src']).replace('@EUR', jeur).replace('@GOAL', J(GOALS[0])).replace('@E', J(x['er'])).replace('@K', J(KURS)).replace('@M', J(MES)).replace('@X', J({k: t[k] for k in ('tot', 'nms', 'bds', 'note', 'par', 'mon')} | {'nm': x['nm'], 'bd': x['bd']}))
    return sb.ramka(lang, URL, t['title'], t['desc'], body + js)


def build():
    for l in T:
        p = SITE / FILE[l]; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(page(l), encoding='utf-8')
    print('год в Испании: страниц', len(T))


if __name__ == '__main__': build()

#!/usr/bin/env python3
"""Языковые школы: страница всех школ и 3 страницы школ с заявкой, на 4 языках. Рисунок GPT, одобрен Евгением 29.12.2026.
Вид «фото слева, заявка в жёлтой рамке справа» — общий для всех страниц с заявками, стили в sait/zayavki.css.
Шапка и подвал берутся с главной того же языка. Поля и значения заявки принимает sait/functions/p/shkola-zayavka.js: цели и «Звонок» уходят по-русски.
Запуск: python3 tools/shkoly_build.py. Тексты правим здесь, в словаре T (заменил tools/shkoly_intl.py)."""
import re, json, html
from pathlib import Path
SITE = Path(__file__).resolve().parent.parent / 'sait'
BASE = 'https://kalmykovgroup.com'
esc = lambda s: html.escape(s, quote=True)
CSS_V = '7'
SL = ('espanole', 'aip', 'euroace')
NAME = {'espanole': 'Españolé International House', 'aip': 'AIP Language Institute', 'euroace': 'Euroace'}
SHORT = {'espanole': 'Españolé', 'aip': 'AIP', 'euroace': 'Euroace'}
URL = {'ru': lambda s: f'/shkoly/{s}/' if s else '/shkoly/', 'ua': lambda s: f'/shkoly/{s}/ua' if s else '/shkoly/ua',
       'en': lambda s: f'/en/schools/{s}/' if s else '/en/schools/', 'es': lambda s: f'/es/escuelas/{s}/' if s else '/es/escuelas/'}
FILE = {'ru': lambda s: f'shkoly/{s}/index.html' if s else 'shkoly/index.html', 'ua': lambda s: f'shkoly/{s}/ua.html' if s else 'shkoly/ua.html',
        'en': lambda s: f'en/schools/{s}/index.html' if s else 'en/schools/index.html', 'es': lambda s: f'es/escuelas/{s}/index.html' if s else 'es/escuelas/index.html'}
HOME = {'ru': ('index.html', '/'), 'ua': ('ua.html', '/ua'), 'en': ('en/index.html', '/en/'), 'es': ('es/index.html', '/es/')}
HL = {'ru': 'ru', 'ua': 'uk', 'en': 'en', 'es': 'es'}
GOALS = ['Учебная виза / ВНЖ через учёбу', 'Уже живу в Испании, нужен испанский', 'Экзамен DELE', 'Летний лагерь для ребёнка', 'Пока не знаю, нужна консультация']
# значки тонкой линией, как на рисунке
IC = {
 'user': '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c.6-4 3.6-6 7.5-6s6.900 2 7.500 6z"/>',
 'users': '<circle cx="12" cy="8" r="3.200"/><path d="M6.500 19c.4-3.300 2.600-5 5.500-5s5.100 1.700 5.500 5z"/><circle cx="4.800" cy="9.500" r="2"/><path d="M1.200 17c.2-2.300 1.400-3.700 3.300-3.900"/><circle cx="19.200" cy="9.500" r="2"/><path d="M22.800 17c-.2-2.300-1.400-3.700-3.300-3.900"/>',
 'cap': '<path d="M1.500 9.500 12 4.500l10.500 5L12 14.500z"/><path d="M6 12v5c1.700 1.600 3.700 2.300 6 2.300s4.300-.7 6-2.300v-5M21 10.300v5.200"/>',
 'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 6.800V12l3.300 2.400"/>',
 'cal': '<rect x="3.500" y="5" width="17" height="15.500" rx="2"/><path d="M3.500 9.800h17M8 2.800V7M16 2.800V7"/>',
 'book': '<path d="M12 6.300C10 4.800 7 4.500 3 4.800v13.700c4-.3 7 0 9 1.500 2-1.500 5-1.800 9-1.500V4.800c-4-.3-7 0-9 1.500zM12 6.300V20"/>',
 'chat': '<path d="M12 4c5 0 9 3.200 9 7.300s-4 7.300-9 7.300c-1 0-2-.1-2.900-.4L4.500 20.500l1-3.700C4 15.400 3 13.500 3 11.300 3 7.200 7 4 12 4z"/>',
 'bed': '<path d="M3 5v14M3 15.500h18V19M21 15.500v-2.300c0-1.700-1.300-3-3-3h-7.500v5.300"/><circle cx="6.800" cy="11.800" r="1.900"/>',
 'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2.500v2.700M12 18.800v2.700M2.500 12h2.700M18.800 12h2.700M5.300 5.300l1.900 1.900M16.800 16.800l1.900 1.900M18.700 5.300l-1.900 1.900M7.200 16.800l-1.900 1.900"/>',
 'pen': '<path d="M13 21H5.500c-.8 0-1.500-.7-1.500-1.500v-15C4 3.700 4.700 3 5.500 3h8L18 7.500V10M7.500 9h5M7.500 13h4"/><path d="m13 17.500 6.500-6.500 2.300 2.300-6.500 6.500-3 .7z"/>',
 'head': '<path d="M4.500 14v-2.500a7.500 7.500 0 0 1 15 0V14"/><rect x="2.800" y="12.500" width="4" height="6" rx="1.600"/><rect x="17.200" y="12.500" width="4" height="6" rx="1.600"/><path d="M19.200 18.500c0 1.700-1.700 2.700-4.200 2.700h-1.500"/>',
 'wa': '<path d="M3.200 20.800l1.300-4.600A9 9 0 1 1 8 19.600z"/><path d="M8.700 7.800c-.9.700-1 1.900-.3 3.300a9 9 0 0 0 4.300 4.200c1.400.6 2.500.4 3.200-.5l-2-1.500-1.100.7a5.500 5.500 0 0 1-2.500-2.500l.8-1z"/>',
 'tg': '<path d="M21.500 3.500 2.500 11l6 2.200 2.300 6.800 3.200-4.400 5 3.700z"/><path d="m8.500 13.200 9-6.700-6.700 8"/>',
 'tel': '<path d="M6.500 3.500 4 5.500c-.5 8 6.500 15 14.500 14.500l2-2.500-4.300-3.300-2.200 1.600a13 13 0 0 1-5.800-5.800l1.600-2.200z"/>',
 'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.500 6.500 8.500 6.800 8.500-6.800"/>',
}
ico = lambda k: f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{IC[k]}</svg>'

T = {
 'ru': dict(src="((q.get('src')||'site'))", title='Языковые школы в Валенсии: испанский, учебная виза, DELE | Kalmykov Group', desc='Три проверенные языковые школы в Валенсии: курсы испанского для учебной визы, подготовка к DELE, разговорные курсы для тех, кто уже живёт в Испании, летний лагерь для детей. Сравните и оставьте заявку',
  h1='Языковые школы в Валенсии', sub='Выберите школу и оставьте заявку', btn='Подробнее и заявка', alt='Валенсия, апельсиновые деревья и башня Мигелете',
  s={'espanole': dict(who='Курсы, жильё и лагерь для детей', facts=[('user', 'курсы от 16 лет'), ('users', 'группы до 10'), ('cap', 'экзамен DELE в школе'), ('clock', 'утром или днём')],
        has=[('book', 'Курсы испанского'), ('bed', 'Жильё от школы'), ('sun', 'Летний лагерь'), ('cap', 'Подготовка к вузу')], tab=['Курсы, жильё, лагерь', 'Группы до 10', 'Экзамен DELE в школе'],
        title='Españolé International House в Валенсии: курсы испанского, жильё, лагерь, DELE | Kalmykov Group', desc='Курсы испанского в Españolé International House, Валенсия: группы до 10 человек, жильё от школы, летний лагерь для детей, экзамен DELE в самой школе. Оставьте заявку, школа свяжется с вами'),
     'aip': dict(who='Для учебной визы', facts=[('cal', 'годовой курс'), ('book', '20 уроков в неделю'), ('cap', 'подготовка к DELE')],
        has=[('book', 'Курсы испанского'), ('cal', 'Годовой курс для учебной визы'), ('cap', 'Подготовка к экзамену DELE'), ('bed', 'Жильё на время учёбы')], tab=['Учебная виза', '20 уроков в неделю', 'Подготовка к DELE'],
        title='AIP Language Institute в Валенсии: испанский для учебной визы и DELE | Kalmykov Group', desc='Годовой курс испанского для учебной визы в Испании, 20 уроков в неделю, и подготовка к DELE в школе AIP, Валенсия. Оставьте заявку, школа ответит сама'),
     'euroace': dict(who='Для тех, кто уже живёт здесь', facts=[('chat', 'разговорный'), ('user', 'частные уроки'), ('clock', 'пн–пт до 19:30'), ('users', 'все уровни')],
        has=[('chat', 'Разговорные курсы'), ('user', 'Частные уроки'), ('users', 'Группы для всех уровней'), ('clock', 'Занятия с 9:00 до 19:30')], tab=['Живущим в Валенсии', 'Разговорный, частные уроки', 'Пн–пт до 19:30'],
        title='Euroace в Валенсии: разговорный испанский и частные уроки | Kalmykov Group', desc='Разговорный испанский в школе Euroace, Валенсия: частные уроки, все уровни, занятия с понедельника по пятницу до 19:30. Оставьте заявку, школа ответит сама')},
  tab=('Какая школа подойдёт вам', ['Кому подходит', 'Формат', 'Особенности']), st=['Выбираете школу', 'Оставляете заявку', 'Школа свяжется с вами'],
  fq=('Частые вопросы', [('Как выбрать школу?', 'Если вам нужна учебная виза, смотрите AIP, там есть годовой курс. Если нужны жильё от школы, летний лагерь для ребёнка или экзамен DELE на месте, подойдёт Españolé. Если вы уже живёте в Валенсии и хотите разговорный испанский, выбирайте Euroace'),
     ('Как узнать стоимость курса?', 'Цена зависит от того, сколько месяцев вы учитесь, какое у вас расписание и нужно ли жильё. Оставьте заявку, и школа назовёт точную сумму'), ('Кто свяжется со мной после заявки?', 'Сама школа. Заявка сразу уходит к ней, и она отвечает там, где вы выбрали: в WhatsApp, Telegram, по телефону или по почте')]),
  back='Все школы', has='Что есть в школе', oth='Другие школы', fh='Заявка в школу', nm='Имя и фамилия', bd='Дата рождения', ml='Электронная почта', tl='Телефон', how='Как с вами связаться?', call='Звонок', tg='Имя пользователя в Telegram', gl='Зачем вам испанский?', ch='Выберите', goals=GOALS,
  addm='Добавить почту или комментарий', addt='Добавить телефон или комментарий', nt='Комментарий', ntp='Например, с какого месяца хотите начать и какой у вас уровень', ok='Согласен на обработку данных, их получит выбранная школа', pol='Политика конфиденциальности', polu='/privacidad.html', send='Отправить заявку', self_='Школа сама свяжется с вами', done='Заявка отправлена ✅', done2='Школа свяжется с вами, как только увидит заявку', bar='Оставить заявку', up='Наверх',
  er=dict(nm='Укажите имя и фамилию', bd='Укажите дату рождения', ml='Проверьте электронную почту', tl='Проверьте номер телефона', cc='Добавьте код страны, например +380', tg='Укажите имя пользователя в Telegram', ok='Отметьте согласие на обработку данных', go='Отправляем…', no='Не отправилось, попробуйте ещё раз'), mo='Меню', cl='Закрыть'),
 'ua': dict(src="((q.get('src')||'site')+'ua')", title='Мовні школи у Валенсії: іспанська, навчальна віза, DELE | Kalmykov Group', desc='Три перевірені мовні школи у Валенсії: курси іспанської для навчальної візи, підготовка до DELE, розмовні курси для тих, хто вже живе в Іспанії, літній табір для дітей. Порівняйте й залиште заявку',
  h1='Мовні школи у Валенсії', sub='Оберіть школу й залиште заявку', btn='Докладніше і заявка', alt='Валенсія, апельсинові дерева й вежа Мігелете',
  s={'espanole': dict(who='Курси, житло й табір для дітей', facts=[('user', 'курси від 16 років'), ('users', 'групи до 10'), ('cap', 'іспит DELE у школі'), ('clock', 'зранку або вдень')],
        has=[('book', 'Курси іспанської'), ('bed', 'Житло від школи'), ('sun', 'Літній табір'), ('cap', 'Підготовка до вишу')], tab=['Курси, житло, табір', 'Групи до 10', 'Іспит DELE у школі'],
        title='Españolé International House у Валенсії: курси іспанської, житло, табір, DELE | Kalmykov Group', desc='Курси іспанської в Españolé International House, Валенсія: групи до 10 людей, житло від школи, літній табір для дітей, іспит DELE у самій школі. Залиште заявку, школа зв’яжеться з вами'),
     'aip': dict(who='Для навчальної візи', facts=[('cal', 'річний курс'), ('book', '20 уроків на тиждень'), ('cap', 'підготовка до DELE')],
        has=[('book', 'Курси іспанської'), ('cal', 'Річний курс для навчальної візи'), ('cap', 'Підготовка до іспиту DELE'), ('bed', 'Житло на час навчання')], tab=['Навчальна віза', '20 уроків на тиждень', 'Підготовка до DELE'],
        title='AIP Language Institute у Валенсії: іспанська для навчальної візи та DELE | Kalmykov Group', desc='Річний курс іспанської для навчальної візи в Іспанії, 20 уроків на тиждень, і підготовка до DELE у школі AIP, Валенсія. Залиште заявку, школа відповість сама'),
     'euroace': dict(who='Для тих, хто вже живе тут', facts=[('chat', 'розмовна'), ('user', 'приватні уроки'), ('clock', 'пн–пт до 19:30'), ('users', 'усі рівні')],
        has=[('chat', 'Розмовні курси'), ('user', 'Приватні уроки'), ('users', 'Групи для всіх рівнів'), ('clock', 'Заняття з 9:00 до 19:30')], tab=['Тим, хто живе у Валенсії', 'Розмовна, приватні уроки', 'Пн–пт до 19:30'],
        title='Euroace у Валенсії: розмовна іспанська та приватні уроки | Kalmykov Group', desc='Розмовна іспанська у школі Euroace, Валенсія: приватні уроки, усі рівні, заняття з понеділка до п’ятниці до 19:30. Залиште заявку, школа відповість сама')},
  tab=('Яка школа підійде вам', ['Кому підходить', 'Формат', 'Особливості']), st=['Обираєте школу', 'Залишаєте заявку', 'Школа зв’яжеться з вами'],
  fq=('Часті запитання', [('Як обрати школу?', 'Якщо вам потрібна навчальна віза, дивіться AIP, там є річний курс. Якщо потрібні житло від школи, літній табір для дитини або іспит DELE на місці, підійде Españolé. Якщо ви вже живете у Валенсії й хочете розмовну іспанську, обирайте Euroace'),
     ('Як дізнатися вартість курсу?', 'Ціна залежить від того, скільки місяців ви навчаєтеся, який у вас розклад і чи потрібне житло. Залиште заявку, і школа назве точну суму'), ('Хто зв’яжеться зі мною після заявки?', 'Сама школа. Заявка одразу йде до неї, і вона відповідає там, де ви обрали: у WhatsApp, Telegram, телефоном або поштою')]),
  back='Усі школи', has='Що є у школі', oth='Інші школи', fh='Заявка до школи', nm='Ім’я та прізвище', bd='Дата народження', ml='Електронна пошта', tl='Телефон', how='Як з вами зв’язатися?', call='Дзвінок', tg='Ім’я користувача в Telegram', gl='Навіщо вам іспанська?', ch='Оберіть', goals=['Навчальна віза / ВНЖ через навчання', 'Уже живу в Іспанії, потрібна іспанська', 'Іспит DELE', 'Літній табір для дитини', 'Поки не знаю, потрібна консультація'],
  addm='Додати пошту або коментар', addt='Додати телефон або коментар', nt='Коментар', ntp='Наприклад, з якого місяця хочете почати і який у вас рівень', ok='Згоден на обробку даних, їх отримає обрана школа', pol='Політика конфіденційності', polu='/privacidad.html', send='Надіслати заявку', self_='Школа сама зв’яжеться з вами', done='Заявку надіслано ✅', done2='Школа зв’яжеться з вами, щойно побачить заявку', bar='Залишити заявку', up='Нагору',
  er=dict(nm='Вкажіть ім’я та прізвище', bd='Вкажіть дату народження', ml='Перевірте електронну пошту', tl='Перевірте номер телефону', cc='Додайте код країни, наприклад +380', tg='Вкажіть ім’я користувача в Telegram', ok='Позначте згоду на обробку даних', go='Надсилаємо…', no='Не надіслалося, спробуйте ще раз'), mo='Меню', cl='Закрити'),
 'en': dict(src="((q.get('src')||'siteen'))", title='Spanish schools in Valencia: courses, student visa, DELE | Kalmykov Group', desc='Three trusted Spanish schools in Valencia: student visa courses, DELE preparation, conversation classes for residents and a summer camp for children. Compare them and send a request',
  h1='Spanish schools in Valencia', sub='Choose a school and send a request', btn='Details and request', alt='Valencia, orange trees and the Miguelete tower',
  s={'espanole': dict(who='Courses, accommodation and a children’s camp', facts=[('user', 'courses from age 16'), ('users', 'groups of up to 10'), ('cap', 'DELE exam at the school'), ('clock', 'mornings or afternoons')],
        has=[('book', 'Spanish courses'), ('bed', 'School accommodation'), ('sun', 'Summer camp'), ('cap', 'University preparation')], tab=['Courses, housing, camp', 'Groups of up to 10', 'DELE exam at the school'],
        title='Españolé International House Valencia: Spanish courses, accommodation, camp, DELE | Kalmykov Group', desc='Spanish courses at Españolé International House, Valencia: groups of up to 10, school accommodation, a summer camp for children and the DELE exam at the school. Send a request and the school will contact you'),
     'aip': dict(who='For a student visa', facts=[('cal', 'one-year course'), ('book', '20 lessons a week'), ('cap', 'DELE preparation')],
        has=[('book', 'Spanish courses'), ('cal', 'One-year course for a student visa'), ('cap', 'DELE exam preparation'), ('bed', 'Accommodation while you study')], tab=['Student visa', '20 lessons a week', 'DELE preparation'],
        title='AIP Language Institute Valencia: Spanish for a student visa and DELE | Kalmykov Group', desc='A one-year Spanish course for a student visa, 20 lessons a week, and DELE preparation at AIP in Valencia. Send a request and the school will reply directly'),
     'euroace': dict(who='For people who already live here', facts=[('chat', 'conversation'), ('user', 'private lessons'), ('clock', 'Mon–Fri until 7:30 pm'), ('users', 'all levels')],
        has=[('chat', 'Conversation courses'), ('user', 'Private lessons'), ('users', 'Groups for all levels'), ('clock', 'Classes from 9 am to 7:30 pm')], tab=['Valencia residents', 'Conversation, private lessons', 'Mon–Fri until 7:30 pm'],
        title='Euroace Valencia: conversational Spanish and private lessons | Kalmykov Group', desc='Conversational Spanish at Euroace, Valencia: private lessons, all levels, classes Monday to Friday until 7:30 pm. Send a request and the school will reply directly')},
  tab=('Which school suits you', ['Best for', 'Format', 'Good to know']), st=['You choose a school', 'You send a request', 'The school contacts you'],
  fq=('Common questions', [('How do I choose a school?', 'If you need a student visa, look at AIP, which has a one-year course. If you need school accommodation, a summer camp for your child or the DELE exam on site, Españolé is a good fit. If you already live in Valencia and want conversational Spanish, choose Euroace'),
     ('How much does a course cost?', 'It depends on how many months you study, your timetable and whether you need accommodation. Send a request and the school will give you the exact price'), ('Who will contact me?', 'The school itself. Your request goes straight to them, and they reply wherever you chose: WhatsApp, Telegram, phone or email')]),
  back='All schools', has='What the school offers', oth='Other schools', fh='Contact the school', nm='First and last name', bd='Date of birth', ml='Email', tl='Phone', how='How should they contact you?', call='Phone call', tg='Telegram username', gl='Why do you need Spanish?', ch='Choose', goals=['Student visa / residency through studies', 'I already live in Spain and need Spanish', 'DELE exam', 'Summer camp for my child', 'Not sure yet, I need advice'],
  addm='Add an email or a comment', addt='Add a phone number or a comment', nt='Comment', ntp='For example, when you want to start and what your level is', ok='I agree to my data being processed and passed to the chosen school', pol='Privacy policy', polu='/en/legal.html', send='Send request', self_='The school will contact you directly', done='Request sent ✅', done2='The school will contact you as soon as they see it', bar='Send a request', up='Back to top',
  er=dict(nm='Please enter your name', bd='Please enter your date of birth', ml='Please check your email', tl='Please check your phone number', cc='Please add the country code, for example +44', tg='Please enter your Telegram username', ok='Please tick the consent box', go='Sending…', no='It did not go through, please try again'), mo='Menu', cl='Close'),
 'es': dict(src="((q.get('src')||'sitees'))", title='Escuelas de español en Valencia: cursos, visado de estudiante, DELE | Kalmykov Group', desc='Tres escuelas de español de confianza en Valencia: cursos para el visado de estudiante, preparación del DELE, conversación para residentes y campamento de verano para niños. Compara y envía tu solicitud',
  h1='Escuelas de español en Valencia', sub='Elige una escuela y envía tu solicitud', btn='Detalles y solicitud', alt='Valencia, naranjos y la torre del Miguelete',
  s={'espanole': dict(who='Cursos, alojamiento y campamento para niños', facts=[('user', 'cursos desde 16 años'), ('users', 'grupos de hasta 10'), ('cap', 'examen DELE en la escuela'), ('clock', 'mañana o tarde')],
        has=[('book', 'Cursos de español'), ('bed', 'Alojamiento de la escuela'), ('sun', 'Campamento de verano'), ('cap', 'Preparación para la universidad')], tab=['Cursos, alojamiento, campamento', 'Grupos de hasta 10', 'Examen DELE en la escuela'],
        title='Españolé International House Valencia: cursos de español, alojamiento, campamento, DELE | Kalmykov Group', desc='Cursos de español en Españolé International House, Valencia: grupos de hasta 10 personas, alojamiento, campamento de verano para niños y examen DELE en la propia escuela. Envía tu solicitud y la escuela te contactará'),
     'aip': dict(who='Para el visado de estudiante', facts=[('cal', 'curso anual'), ('book', '20 clases a la semana'), ('cap', 'preparación del DELE')],
        has=[('book', 'Cursos de español'), ('cal', 'Curso anual para el visado de estudiante'), ('cap', 'Preparación del examen DELE'), ('bed', 'Alojamiento durante el curso')], tab=['Visado de estudiante', '20 clases a la semana', 'Preparación del DELE'],
        title='AIP Language Institute Valencia: español para el visado de estudiante y DELE | Kalmykov Group', desc='Curso anual de español para el visado de estudiante, 20 clases a la semana, y preparación del DELE en AIP, Valencia. Envía tu solicitud y la escuela te responderá'),
     'euroace': dict(who='Para quien ya vive aquí', facts=[('chat', 'conversación'), ('user', 'clases particulares'), ('clock', 'lun–vie hasta las 19:30'), ('users', 'todos los niveles')],
        has=[('chat', 'Cursos de conversación'), ('user', 'Clases particulares'), ('users', 'Grupos para todos los niveles'), ('clock', 'Clases de 9:00 a 19:30')], tab=['Residentes en Valencia', 'Conversación, clases particulares', 'Lun–vie hasta las 19:30'],
        title='Euroace Valencia: español conversacional y clases particulares | Kalmykov Group', desc='Español conversacional en Euroace, Valencia: clases particulares, todos los niveles, de lunes a viernes hasta las 19:30. Envía tu solicitud y la escuela te responderá')},
  tab=('Qué escuela te conviene', ['Para quién', 'Formato', 'Lo destacado']), st=['Eliges una escuela', 'Envías la solicitud', 'La escuela te contacta'],
  fq=('Preguntas frecuentes', [('¿Cómo elijo la escuela?', 'Si necesitas el visado de estudiante, mira AIP, que tiene un curso anual. Si necesitas alojamiento, un campamento de verano para tu hijo o el examen DELE en el mismo sitio, te conviene Españolé. Si ya vives en Valencia y quieres practicar conversación, elige Euroace'),
     ('¿Cuánto cuesta un curso?', 'Depende de cuántos meses estudies, del horario y de si necesitas alojamiento. Envía la solicitud y la escuela te dará el precio exacto'), ('¿Quién me contactará?', 'La propia escuela. Tu solicitud le llega directamente y te responde donde hayas elegido: WhatsApp, Telegram, teléfono o correo')]),
  back='Todas las escuelas', has='Qué ofrece la escuela', oth='Otras escuelas', fh='Solicitud a la escuela', nm='Nombre y apellidos', bd='Fecha de nacimiento', ml='Correo electrónico', tl='Teléfono', how='¿Cómo prefieres que te contacten?', call='Llamada', tg='Usuario de Telegram', gl='¿Para qué necesitas el español?', ch='Elige', goals=['Visado de estudiante / residencia por estudios', 'Ya vivo en España y necesito español', 'Examen DELE', 'Campamento de verano para mi hijo', 'Aún no lo sé, necesito orientación'],
  addm='Añadir correo o comentario', addt='Añadir teléfono o comentario', nt='Comentario', ntp='Por ejemplo, cuándo quieres empezar y qué nivel tienes', ok='Acepto el tratamiento de mis datos, que recibirá la escuela elegida', pol='Política de privacidad', polu='/es/legal.html', send='Enviar solicitud', self_='La escuela te contactará directamente', done='Solicitud enviada ✅', done2='La escuela te contactará en cuanto la vea', bar='Enviar solicitud', up='Volver arriba',
  er=dict(nm='Escribe tu nombre y apellidos', bd='Indica tu fecha de nacimiento', ml='Revisa el correo electrónico', tl='Revisa el teléfono', cc='Añade el prefijo del país, por ejemplo +44', tg='Escribe tu usuario de Telegram', ok='Marca la casilla de consentimiento', go='Enviando…', no='No se ha enviado, inténtalo de nuevo'), mo='Menú', cl='Cerrar'),
}


def ramka(lang, urls, title, desc, body, og_img=None):
    """Общая рамка внутренней страницы: голова, шапка и подвал с главной того же языка. urls — адреса этой страницы на 4 языках. Годится для всех страниц нового вида."""
    f, home = HOME[lang]; h = (SITE / f).read_text(encoding='utf-8'); x = T[lang]
    head0 = h[:h.index('<body')]; css = re.search(r'<link rel="stylesheet" href="/glavnaya\.css[^>]*>', head0)[0]
    ga = head0[head0.index('<!-- GA4'):head0.rindex('</head>')]
    hdr = re.search(r'<header>.*?</header>', h, re.S)[0].replace('href="#', f'href="{home}#').replace(f'href="{home}#shkoly"', f'class="on" href="{home}#shkoly"', 1)
    lsw = ''.join(f'<a{" class=" + chr(34) + "on" + chr(34) if c == lang else ""} href="{urls[c]}" lang="{HL[c]}" hreflang="{HL[c]}">{c.upper()}</a>' for c in ('ru', 'ua', 'en', 'es'))
    hdr = re.sub(r'(<nav class="langsw"[^>]*>).*?(</nav>)', lambda m: m[1] + lsw + m[2], hdr, flags=re.S)
    foot = re.search(r'<footer>.*?</footer>', h, re.S)[0]
    tail = h[h.rindex('<!-- GA4'):]; tail = re.sub(r'<script src="/(?:kg-hotels|waform)\.js[^>]*></script>', '', tail)
    alt = ''.join(f'<link rel="alternate" hreflang="{HL[c]}" href="{BASE}{urls[c]}">' for c in ('ru', 'ua', 'en', 'es')) + f'<link rel="alternate" hreflang="x-default" href="{BASE}{urls["en"]}">'
    loc = {'ru': 'ru_RU', 'ua': 'uk_UA', 'en': 'en_GB', 'es': 'es_ES'}[lang]; img = og_img or f'{BASE}/og{"" if lang == "ru" else "-" + lang}.jpg'
    return (f'<!doctype html>\n<html lang="{HL[lang]}">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}">\n'
            f'<link rel="canonical" href="{BASE}{urls[lang]}">\n{alt}\n<meta property="og:title" content="{esc(title.split(" | ")[0])}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website"><meta property="og:locale" content="{loc}"><meta property="og:url" content="{BASE}{urls[lang]}"><meta property="og:image" content="{img}"><meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap">\n'
            f'{css}<link rel="stylesheet" href="/zayavki.css?v={CSS_V}">\n<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<meta name="theme-color" content="#FFFCF7">\n{ga}</head>\n'
            f'<body class="vnu">\n{hdr}\n<main id="top">\n{body}\n</main>{foot}\n'
            f'<button id="naverh" type="button" aria-label="{x["up"]}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M6 11l6-6 6 6"/><path d="M6 18l6-6 6 6"/></svg></button>\n'
            '<script>(function(){var $=function(i){return document.getElementById(i)},mb=$("mb"),nv=$("nav"),up=$("naverh");'
            f'function mk(o){{mb.setAttribute("aria-expanded",o);mb.classList.toggle("x",o);mb.lastChild.textContent=o?"{x["cl"]}":"{x["mo"]}"}}'
            'mb.onclick=function(){mk(nv.classList.toggle("on"))};nv.onclick=function(){nv.classList.remove("on");mk(false)};'
            'function sc(){up.classList.toggle("on",scrollY>700)}addEventListener("scroll",sc,{passive:true});sc();up.onclick=function(){scrollTo({top:0,behavior:"smooth"})}})()</script>\n' + tail)


NAZAD = {'ru': 'На главную', 'ua': 'На головну', 'en': 'Home', 'es': 'Inicio'}   # 29.12.2026, просьба Евгения: выход на главную слева вверху
nazad = lambda l: f'<a class="nz" data-nz href="{HOME[l][1]}">← {NAZAD[l]}</a>'
facts = lambda l: '<ul class="fk">' + ''.join(f'<li>{ico(k)}<span>{t}</span></li>' for k, t in l) + '</ul>'


def vse(lang):
    x = T[lang]; U = URL[lang]
    cards = ''.join(f'<a class="sk" href="{U(s)}"><img src="/img/g/shk-{s}.webp" alt="" width="1084" height="541"><span class="cx"><b>{NAME[s]}</b><small>{x["s"][s]["who"]}</small>{facts(x["s"][s]["facts"][:3])}<em>{x["btn"]}</em></span></a>' for s in SL)
    cards = re.sub(r'<ul class="fk">(.*?)</ul>', lambda m: '<span class="fk">' + m[1].replace('<li>', '<span>').replace('</li>', '</span>') + '</span>', cards)
    h, rows = x['tab']
    tab = (f'<section class="sr0"><h2>{h}</h2><div class="tw"><table><thead><tr><td></td>' + ''.join(f'<th scope="col">{SHORT[s]}</th>' for s in SL) + '</tr></thead><tbody>'
           + ''.join(f'<tr><th scope="row">{r}</th>' + ''.join(f'<td>{x["s"][s]["tab"][i]}</td>' for s in SL) + '</tr>' for i, r in enumerate(rows)) + '</tbody></table></div>'
           + '<div class="tm">' + ''.join(f'<div><b>{SHORT[s]}</b>' + ''.join(f'<p><small>{r}</small>{x["s"][s]["tab"][i]}</p>' for i, r in enumerate(rows)) + '</div>' for s in SL) + '</div></section>')
    st = '<section class="sg band"><ol>' + ''.join(f'<li>{ico(k)}<b>{t}</b></li>' for k, t in zip(('cap', 'pen', 'head'), x['st'])) + '</ol></section>'
    fq = f'<section class="fv"><h2>{x["fq"][0]}</h2>' + ''.join(f'<details><summary>{a}</summary><p>{b}</p></details>' for a, b in x['fq'][1]) + '</section>'
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in x['fq'][1]]}
    body = (f'{nazad(lang)}\n<section class="vv"><picture><source media="(max-width:700px)" srcset="/img/g/shkoly-verh-t.webp"><img src="/img/g/shkoly-verh.webp" alt="{x["alt"]}" width="2004" height="720" fetchpriority="high"></picture><div class="vp"><h1>{x["h1"]}</h1><p>{x["sub"]}</p></div></section>\n'
            f'<div class="sk3">{cards}</div>\n{tab}\n{st}\n{fq}\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
            # старые ссылки /shkoly/?school=aip ведут сразу к заявке; метку источника несём дальше
            '<script>(function(){var q=new URLSearchParams(location.search),s=(q.get("school")||"").toLowerCase(),r=q.get("src");document.querySelectorAll(".sk").forEach(function(a){if(r)a.href=a.getAttribute("href")+"?src="+encodeURIComponent(r);if(s&&a.pathname.split("/").indexOf(s)>0)location.replace(a.href)})})()</script>')
    return ramka(lang, {c: URL[c]('') for c in URL}, x['title'], x['desc'], body)


def odna(lang, s):
    x = T[lang]; U = URL[lang]; d = x['s'][s]; esp = s == 'espanole'
    inp = lambda i, l, t, a='': f'<label for="{i}">{l}</label><input type="{t}" id="{i}" {a}>'
    mail = inp('ml', x['ml'], 'email', 'autocomplete="email" maxlength="120"'); tel = inp('tl', x['tl'], 'tel', 'autocomplete="tel" inputmode="tel" maxlength="22" placeholder="+34 600 000 000"')
    how = ''.join(f'<button type="button" data-v="{v}" aria-pressed="false">{ico(k)}{t}</button>' for v, k, t in (('WhatsApp', 'wa', 'WhatsApp'), ('Telegram', 'tg', 'Telegram'), ('Звонок', 'tel', x['call']), ('Email', 'mail', 'Email')))
    goals = f'<option value="">{x["ch"]}</option>' + ''.join(f'<option value="{esc(g)}">{t}</option>' for g, t in zip(GOALS, x['goals']))
    form = (f'<section class="zf" id="zayavka"><h2>{x["fh"]}</h2><form id="frm" novalidate>' + inp('nm', x['nm'], 'text', 'autocomplete="name" maxlength="80"')
            + (tel if esp else inp('bd', x['bd'], 'date') + mail)
            + f'<p class="lb" id="hl">{x["how"]}</p><div class="hw" id="how" role="group" aria-labelledby="hl">{how}</div><div id="tgw" hidden>{inp("tg", x["tg"], "text", "maxlength=41 placeholder=@username")}</div>'
            f'<label for="gl">{x["gl"]}</label><select id="gl">{goals}</select><details class="dop" id="dop"><summary>{x["addm"] if esp else x["addt"]}</summary><div>{mail if esp else tel}<label for="nt">{x["nt"]}</label><textarea id="nt" maxlength="1000" placeholder="{x["ntp"]}"></textarea></div></details>'
            '<input type="text" id="ws" tabindex="-1" autocomplete="off" aria-hidden="true" class="lov">'
            f'<label class="sgl"><input type="checkbox" id="ok"><span>{x["ok"]}. <a href="{x["polu"]}" target="_blank">{x["pol"]}</a></span></label><p class="er" id="er" role="alert"></p><button class="go" type="submit" id="go">{x["send"]}</button><p class="sam">{x["self_"]}</p></form>'
            f'<p class="gt" id="dn" role="status" hidden><b>{x["done"]}</b>{x["done2"]}</p></section>')
    oth = ''.join(f'<a href="{U(o)}"><img src="/img/g/shk-{o}.webp" alt="" width="1084" height="541" loading="lazy"><b>{SHORT[o]}</b></a>' for o in SL if o != s)
    body = (f'<div class="nzr">{nazad(lang)}<a class="nz" href="{U("")}">← {x["back"]}</a></div>\n<div class="od"><div class="oa"><img src="/img/g/shk-{s}.webp" alt="" width="1084" height="541" fetchpriority="high"><h1>{NAME[s]}</h1><p>{d["who"]}</p></div>\n{form}\n'
            f'<div class="ob">{facts(d["facts"])}<h2>{x["has"]}</h2><ul class="hs">' + ''.join(f'<li>{ico(k)}<span>{t}</span></li>' for k, t in d['has']) + f'</ul></div></div>\n<section class="dr"><h2>{x["oth"]}</h2><div>{oth}</div></section>\n<a class="zb" id="zb" href="#zayavka">{x["bar"]}</a>\n')
    e = {k: v for k, v in x['er'].items()}
    js = """<script>(function(){var S='@S',E=@E,esp=S==='espanole',how='',q=new URLSearchParams(location.search),src=@SRC.replace(/[^a-z0-9]/gi,'').slice(0,20)||'site',$=function(i){return document.getElementById(i)};
if(q.get('src'))document.querySelectorAll('.dr a,.nz').forEach(function(a){a.href=a.getAttribute('href')+'?src='+encodeURIComponent(q.get('src'))});
document.querySelectorAll('#how button').forEach(function(b){b.onclick=function(){how=how===b.dataset.v?'':b.dataset.v;
document.querySelectorAll('#how button').forEach(function(x){var o=x.dataset.v===how;x.classList.toggle('on',o);x.setAttribute('aria-pressed',o)});$('tgw').hidden=how!=='Telegram';
if(esp?how==='Email':how==='WhatsApp'||how==='Звонок')$('dop').open=true}});
function bad(i,t){$('er').textContent=t;if(i)$(i).focus()}
$('frm').onsubmit=function(ev){ev.preventDefault();var n=$('nm').value.trim(),m=$('ml').value.trim(),p=$('tl').value.trim(),tg=$('tg').value.trim(),bd=$('bd')?$('bd').value:'',d=p.replace(/[^0-9]/g,''),nT=esp||how==='WhatsApp'||how==='Звонок',nM=!esp||how==='Email',ph='';
if(n.length<2)return bad('nm',E.nm);if(!esp&&!bd)return bad('bd',E.bd);
if((nM||m)&&!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(m)){if(esp)$('dop').open=true;return bad('ml',E.ml)}
if(nT||d){if(!esp)$('dop').open=true;if(d.length<8)return bad('tl',E.tl);
if(/^\\s*\\+/.test(p))ph='+'+d;else if(/^00/.test(d))ph='+'+d.slice(2);else if(/^34[6-9]\\d{8}$/.test(d))ph='+'+d;else if(/^[6-9]\\d{8}$/.test(d))ph='+34'+d;else return bad('tl',E.cc)}
if(how==='Telegram'&&tg.replace(/[^a-zA-Z0-9_]/g,'').length<3)return bad('tg',E.tg);if(!$('ok').checked)return bad('ok',E.ok);
var g=$('go'),t0=g.textContent;$('er').textContent='';g.disabled=true;g.textContent=E.go;
fetch('/p/shkola-zayavka',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({school:S,name:n,born:bd,mail:m,phone:ph,how:how,tgu:tg,goal:$('gl').value,note:$('nt').value,src:src,ok:true,website:$('ws').value})})
.then(function(r){if(!r.ok)throw 0;$('frm').hidden=true;$('dn').hidden=false;$('zb').remove();$('zayavka').scrollIntoView({block:'start'});try{gtag('event','generate_lead',{partner:'shkoly_'+S})}catch(x){}})
.catch(function(){g.disabled=false;g.textContent=t0;bad('',E.no)})};
var zb=$('zb');if('IntersectionObserver' in window)new IntersectionObserver(function(a){zb.classList.toggle('on',!a[0].isIntersecting)}).observe($('zayavka'))})()</script>"""
    js = js.replace('@SRC', x['src']).replace('@S', s).replace('@E', json.dumps(e, ensure_ascii=False))
    return ramka(lang, {c: URL[c](s) for c in URL}, d['title'], d['desc'], body + js)


def build():
    n = 0
    for lang in T:
        for s in ('',) + SL:
            p = SITE / FILE[lang](s); p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(odna(lang, s) if s else vse(lang), encoding='utf-8'); n += 1
    print('школы: страниц', n)
    import kanaly_niz; kanaly_niz.run_all()   # 01.01.2027: карточка Telegram-канала внизу и после заявки


if __name__ == '__main__': build()

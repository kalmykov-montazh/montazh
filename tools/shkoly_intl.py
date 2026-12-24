#!/usr/bin/env python3
# Языковые школы на английском и испанском (06.12.2026, решение Евгения: школы на EN и ES версиях сайта).
# Из русских страниц sait/shkoly/ (общая + 3 школы) делает:
#   sait/en/schools/{,espanole/,aip/,euroace/}index.html
#   sait/es/escuelas/{,espanole/,aip/,euroace/}index.html
# Форма та же: POST /p/shkola-zayavka, заявка уходит в выбранную школу. Внутренние значения (Звонок, цели)
# не меняем — сервер принимает только их; переводим только подписи. Метка источника по умолчанию siteen / sitees.
# Запуск после правки русских страниц школ: python3 tools/shkoly_intl.py
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
PAGES = ['', 'espanole/', 'aip/', 'euroace/']
DIR = {'en': 'en/schools', 'es': 'es/escuelas'}

GOALS = ['Учебная виза / ВНЖ через учёбу', 'Уже живу в Испании, нужен испанский', 'Экзамен DELE', 'Летний лагерь для ребёнка', 'Пока не знаю, нужна консультация']
GOAL_T = {
    'en': ['Student visa / residence through studies', 'I already live in Spain and need Spanish', 'DELE exam', 'Summer camp for my child', 'Not sure yet, I need advice'],
    'es': ['Visado de estudiante / residencia por estudios', 'Ya vivo en España y necesito español', 'Examen DELE (A2, B1, B2…)', 'Campamento de verano para mi hijo/a', 'Aún no lo sé, necesito asesoramiento'],
}

T = {
 'en': [
  ('Языковые школы в Валенсии — испанский, учебная виза, DELE | Kalmykov Group', 'Spanish language schools in Valencia — student visa, DELE, courses | Kalmykov Group'),
  ('Три проверенные языковые школы в Валенсии: курсы испанского для учебной визы, подготовка к DELE, разговорные курсы для тех, кто уже живёт в Испании, летний лагерь для детей. Оставьте заявку, школа ответит сама.',
   'Three trusted Spanish language schools in Valencia: courses for a student visa, DELE exam preparation, conversation classes for people already living in Spain, summer camp for kids. Send a request and the school will reply directly.'),
  ('Языковые школы в Валенсии — оставьте заявку', 'Spanish schools in Valencia — send a request'),
  ('AIP Language Institute в Валенсии — испанский для учебной визы и DELE | Kalmykov Group', 'AIP Language Institute Valencia — Spanish for a student visa and DELE | Kalmykov Group'),
  ('Курс испанского для учебной визы в Испании и подготовка к DELE в школе AIP, Валенсия. Оставьте заявку, школа ответит сама.', 'Spanish course for a student visa in Spain and DELE preparation at AIP, Valencia. Send a request and the school will reply directly.'),
  ('Españolé International House в Валенсии — курсы испанского, жильё, лагерь, DELE | Kalmykov Group', 'Españolé International House Valencia — Spanish courses, accommodation, summer camp, DELE | Kalmykov Group'),
  ('Курсы испанского в Españolé International House, Валенсия: жильё, летний лагерь для детей, DELE. Оставьте заявку, школа свяжется с вами.', 'Spanish courses at Españolé International House, Valencia: accommodation, summer camp for kids, DELE. Send a request and the school will contact you.'),
  ('Euroace в Валенсии — разговорный испанский, частные уроки, занятия вечером | Kalmykov Group', 'Euroace Valencia — conversational Spanish, private lessons, evening classes | Kalmykov Group'),
  ('Разговорный испанский в школе Euroace, Валенсия: частные уроки, занятия вечером. Оставьте заявку, школа ответит сама.', 'Conversational Spanish at Euroace, Valencia: private lessons, evening classes. Send a request and the school will reply directly.'),
  ('← На главную', '← Home'), ('← Все школы', '← All schools'),
  ('Языковые школы в Валенсии', 'Spanish language schools in Valencia'),
  ('Три школы, с которыми мы работаем напрямую. Выберите подходящую и оставьте заявку. Школа сама свяжется с вами и подберёт курс', 'Three schools we work with directly. Choose one and send a request. The school will contact you and help you pick a course'),
  ('Учебная виза и ВНЖ через учёбу', 'Student visa and residence through studies'), ('Экзамен DELE', 'DELE exam'),
  ('Курсы для тех, кто уже здесь', 'Courses for people already living here'), ('Лагерь для детей', 'Summer camp for kids'),
  ('1. Выберите школу', '1. Choose a school'), ('2. Заявка в ', '2. Request to '), ('Заявка в ', 'Request to '),
  ('Школа полного цикла: курсы от 16 лет, жильё от школы, летний лагерь для детей, подготовка к поступлению в вуз. Сама принимает экзамен DELE',
   'Full-service school: courses from age 16, school accommodation, summer camp for kids, university entrance preparation. An official DELE exam centre'),
  ('Годовой курс испанского для учебной визы, подготовка к DELE. Подходит тем, кто переезжает в Испанию через учёбу', 'One-year Spanish course for a student visa and DELE preparation. For people moving to Spain through studies'),
  ('Для тех, кто уже живёт в Валенсии: разговорные курсы, частные уроки, занятия до вечера, удобно совмещать с работой', 'For people already living in Valencia: conversation courses, private lessons, classes until the evening, easy to combine with work'),
  ('Школа полного цикла в центре Валенсии: курсы испанского от 16 лет, жильё от школы, летний лагерь для детей, подготовка к вузу. Школа сама принимает экзамен DELE. Оставьте заявку, с вами свяжутся по телефону',
   'Full-service school in central Valencia: Spanish courses from age 16, school accommodation, summer camp for kids, university preparation. The school is an official DELE exam centre. Send a request and they will call you'),
  ('Годовой курс испанского для учебной визы и подготовка к экзамену DELE. Оставьте заявку, школа сама свяжется с вами и подберёт курс', 'One-year Spanish course for a student visa and DELE exam preparation. Send a request and the school will contact you and help you choose a course'),
  ('Для тех, кто уже живёт в Валенсии: разговорные курсы, частные уроки, занятия до вечера. Удобно совмещать с работой. Оставьте заявку, школа сама свяжется с вами', 'For people already living in Valencia: conversation courses, private lessons, classes until the evening. Easy to combine with work. Send a request and the school will contact you'),
  ('Курсы от 16 лет', 'Courses from age 16'), ('Жильё от школы', 'School accommodation'), ('Центр DELE', 'DELE centre'),
  ('Годовой курс', 'One-year course'), ('Разговорный курс', 'Conversation course'), ('Частные уроки', 'Private lessons'),
  ('Всё включено', 'All-inclusive'), ('Учебная виза', 'Student visa'), ('Разговорный', 'Conversation'), ('Вечером', 'Evening classes'), ('Лагерь', 'Summer camp'),
  ('Имя и фамилия', 'First and last name'), ('Дата рождения', 'Date of birth'), ('Электронная почта', 'Email'), ('Номер телефона', 'Phone number'),
  ('Код страны', 'Country code'), ('>Другой<', '>Other<'), ('Как с вами удобнее связаться?', 'How should the school contact you?'),
  ('>Звонок<', '>Call<'), ('Имя пользователя в Telegram', 'Telegram username'), ('Зачем вам испанский?', 'Why do you need Spanish?'),
  ('(необязательно)', '(optional)'), ('>Выберите<', '>Choose<'), ('Комментарий', 'Comment'),
  ('Например, с какого месяца хотите начать и какой у вас уровень', 'For example, when you want to start and your current level'),
  ('Я согласен(на) на обработку моих данных для рассмотрения заявки и связи со мной. Данные получает выбранная языковая школа.', 'I agree to the processing of my data to handle this request and contact me. The data goes to the selected language school.'),
  ('Политика конфиденциальности', 'Privacy policy'), ('Отправить заявку', 'Send request'),
  ('Заявка отправлена ✅', 'Request sent ✅'), ('Школа свяжется с вами, как только увидит заявку', 'The school will contact you as soon as they see it'),
  ("'Выберите школу'", "'Choose a school'"), ("'Укажите имя и фамилию'", "'Enter your first and last name'"), ("'Укажите дату рождения'", "'Enter your date of birth'"),
  ("'Проверьте электронную почту'", "'Check your email'"), ("'Проверьте номер телефона'", "'Check your phone number'"),
  ("'Укажите имя пользователя в Telegram'", "'Enter your Telegram username'"), ("'Отметьте согласие на обработку данных'", "'Please tick the consent box'"),
  ("'Отправляю…'", "'Sending…'"), ("'Не отправилось, попробуйте ещё раз'", "'Not sent, please try again'"), ('Наверх', 'Top'),
 ],
 'es': [
  ('Языковые школы в Валенсии — испанский, учебная виза, DELE | Kalmykov Group', 'Escuelas de español en Valencia — visado de estudiante, DELE, cursos | Kalmykov Group'),
  ('Три проверенные языковые школы в Валенсии: курсы испанского для учебной визы, подготовка к DELE, разговорные курсы для тех, кто уже живёт в Испании, летний лагерь для детей. Оставьте заявку, школа ответит сама.',
   'Tres escuelas de español de confianza en Valencia: cursos para el visado de estudiante, preparación del DELE, cursos de conversación para quien ya vive en España y campamento de verano para niños. Deja tu solicitud y la escuela te responde directamente.'),
  ('Языковые школы в Валенсии — оставьте заявку', 'Escuelas de español en Valencia — deja tu solicitud'),
  ('AIP Language Institute в Валенсии — испанский для учебной визы и DELE | Kalmykov Group', 'AIP Language Institute Valencia — español para el visado de estudiante y DELE | Kalmykov Group'),
  ('Курс испанского для учебной визы в Испании и подготовка к DELE в школе AIP, Валенсия. Оставьте заявку, школа ответит сама.', 'Curso de español para el visado de estudiante en España y preparación del DELE en AIP, Valencia. Deja tu solicitud y la escuela te responde directamente.'),
  ('Españolé International House в Валенсии — курсы испанского, жильё, лагерь, DELE | Kalmykov Group', 'Españolé International House Valencia — cursos de español, alojamiento, campamento, DELE | Kalmykov Group'),
  ('Курсы испанского в Españolé International House, Валенсия: жильё, летний лагерь для детей, DELE. Оставьте заявку, школа свяжется с вами.', 'Cursos de español en Españolé International House, Valencia: alojamiento, campamento de verano para niños, DELE. Deja tu solicitud y la escuela te contactará.'),
  ('Euroace в Валенсии — разговорный испанский, частные уроки, занятия вечером | Kalmykov Group', 'Euroace Valencia — español conversacional, clases particulares, horario de tarde | Kalmykov Group'),
  ('Разговорный испанский в школе Euroace, Валенсия: частные уроки, занятия вечером. Оставьте заявку, школа ответит сама.', 'Español conversacional en Euroace, Valencia: clases particulares y por la tarde. Deja tu solicitud y la escuela te responde directamente.'),
  ('← На главную', '← Inicio'), ('← Все школы', '← Todas las escuelas'),
  ('Языковые школы в Валенсии', 'Escuelas de español en Valencia'),
  ('Три школы, с которыми мы работаем напрямую. Выберите подходящую и оставьте заявку. Школа сама свяжется с вами и подберёт курс', 'Tres escuelas con las que trabajamos directamente. Elige una y deja tu solicitud. La escuela te contactará y te ayudará a elegir el curso'),
  ('Учебная виза и ВНЖ через учёбу', 'Visado de estudiante y residencia por estudios'), ('Экзамен DELE', 'Examen DELE'),
  ('Курсы для тех, кто уже здесь', 'Cursos para quien ya vive aquí'), ('Лагерь для детей', 'Campamento para niños'),
  ('1. Выберите школу', '1. Elige una escuela'), ('2. Заявка в ', '2. Solicitud a '), ('Заявка в ', 'Solicitud a '),
  ('Школа полного цикла: курсы от 16 лет, жильё от школы, летний лагерь для детей, подготовка к поступлению в вуз. Сама принимает экзамен DELE',
   'Escuela completa: cursos desde 16 años, alojamiento de la escuela, campamento de verano para niños, preparación para la universidad. Centro examinador oficial del DELE'),
  ('Годовой курс испанского для учебной визы, подготовка к DELE. Подходит тем, кто переезжает в Испанию через учёбу', 'Curso anual de español para el visado de estudiante y preparación del DELE. Para quien se muda a España por estudios'),
  ('Для тех, кто уже живёт в Валенсии: разговорные курсы, частные уроки, занятия до вечера, удобно совмещать с работой', 'Para quien ya vive en Valencia: cursos de conversación, clases particulares, horario hasta la tarde, fácil de compaginar con el trabajo'),
  ('Школа полного цикла в центре Валенсии: курсы испанского от 16 лет, жильё от школы, летний лагерь для детей, подготовка к вузу. Школа сама принимает экзамен DELE. Оставьте заявку, с вами свяжутся по телефону',
   'Escuela completa en el centro de Valencia: cursos de español desde 16 años, alojamiento, campamento de verano para niños, preparación para la universidad. Centro examinador oficial del DELE. Deja tu solicitud y te llamarán'),
  ('Годовой курс испанского для учебной визы и подготовка к экзамену DELE. Оставьте заявку, школа сама свяжется с вами и подберёт курс', 'Curso anual de español para el visado de estudiante y preparación del examen DELE. Deja tu solicitud y la escuela te contactará y te ayudará a elegir el curso'),
  ('Для тех, кто уже живёт в Валенсии: разговорные курсы, частные уроки, занятия до вечера. Удобно совмещать с работой. Оставьте заявку, школа сама свяжется с вами', 'Para quien ya vive en Valencia: cursos de conversación, clases particulares, horario hasta la tarde. Fácil de compaginar con el trabajo. Deja tu solicitud y la escuela te contactará'),
  ('Курсы от 16 лет', 'Cursos desde 16 años'), ('Жильё от школы', 'Alojamiento de la escuela'), ('Центр DELE', 'Centro DELE'),
  ('Годовой курс', 'Curso anual'), ('Разговорный курс', 'Curso de conversación'), ('Частные уроки', 'Clases particulares'),
  ('Всё включено', 'Todo incluido'), ('Учебная виза', 'Visado de estudiante'), ('Разговорный', 'Conversación'), ('Вечером', 'Por la tarde'), ('Лагерь', 'Campamento'),
  ('Имя и фамилия', 'Nombre y apellidos'), ('Дата рождения', 'Fecha de nacimiento'), ('Электронная почта', 'Correo electrónico'), ('Номер телефона', 'Teléfono'),
  ('Код страны', 'Prefijo del país'), ('>Другой<', '>Otro<'), ('Как с вами удобнее связаться?', '¿Cómo prefieres que te contacten?'),
  ('>Звонок<', '>Llamada<'), ('Имя пользователя в Telegram', 'Usuario de Telegram'), ('Зачем вам испанский?', '¿Para qué necesitas el español?'),
  ('(необязательно)', '(opcional)'), ('>Выберите<', '>Elige<'), ('Комментарий', 'Comentario'),
  ('Например, с какого месяца хотите начать и какой у вас уровень', 'Por ejemplo, cuándo quieres empezar y qué nivel tienes'),
  ('Я согласен(на) на обработку моих данных для рассмотрения заявки и связи со мной. Данные получает выбранная языковая школа.', 'Acepto el tratamiento de mis datos para gestionar la solicitud y contactarme. Los datos los recibe la escuela elegida.'),
  ('Политика конфиденциальности', 'Política de privacidad'), ('Отправить заявку', 'Enviar solicitud'),
  ('Заявка отправлена ✅', 'Solicitud enviada ✅'), ('Школа свяжется с вами, как только увидит заявку', 'La escuela te contactará en cuanto la vea'),
  ("'Выберите школу'", "'Elige una escuela'"), ("'Укажите имя и фамилию'", "'Escribe tu nombre y apellidos'"), ("'Укажите дату рождения'", "'Indica tu fecha de nacimiento'"),
  ("'Проверьте электронную почту'", "'Revisa el correo electrónico'"), ("'Проверьте номер телефона'", "'Revisa el teléfono'"),
  ("'Укажите имя пользователя в Telegram'", "'Escribe tu usuario de Telegram'"), ("'Отметьте согласие на обработку данных'", "'Marca la casilla de consentimiento'"),
  ("'Отправляю…'", "'Enviando…'"), ("'Не отправилось, попробуйте ещё раз'", "'No se ha enviado, inténtalo de nuevo'"), ('Наверх', 'Arriba'),
 ],
}
CYR = re.compile('[а-яА-ЯёЁ]')


def build(lang):
    base = '/' + DIR[lang] + '/'
    left = set()
    for pg in PAGES:
        s = (SITE / 'shkoly' / pg / 'index.html').read_text(encoding='utf-8')
        import kg_v2; s = kg_v2.strip(s)   # 10.12.2026: образец без шапки v2
        # цели: значение остаётся русским (сервер принимает только его), подпись — на языке страницы
        for ru, tr in zip(GOALS, GOAL_T[lang]):
            s = s.replace(f'<option>{ru}</option>', f'<option value="@@G{GOALS.index(ru)}@@">{tr}</option>')
        s = s.replace('<option value="">Выберите</option>', '<option value="">' + ('Choose' if lang == 'en' else 'Elige') + '</option>')
        for a, b in sorted(T[lang], key=lambda x: -len(x[0])):
            s = s.replace(a, b)
        for i, ru in enumerate(GOALS):
            s = s.replace(f'@@G{i}@@', ru)
        s = re.sub(r'<html lang="[^"]*"', f'<html lang="{lang}"', s, count=1)
        s = s.replace('href="/shkoly/', f'href="{base}').replace('https://kalmykovgroup.com/shkoly/', f'https://kalmykovgroup.com{base}')
        s = s.replace('<a class="back" href="/">', f'<a class="back" href="/{lang}/">')
        s = s.replace('/privacidad.html', f'/{lang}/legal.html')
        s = s.replace("(q.get('src')||'site')", f"(q.get('src')||'site{lang}')")
        s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', s)
        s = s.replace('<meta name="robots" content="noindex">', '')
        out = SITE / DIR[lang] / pg; out.mkdir(parents=True, exist_ok=True)
        (out / 'index.html').write_text(s, encoding='utf-8')
        body = re.sub(r'<script.*?</script>|<style.*?</style>|<option value="[^"]*">', '', s, flags=re.S)
        left |= set(x.strip() for x in re.findall(r'>([^<>]*[а-яА-ЯёЁ][^<>]*)<', body))
    return sorted(left)


if __name__ == '__main__':
    for lang in ('en', 'es'):
        left = build(lang)
        print(lang, 'готово; без перевода:', left[:20])
    try:  # 10.12.2026: единый вид v2 (tools/kg_v2.py)
        import kg_v2; kg_v2.run_all()
    except Exception as e: print('kg_v2:', e)

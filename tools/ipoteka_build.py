#!/usr/bin/env python3
# Форма ипотеки (Максим Жосан, Harbor One) на 4 языках — решение Евгения 03.12.2026:
# Максим работает и с испано-, и с англоязычными клиентами («можно английский и испанский также»).
# Источник — русская страница sait/ipoteka/index.html. Скрипт делает:
#   sait/ipoteka/ua.html, sait/en/mortgage/index.html, sait/es/hipoteca/index.html
# Значения «Как связаться» и «Этап покупки» уходят на сервер по-русски (Максим читает таблицу по-русски),
# на экране — перевод. Язык клиента сервер пишет в карточку и в столбец «Откуда» (functions/p/ipoteka-zayavka.js).
# Поменяли русскую страницу — запустить: python3 tools/ipoteka_build.py
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
BASE = 'https://kalmykovgroup.com'
OUT = {'ua': SITE / 'ipoteka' / 'ua.html', 'en': SITE / 'en' / 'mortgage' / 'index.html', 'es': SITE / 'es' / 'hipoteca' / 'index.html'}
URL = {'ru': '/ipoteka/', 'ua': '/ipoteka/ua', 'en': '/en/mortgage/', 'es': '/es/hipoteca/'}
HOME = {'ua': '/ua', 'en': '/en/', 'es': '/es/'}
HTML_LANG = {'ua': 'uk', 'en': 'en', 'es': 'es'}
PRIV = {'ua': '/privacidad.html', 'en': '/en/legal.html', 'es': '/es/legal.html'}

STAGES = ['Пока изучаю рынок и оцениваю возможности', 'Активно ищу объект', 'Уже выбрал подходящий объект',
          'Согласовываю цену с продавцом', 'Направил предложение продавцу', 'Внёс резерв за объект',
          'Подписал договор arras', 'Уже обращался в банк за ипотекой', 'Другое']
HOW = ['Звонок', 'Email', 'WhatsApp', 'Telegram']

T = {
 'ua': {
  'Ипотека в Испании — бесплатная первичная оценка | Kalmykov Group': 'Іпотека в Іспанії — безкоштовна первинна оцінка | Kalmykov Group',
  'Ипотечный брокер подберёт банк и условия в Испании для резидентов и нерезидентов. Оставьте заявку на бесплатную первичную оценку.':
   'Іпотечний брокер підбере банк і умови в Іспанії для резидентів і нерезидентів. Залиште заявку на безкоштовну первинну оцінку.',
  'Ипотека в Испании — оставьте заявку': 'Іпотека в Іспанії — залиште заявку',
  '← На главную': '← На головну',
  'Ипотека в Испании': 'Іпотека в Іспанії',
  'Ипотечный брокер подберёт банк и условия под вашу ситуацию. Работает и с резидентами, и с нерезидентами. Оставьте заявку, и специалист свяжется с вами, как только её увидит':
   'Іпотечний брокер підбере банк і умови під вашу ситуацію. Працює і з резидентами, і з нерезидентами. Залиште заявку, і спеціаліст зв’яжеться з вами, щойно її побачить',
  'Первичная оценка бесплатно': 'Первинна оцінка безкоштовно', 'Сравнение нескольких банков': 'Порівняння кількох банків',
  'Для резидентов и нерезидентов': 'Для резидентів і нерезидентів',
  'Заявка на первичную оценку': 'Заявка на первинну оцінку',
  'Имя и фамилия <i>': 'Ім’я та прізвище <i>', 'Электронная почта <i>': 'Електронна пошта <i>', 'Номер телефона <i>': 'Номер телефону <i>',
  'Код страны': 'Код країни', '>Другой<': '>Інший<',
  'Как с вами удобнее связаться?': 'Як з вами зручніше зв’язатися?',
  'Имя пользователя в Telegram <i>': 'Ім’я користувача в Telegram <i>',
  'На каком этапе находится ваша покупка? <i>': 'На якому етапі ваша покупка? <i>',
  'Выберите этап покупки': 'Виберіть етап покупки', 'Выберите этап': 'Виберіть етап',
  'Дополнительная информация <span class="muted">(необязательно)': 'Додаткова інформація <span class="muted">(необов’язково)',
  'Например, где работаете, какой доход, какую сумму планируете взять': 'Наприклад, де працюєте, який дохід, яку суму плануєте взяти',
  'Я согласен(на) на обработку моих данных для рассмотрения заявки и связи со мной. Данные получает специалист по ипотеке. ':
   'Я погоджуюся на обробку моїх даних для розгляду заявки та зв’язку зі мною. Дані отримує спеціаліст з іпотеки. ',
  'Политика конфиденциальности': 'Політика конфіденційності',
  'Отправить заявку': 'Надіслати заявку', 'Отправляю…': 'Надсилаю…',
  'Заявка отправлена ✅': 'Заявку надіслано ✅', 'Специалист свяжется с вами, как только увидит заявку': 'Спеціаліст зв’яжеться з вами, щойно побачить заявку',
  'Укажите имя и фамилию': 'Вкажіть ім’я та прізвище', 'Проверьте электронную почту': 'Перевірте електронну пошту',
  'Проверьте номер телефона': 'Перевірте номер телефону', 'Укажите имя пользователя в Telegram': 'Вкажіть ім’я користувача в Telegram',
  'Отметьте согласие на обработку данных': 'Позначте згоду на обробку даних', 'Не отправилось, попробуйте ещё раз': 'Не надіслалося, спробуйте ще раз',
  'aria-label="Наверх"': 'aria-label="Нагору"', '</svg>Наверх</button>': '</svg>Нагору</button>',
  '@@Звонок@@': 'Дзвінок', '@@Email@@': 'Email', '@@WhatsApp@@': 'WhatsApp', '@@Telegram@@': 'Telegram',
  '@@Пока изучаю рынок и оцениваю возможности@@': 'Поки вивчаю ринок і оцінюю можливості', '@@Активно ищу объект@@': 'Активно шукаю об’єкт',
  '@@Уже выбрал подходящий объект@@': 'Вже вибрав відповідний об’єкт', '@@Согласовываю цену с продавцом@@': 'Узгоджую ціну з продавцем',
  '@@Направил предложение продавцу@@': 'Надіслав пропозицію продавцю', '@@Внёс резерв за объект@@': 'Вніс резерв за об’єкт',
  '@@Подписал договор arras@@': 'Підписав договір arras (завдаток)', '@@Уже обращался в банк за ипотекой@@': 'Вже звертався в банк по іпотеку',
  '@@Другое@@': 'Інше',
 },
 'en': {
  'Ипотека в Испании — бесплатная первичная оценка | Kalmykov Group': 'Mortgage in Spain — free initial assessment | Kalmykov Group',
  'Ипотечный брокер подберёт банк и условия в Испании для резидентов и нерезидентов. Оставьте заявку на бесплатную первичную оценку.':
   'A mortgage broker finds the right bank and terms in Spain for residents and non-residents. Send a request for a free initial assessment.',
  'Ипотека в Испании — оставьте заявку': 'Mortgage in Spain — send a request',
  '← На главную': '← Home',
  'Ипотека в Испании': 'Mortgage in Spain',
  'Ипотечный брокер подберёт банк и условия под вашу ситуацию. Работает и с резидентами, и с нерезидентами. Оставьте заявку, и специалист свяжется с вами, как только её увидит':
   'A mortgage broker will find the bank and terms that fit your situation. Works with residents and non-residents. Send a request and the specialist will contact you as soon as they see it',
  'Первичная оценка бесплатно': 'Free initial assessment', 'Сравнение нескольких банков': 'Several banks compared',
  'Для резидентов и нерезидентов': 'Residents and non-residents',
  'Заявка на первичную оценку': 'Request a free assessment',
  'Имя и фамилия <i>': 'Full name <i>', 'Электронная почта <i>': 'Email <i>', 'Номер телефона <i>': 'Phone number <i>',
  'Код страны': 'Country code', '>Другой<': '>Other<',
  'Как с вами удобнее связаться?': 'How would you prefer to be contacted?',
  'Имя пользователя в Telegram <i>': 'Telegram username <i>',
  'На каком этапе находится ваша покупка? <i>': 'What stage is your purchase at? <i>',
  'Выберите этап покупки': 'Choose the purchase stage', 'Выберите этап': 'Choose a stage',
  'Дополнительная информация <span class="muted">(необязательно)': 'Additional information <span class="muted">(optional)',
  'Например, где работаете, какой доход, какую сумму планируете взять': 'For example: where you work, your income, how much you plan to borrow',
  'Я согласен(на) на обработку моих данных для рассмотрения заявки и связи со мной. Данные получает специалист по ипотеке. ':
   'I agree to the processing of my data to review this request and contact me. The data is received by the mortgage specialist. ',
  'Политика конфиденциальности': 'Privacy policy',
  'Отправить заявку': 'Send request', 'Отправляю…': 'Sending…',
  'Заявка отправлена ✅': 'Request sent ✅', 'Специалист свяжется с вами, как только увидит заявку': 'The specialist will contact you as soon as they see your request',
  'Укажите имя и фамилию': 'Please enter your full name', 'Проверьте электронную почту': 'Please check your email',
  'Проверьте номер телефона': 'Please check your phone number', 'Укажите имя пользователя в Telegram': 'Please enter your Telegram username',
  'Отметьте согласие на обработку данных': 'Please tick the consent box', 'Не отправилось, попробуйте ещё раз': 'Not sent, please try again',
  'aria-label="Наверх"': 'aria-label="Back to top"', '</svg>Наверх</button>': '</svg>Top</button>',
  '@@Звонок@@': 'Phone call', '@@Email@@': 'Email', '@@WhatsApp@@': 'WhatsApp', '@@Telegram@@': 'Telegram',
  '@@Пока изучаю рынок и оцениваю возможности@@': 'Just exploring the market and my options', '@@Активно ищу объект@@': 'Actively looking for a property',
  '@@Уже выбрал подходящий объект@@': 'Already found a suitable property', '@@Согласовываю цену с продавцом@@': 'Negotiating the price with the seller',
  '@@Направил предложение продавцу@@': 'Made an offer to the seller', '@@Внёс резерв за объект@@': 'Paid a reservation deposit',
  '@@Подписал договор arras@@': 'Signed the arras (deposit) contract', '@@Уже обращался в банк за ипотекой@@': 'Already applied to a bank for a mortgage',
  '@@Другое@@': 'Other',
 },
 'es': {
  'Ипотека в Испании — бесплатная первичная оценка | Kalmykov Group': 'Hipoteca en España — estudio inicial gratuito | Kalmykov Group',
  'Ипотечный брокер подберёт банк и условия в Испании для резидентов и нерезидентов. Оставьте заявку на бесплатную первичную оценку.':
   'Un bróker hipotecario busca el banco y las condiciones adecuadas en España para residentes y no residentes. Solicita un estudio inicial gratuito.',
  'Ипотека в Испании — оставьте заявку': 'Hipoteca en España — envía tu solicitud',
  '← На главную': '← Inicio',
  'Ипотека в Испании': 'Hipoteca en España',
  'Ипотечный брокер подберёт банк и условия под вашу ситуацию. Работает и с резидентами, и с нерезидентами. Оставьте заявку, и специалист свяжется с вами, как только её увидит':
   'Un bróker hipotecario busca el banco y las condiciones que encajan con tu situación. Trabaja con residentes y no residentes. Envía tu solicitud y el especialista te contactará en cuanto la vea',
  'Первичная оценка бесплатно': 'Estudio inicial gratis', 'Сравнение нескольких банков': 'Comparamos varios bancos',
  'Для резидентов и нерезидентов': 'Residentes y no residentes',
  'Заявка на первичную оценку': 'Solicitud de estudio inicial',
  'Имя и фамилия <i>': 'Nombre y apellidos <i>', 'Электронная почта <i>': 'Correo electrónico <i>', 'Номер телефона <i>': 'Teléfono <i>',
  'Код страны': 'Prefijo del país', '>Другой<': '>Otro<',
  'Как с вами удобнее связаться?': '¿Cómo prefieres que te contactemos?',
  'Имя пользователя в Telegram <i>': 'Usuario de Telegram <i>',
  'На каком этапе находится ваша покупка? <i>': '¿En qué fase está tu compra? <i>',
  'Выберите этап покупки': 'Elige la fase de la compra', 'Выберите этап': 'Elige una fase',
  'Дополнительная информация <span class="muted">(необязательно)': 'Información adicional <span class="muted">(opcional)',
  'Например, где работаете, какой доход, какую сумму планируете взять': 'Por ejemplo: dónde trabajas, tus ingresos, qué importe quieres pedir',
  'Я согласен(на) на обработку моих данных для рассмотрения заявки и связи со мной. Данные получает специалист по ипотеке. ':
   'Acepto el tratamiento de mis datos para estudiar la solicitud y contactarme. Los datos los recibe el especialista hipotecario. ',
  'Политика конфиденциальности': 'Política de privacidad',
  'Отправить заявку': 'Enviar solicitud', 'Отправляю…': 'Enviando…',
  'Заявка отправлена ✅': 'Solicitud enviada ✅', 'Специалист свяжется с вами, как только увидит заявку': 'El especialista te contactará en cuanto vea tu solicitud',
  'Укажите имя и фамилию': 'Indica tu nombre y apellidos', 'Проверьте электронную почту': 'Revisa el correo electrónico',
  'Проверьте номер телефона': 'Revisa el número de teléfono', 'Укажите имя пользователя в Telegram': 'Indica tu usuario de Telegram',
  'Отметьте согласие на обработку данных': 'Marca la casilla de consentimiento', 'Не отправилось, попробуйте ещё раз': 'No se ha enviado, inténtalo de nuevo',
  'aria-label="Наверх"': 'aria-label="Subir"', '</svg>Наверх</button>': '</svg>Subir</button>',
  '@@Звонок@@': 'Llamada', '@@Email@@': 'Email', '@@WhatsApp@@': 'WhatsApp', '@@Telegram@@': 'Telegram',
  '@@Пока изучаю рынок и оцениваю возможности@@': 'Estoy explorando el mercado y mis opciones', '@@Активно ищу объект@@': 'Busco vivienda activamente',
  '@@Уже выбрал подходящий объект@@': 'Ya he elegido una vivienda', '@@Согласовываю цену с продавцом@@': 'Negociando el precio con el vendedor',
  '@@Направил предложение продавцу@@': 'He hecho una oferta al vendedor', '@@Внёс резерв за объект@@': 'He pagado la reserva',
  '@@Подписал договор arras@@': 'He firmado el contrato de arras', '@@Уже обращался в банк за ипотекой@@': 'Ya he pedido la hipoteca a un banco',
  '@@Другое@@': 'Otro',
 },
}


def alts():
    return ''.join(f'<link rel="alternate" hreflang="{h}" href="{BASE}{URL[k]}">'
                   for k, h in (('ru', 'ru'), ('ua', 'uk'), ('en', 'en'), ('es', 'es'))) + \
        f'<link rel="alternate" hreflang="x-default" href="{BASE}{URL["en"]}">'


def build(lang, src):
    s = re.sub(r'<link rel="alternate" hreflang[^>]*>', '', src)   # метки ставим в конце: замена адреса ниже портила ru-метку (11.12.2026)
    for st in STAGES:
        s = s.replace(f'<option>{st}</option>', f'<option value="{st}">@@{st}@@</option>')
    for h in HOW:
        s = s.replace(f'data-v="{h}">{h}</button>', f'data-v="{h}">@@{h}@@</button>')
    for a, b in sorted(T[lang].items(), key=lambda x: -len(x[0])):
        s = s.replace(a, b)
    s = s.replace('<html lang="ru"', f'<html lang="{HTML_LANG[lang]}"')
    s = s.replace(f'href="{BASE}/ipoteka/"', f'href="{BASE}{URL[lang]}"')
    s = s.replace('content="https://kalmykovgroup.com/ipoteka/"', f'content="{BASE}{URL[lang]}"')
    s = s.replace('<link rel="canonical"', alts() + '<link rel="canonical"', 1)
    s = s.replace('<a class="back" href="/">', f'<a class="back" href="{HOME[lang]}">')
    s = s.replace('href="/privacidad.html"', f'href="{PRIV[lang]}"')
    s = s.replace("src:src,ok:true", f"src:src,lang:'{lang}',ok:true")
    left = [x for x in re.findall(r'[А-Яа-яЁё][^<>"\'{};=]*', re.sub(r'<script>\(function\(\)\{var b=document.getElementById\(\'kgck\'\).*?</script>|<!--.*?-->|value="[^"]*"|data-v="[^"]*"', '', s, flags=re.S))]
    if lang == 'ua': left = [x for x in left if re.search('[ыэъё]', x)]   # украинский тоже кириллица — ловим только русские буквы
    return s, left


def main():
    ru = SITE / 'ipoteka' / 'index.html'
    src = ru.read_text(encoding='utf-8')
    import kg_v2; src = kg_v2.strip(src)   # 10.12.2026: образец без шапки v2
    # русская: тоже с hreflang на все языки
    r = re.sub(r'<link rel="alternate" hreflang[^>]*>', '', src).replace('<link rel="canonical"', alts() + '<link rel="canonical"', 1)
    ru.write_text(r, encoding='utf-8')
    for lang, f in OUT.items():
        s, left = build(lang, src)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(s, encoding='utf-8')
        print(lang, f.relative_to(SITE), ('— без перевода: ' + str(left)) if left else '— всё переведено')
    sm = SITE / 'sitemap.xml'
    t = sm.read_text(encoding='utf-8')
    for u in URL.values():
        if f'<loc>{BASE}{u}</loc>' not in t:
            t = t.replace('</urlset>', f'<url><loc>{BASE}{u}</loc></url>\n</urlset>')
    sm.write_text(t, encoding='utf-8')


if __name__ == '__main__':
    main()
    try:  # 10.12.2026: единый вид v2 (tools/kg_v2.py)
        import kg_v2; kg_v2.run_all()
    except Exception as e: print('kg_v2:', e)

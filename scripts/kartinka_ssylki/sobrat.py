# Картинка, которую видно, когда кидаешь ссылку на сайт (28.12.2026, 4 языка)
# Запуск: python3 scripts/kartinka_ssylki/sobrat.py — файлы лягут в sait/ (og.jpg, og-ua.jpg, og-en.jpg, og-es.jpg)
import os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T={'og':('ru','Евгений Калмыков · Валенсия','Проверенные сервисы для переезда, жизни и&nbsp;путешествий','ВНЖ · Жильё · Ипотека · Отели · Билеты'),
'og-ua':('uk','Євген Калмиков · Валенсія','Перевірені сервіси для переїзду, життя та подорожей','ВНЖ · Житло · Іпотека · Готелі · Квитки'),
'og-en':('en','Ievgen Kalmykov · Valencia','Trusted services for moving to, living in and travelling around Spain','Lawyers · Mortgage · Schools · Hotels · Flights'),
'og-es':('es','Ievgen Kalmykov · Valencia','Servicios de confianza para mudarse, vivir y viajar por España','Abogados · Hipoteca · Escuelas · Hoteles · Vuelos')}
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
  pg=b.new_page(viewport={'width':1200,'height':630})
  for n,(l,a,t,s) in T.items():
    h=f'''<html lang={l}><style>@font-face{{font-family:U;src:url(file://{R}/fonts/unbounded-800.ttf)}}@font-face{{font-family:M;src:url(file://{R}/fonts/manrope-var.ttf);font-weight:200 800}}
*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;background:#101F3B;position:relative;overflow:hidden;font-family:M;color:#fff}}
.f{{position:absolute;right:0;top:0;width:500px;height:630px;background:url(file://{R}/sait/photo.jpeg) 40% 0/560px auto;background-position:-20px -112px}}
.g{{position:absolute;right:499px;top:0;width:6px;height:630px;background:#D6B15C}}
.t{{position:absolute;left:60px;top:58px;width:590px;height:514px;display:flex;flex-direction:column}}
.k{{align-self:flex-start;border:2px solid #D6B15C;color:#F0D48A;border-radius:99px;padding:9px 20px;font-size:23px;font-weight:700}}
h1{{font:800 56px/1.05 U;margin:30px 0 24px;white-space:nowrap}}p{{font-size:39px;line-height:1.26;font-weight:700}}
.s{{margin-top:24px;font-size:22px;font-weight:600;color:#C9D3E6;white-space:nowrap}}.u{{margin-top:auto;font-size:31px;font-weight:800;color:#F0D48A}}</style>
<div class=f></div><div class=g></div><div class=t><div class=k>{a}</div><h1>Kalmykov Group</h1><p>{t}</p><div class=s>{s}</div><div class=u>kalmykovgroup.com</div></div>'''
    open('/tmp/og_x.html','w').write(h);pg.goto('file:///tmp/og_x.html');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(300)
    print(n,pg.evaluate("[...document.querySelectorAll('.t *')].map(e=>[e.className||e.tagName,e.scrollWidth])"))
    pg.screenshot(path=f'{R}/sait/{n}.jpg',type='jpeg',quality=90)

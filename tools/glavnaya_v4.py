# -*- coding: utf-8 -*-
"""Главная v4 (решение Евгения 16.12.2026 13:17): v3 из чата «Цена разбора договора» (план с Meta AI)
плюс поправки ChatGPT и Claude.

Что меняет поверх v3:
1. Под первым экраном — форма юристам прямо на главной (статус, работа, вопрос, контакт) и блок
   «Что будет после заявки». Заявка уходит туда же, куда форма /yuristy/zayavka/ (/p/yuristy-zayavka).
2. Школы, ипотека и перевод денег — выше поездок («Полезные сервисы для жизни в Испании»).
3. Поездки компактнее: пример цены, наш поиск отелей прямо в блоке, 4 кнопки (авиабилеты, Aviasales,
   машина DiscoverCars, трансфер) и ссылка «Все сервисы для поездок». Формы билетов/авто/трансфера,
   «Жильё на первые недели», промо-плитки и каталог сервисов с главной уходят (страница /poezdki/ остаётся).
4. Постоянный блок «Жильё в Испании»: гайды аренды и покупки, ипотека, разбор договора; карточка
   «Снять или купить» (агент-партнёр) помечена классом v4-partner — убрать её, если партнёра нет.
5. «Другие специалисты»: ОАЭ, растаможка и каталог всех специалистов.
6. Школы на светлом фоне, фото сверху карточки без синего.

Запуск из корня репозитория: python3 tools/glavnaya_v4.py. Повторно ничего не ломает (метка <!--v4-->).
"""
import pathlib, sys

P = pathlib.Path(__file__).resolve().parent.parent / 'sait' / 'index.html'
s = P.read_text(encoding='utf-8')
if '<!--v4-->' in s:
    print('уже v4'); sys.exit(0)
assert '<!--v3hero-->' in s, 'сначала нужен v3'


def between(a, b, src, incl=True):
    i = src.index(a); j = src.index(b, i) + (len(b) if incl else 0)
    return i, j


def card(href_start):
    i = s.index('<a class="sp hasph" href="' + href_start)
    j = s.index('</a>', i) + 4
    return s[i:j]

# ---------- куски из v3 ----------
h0, h1 = between('<!--v3hero-->', '<!--/v3hero-->', s)
hero = s[h0:h1]
hero = hero.replace('href="/yuristy/zayavka/?src=hero">Получить бесплатную консультацию</a>',
                    'href="#vnzh-forma">Узнать свои варианты ВНЖ</a>')
hero = hero.replace('Говорят по-русски и по-украински',
                    'Говорят по-русски, по-украински, по-испански и по-английски')

c_perevod = card('/perevod-deneg/')
c_ipoteka = card('/ipoteka/')
c_oae = card('/oae/')
c_rast = card('/rastamozhka/')
k0 = s.index('<style>', s.index(c_rast) + len(c_rast))
k1 = s.index('<!--/spec-->')
katalog = s[k0:k1]
pz_end = s.index('<!--trip-->')  # конец старого блока специалистов (v3: <!--/spec--></section>\n)

t0, t1 = between('<!--trip-->', '<!--/trip-->', s)
trip_old = s[t0:t1]
cmp_i = trip_old.index('<div class="v3cmp">'); cmp_j = trip_old.index('</div>', cmp_i) + 6
price = trip_old[cmp_i:cmp_j]
g0 = trip_old.index('<section class="hp kgh on"'); g1 = trip_old.index('</section>', g0) + 10
kgh = trip_old[g0:g1]
shop_i = trip_old.index('<a class="v3shop"'); shop_j = trip_old.index('</a>', shop_i) + 4
shop = trip_old[shop_i:shop_j]
flights = 'https://ievgen-kalmykov-246c2.nuitee.link/flights?language=ru&amp;currency=EUR'

sk0, sk1 = between('<!--shkoly', '<!--/shkoly-->', s)
shkoly = s[sk0:sk1]

rest = s[t1:]
rest = rest.replace(shkoly, '', 1)
re0 = rest.index('<div class="kg-block"><div class="v3re">'); re1 = rest.index('</div></div>', re0) + 12
rest = rest[:re0] + '@@ZHILE@@' + rest[re1:]

# ---------- новые блоки ----------
CSS = '''<style>/*v4 16.12.2026*/
.vf{margin:18px 0;display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:14px}
.vf-box{padding:22px;border-radius:18px;background:#fff;border:1px solid var(--border,#E3E8EF);box-shadow:var(--sh-1,0 2px 8px rgba(16,31,59,.06))}
.vf-k{display:inline-block;padding:4px 10px;border-radius:7px;background:var(--gold-soft,#F6EEDB);color:var(--gold-ink,#8A6A1F);font:800 11px/1.2 var(--font,Manrope);letter-spacing:.06em;text-transform:uppercase}
.vf h2{margin:10px 0 4px;font-size:24px;line-height:1.25;color:var(--navy,#101F3B)}
.vf-s{margin:0 0 14px;color:var(--text-2,#4B5567);font-size:14.5px}
.vf form{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.vf label{display:flex;flex-direction:column;gap:5px;font:700 13px var(--font,Manrope);color:var(--navy,#101F3B)}
.vf select,.vf input[type=text],.vf input[type=tel]{height:46px;padding:0 12px;border-radius:11px;border:1px solid #D5DCE6;background:#fff;font:600 15px var(--font,Manrope);color:var(--navy,#101F3B)}
.vf .vf-how{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:8px;align-items:center;font:700 13px var(--font,Manrope);color:var(--navy,#101F3B)}
.vf .vf-how button{height:40px;padding:0 16px;border-radius:999px;border:1.5px solid var(--gold,#D6B15C);background:#fff;color:var(--navy,#101F3B);font:700 14px var(--font,Manrope);cursor:pointer}
.vf .vf-how button.on{background:var(--navy,#101F3B);border-color:var(--navy,#101F3B);color:#fff}
.vf .vf-tg{grid-column:1/-1}
.vf .vf-ok{grid-column:1/-1;flex-direction:row;align-items:flex-start;gap:8px;font-weight:500;font-size:12.5px;color:var(--text-2,#4B5567)}
.vf .vf-go{grid-column:1/-1;height:52px;border:0;border-radius:12px;background:linear-gradient(180deg,#E2C173,#C99E45);color:#101F3B;font:800 16px var(--font,Manrope);cursor:pointer}
.vf .vf-er{grid-column:1/-1;margin:0;color:#B42318;font-size:13px;min-height:1em}
.vf-done{display:none;padding:18px;border-radius:12px;background:#ECFDF3;color:#05603A;font-weight:700}
.vf-side{display:flex;flex-direction:column;gap:14px}
.vf-side h3{margin:0 0 10px;font-size:18px;color:var(--navy,#101F3B)}
.vf-side ol{margin:0;padding:0;list-style:none;counter-reset:v}
.vf-side li{counter-increment:v;display:flex;gap:10px;padding:9px 0;border-top:1px solid #EEF1F5;font-size:14px;color:var(--text-2,#4B5567)}
.vf-side li:first-child{border-top:0}
.vf-side li::before{content:counter(v);flex:none;width:24px;height:24px;border-radius:50%;background:var(--navy,#101F3B);color:var(--gold,#D6B15C);font:800 12px/24px var(--font,Manrope);text-align:center}
.vf-tr{font-size:13.5px;line-height:1.6;color:var(--text-2,#4B5567)}.vf-tr b{color:var(--navy,#101F3B)}
.vf-side a{font-weight:700;color:var(--gold-ink,#8A6A1F)}
.v4sec{margin:22px 0}
.v4sec>.kg-sh{margin-bottom:12px}
.v4row{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-top:14px}
.shk{background:#F3F5F8!important;background-image:none!important;border:1px solid var(--border,#E3E8EF);box-shadow:none!important}
.shk h2{color:var(--navy,#101F3B)!important}.shk .shks,.shk p{color:var(--text-2,#4B5567)!important}
.shk .shkc{background:#fff!important;border:1px solid var(--border,#E3E8EF)!important;color:var(--navy,#101F3B)!important;padding-top:0!important;overflow:hidden}
.shk .shkc b{color:var(--navy,#101F3B)!important;margin-right:0!important}.shk .shkc span:not(.shkph){color:var(--text-2,#4B5567)!important;margin-right:0!important}
.shk .shkc .shkph{position:static!important;display:block;width:auto!important;height:130px!important;margin:0 -16px 12px!important;border:0!important;border-radius:0!important;box-shadow:none!important}
.shk .shkc em{color:var(--gold-ink,#8A6A1F)!important}
.v4trip{margin:22px 0;padding:20px;border-radius:18px;background:#fff;border:1px solid var(--border,#E3E8EF)}
.v4trip .v3cmp{margin:12px 0}
.v4go{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:12px}
.v4go a{display:flex;flex-direction:column;gap:3px;padding:14px;border-radius:13px;background:#F3F5F8;border:1px solid var(--border,#E3E8EF);color:var(--navy,#101F3B);text-decoration:none}
.v4go a b{font-size:15px}.v4go a span{font-size:12.5px;color:var(--text-2,#4B5567)}
.v4go a:hover{border-color:var(--gold,#D6B15C);background:#FFFBF1}
.v4all{display:inline-block;margin-top:12px;font-weight:800;color:var(--gold-ink,#8A6A1F)}
.v4zh{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px}
.v4zh a,.v4zh button{display:flex;flex-direction:column;gap:5px;text-align:left;padding:16px;border-radius:14px;background:#fff;border:1px solid var(--border,#E3E8EF);color:var(--navy,#101F3B);font:inherit;cursor:pointer;text-decoration:none}
.v4zh b{font-size:15.5px}.v4zh span{font-size:13px;line-height:1.45;color:var(--text-2,#4B5567)}.v4zh em{margin-top:auto;font-style:normal;font-weight:800;font-size:13px;color:var(--gold-ink,#8A6A1F)}
.v4zh .v4-partner{background:#FFFBF1;border-color:rgba(214,177,92,.6)}
@media (max-width:999px){.vf{grid-template-columns:1fr}.v4zh{grid-template-columns:repeat(2,minmax(0,1fr))}.v4go{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:699px){.vf form{grid-template-columns:1fr}.v4row{grid-template-columns:1fr}.v4zh{grid-template-columns:1fr}.v4go{display:flex;overflow-x:auto;scrollbar-width:none;margin:12px -20px 0;padding:0 20px}.v4go a{flex:0 0 72%}.v4trip{padding:16px}.vf-box{padding:16px}.vf h2{font-size:21px}}
</style>'''

FORM = '''<section class="vf" id="vnzh-forma" aria-labelledby="h-vf"><div class="vf-box"><span class="vf-k">Проверенные юристы по миграционным вопросам</span><h2 id="h-vf">Узнайте, какие варианты ВНЖ вам подходят</h2><p class="vf-s">Ответьте на несколько вопросов, и мы передадим заявку юристам. Первая консультация бесплатно</p><form id="vfF" novalidate><label>Ваш текущий статус<select id="vfSt"><option value="">Выберите статус</option><option>Временная защита</option><option>Учебная виза или студенческий ВНЖ</option><option>Другой ВНЖ</option><option>Пока без документов в Испании</option><option>Ещё не в Испании</option></select></label><label>Работаете ли вы сейчас?<select id="vfWk"><option value="">Выберите</option><option>Трудовой контракт</option><option>Autónomo</option><option>Пока не работаю</option><option>Другое</option></select></label><label>Какой вопрос хотите решить?<select id="vfQ"><option value="ВНЖ и модификация защиты">Переход с защиты на ВНЖ</option><option value="ВНЖ и модификация защиты|продление">Продление или смена ВНЖ</option><option value="Аутономо и налоги">Аутономо и налоги</option><option value="Другое">Другое</option></select></label><label>Имя и фамилия<input type="text" id="vfNm" autocomplete="name" placeholder="Как к вам обращаться"></label><label>Телефон<input type="tel" id="vfTl" autocomplete="tel" placeholder="+34 600 000 000"></label><div class="vf-how" id="vfHow">Где удобнее ответить? <button type="button" data-v="WhatsApp">WhatsApp</button><button type="button" data-v="Telegram">Telegram</button></div><label class="vf-tg" id="vfTgW" hidden>Ник в Telegram<input type="text" id="vfTg" placeholder="@ник"></label><input type="text" id="vfWs" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true"><label class="vf-ok"><input type="checkbox" id="vfOk"> Согласен на передачу моих контактов юридической компании-партнёру для ответа на заявку</label><p class="vf-er" id="vfEr"></p><button class="vf-go" id="vfGo" type="submit">Передать заявку юристам →</button></form><div class="vf-done" id="vfDn">Заявка отправлена ✅ Юрист свяжется с вами, как только увидит её</div></div><aside class="vf-side"><div class="vf-box"><h3>Что будет после заявки</h3><ol><li>Мы передаём вашу заявку юристам</li><li>С вами связываются там, где вам удобно</li><li>Юрист разбирает ситуацию и говорит, какой ВНЖ подходит и что собрать</li></ol></div><div class="vf-box vf-tr"><b>10 лет в Испании · 35+ юристов и налоговиков · 4 000+ дел</b><br>Говорят по-русски, по-украински, по-испански и по-английски<br><a href="/yuristy/">Все услуги юристов →</a> · <a href="/p/yuristy-wa?src=main-forma" target="_blank" rel="noopener">написать в WhatsApp</a></div></aside></section>
<script>(function(){var $=function(i){return document.getElementById(i)},how='';
document.querySelectorAll('#vfHow button').forEach(function(b){b.addEventListener('click',function(){how=how===b.dataset.v?'':b.dataset.v;document.querySelectorAll('#vfHow button').forEach(function(x){x.classList.toggle('on',x.dataset.v===how)});$('vfTgW').hidden=how!=='Telegram'})});
$('vfF').addEventListener('submit',function(e){e.preventDefault();var er=$('vfEr'),nm=$('vfNm').value.trim(),raw=$('vfTl').value.trim(),d=raw.replace(/\\D/g,''),tg=$('vfTg').value.trim();
var ph=raw.charAt(0)==='+'?'+'+d:(/^[67]\\d{8}$/.test(d)?'+34'+d:'+'+d);
if(nm.length<2)return er.textContent='Укажите имя и фамилию';if(d.length<8)return er.textContent='Проверьте номер телефона, лучше с кодом страны';if(!how)return er.textContent='Выберите, где вам удобнее ответить';if(how==='Telegram'&&tg.replace(/[^a-zA-Z0-9_]/g,'').length<3)return er.textContent='Укажите ник в Telegram';if(!$('vfOk').checked)return er.textContent='Поставьте галочку согласия';
var q=$('vfQ').value.split('|'),note=['Статус: '+($('vfSt').value||'не указан'),'Работа: '+($('vfWk').value||'не указано'),q[1]?'Вопрос: продление или смена ВНЖ':''].filter(Boolean).join('. ');
er.textContent='';$('vfGo').disabled=true;$('vfGo').textContent='Отправляем…';
fetch('/p/yuristy-zayavka',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({name:nm,mail:'',phone:ph,how:how,tgu:tg,topic:q[0],note:note,src:'mainforma',lang:'ru',ok:true,website:$('vfWs').value})}).then(function(r){if(!r.ok)throw 0;$('vfF').style.display='none';$('vfDn').style.display='block';try{gtag('event','generate_lead',{partner:'yuristy',src:'mainforma'})}catch(x){}}).catch(function(){$('vfGo').disabled=false;$('vfGo').textContent='Передать заявку юристам →';er.textContent='Не отправилось. Попробуйте ещё раз или напишите в WhatsApp'})})})()</script>'''

SERV = ('<section class="v4sec" aria-labelledby="h-v4s"><div class="kg-sh"><div><p class="kg-eye">Партнёры</p>'
        '<h2 id="h-v4s">Полезные сервисы для жизни в Испании</h2></div></div>' + shkoly +
        '<div class="v4row">' + c_ipoteka + c_perevod + '</div></section>')

TRIP = ('<section class="v4trip" aria-labelledby="h-trip"><div class="trip-h"><div><p class="kg-eye">Путешествия</p>'
        '<h2 id="h-trip">Поездки и бронирование</h2><p class="lead">Наш поиск отелей и проверенные сервисы для поездки</p></div></div>'
        '<div class="hub" id="hub">' + kgh + '</div>' + price +
        '<div class="v4go">'
        '<a href="' + flights + '" target="_blank" rel="noopener" data-kgf><b>Авиабилеты Kalmykov Group</b><span>Наш поиск перелётов</span></a>'
        '<a href="https://kalmykovgroup.com/go/tp/aviasales/Y9TqwkLa?erid=2VtzqvviSsy" target="_blank" rel="sponsored noopener"><b>Aviasales</b><span>Все авиакомпании сразу</span></a>'
        '<a href="https://www.discovercars.com/ru/spain/valencia/vlc?a_aid=kalmykovgroup" target="_blank" rel="sponsored noopener"><b>Машина в аэропорту Валенсии</b><span>DiscoverCars, бесплатная отмена</span></a>'
        '<a href="https://kalmykovgroup.com/go/tp/kiwitaxi/MxN3zjHJ?erid=2VtzqvZxcw9" target="_blank" rel="sponsored noopener"><b>Трансфер</b><span>Водитель встретит с табличкой</span></a>'
        '</div><a class="v4all" href="/poezdki/?src=main">Все сервисы для поездок →</a>'
        '<p class="trip-n">Реклама. Партнёрские ссылки — для вас цена как на сайте сервиса</p></section>' + shop)

ZHILE = ('<section class="v4sec" aria-labelledby="h-v4z"><div class="kg-sh"><div><p class="kg-eye">Жильё</p>'
         '<h2 id="h-v4z">Жильё в Испании</h2></div></div><div class="v4zh">'
         '<a href="https://t.me/kalmykov_spain_bot?start=buy-arenda_site" target="_blank" rel="noopener"><b>Гайд по аренде</b><span>Что проверить, прежде чем отдать деньги за квартиру</span><em>19 € в боте →</em></a>'
         '<a href="https://t.me/kalmykov_spain_bot?start=buy-pokupka_site" target="_blank" rel="noopener"><b>Покупка жилья 2027</b><span>Гайд и калькулятор расходов, налоги по регионам</span><em>19 € в боте →</em></a>'
         '<a href="/ipoteka/?src=main-zhile"><b>Ипотека</b><span>Резидентам и нерезидентам, сравнение банков</span><em>Оставить заявку →</em></a>'
         '<a href="#razbor"><b>Разбор договора аренды</b><span>80 €, с сопровождением переписки от 150 €</span><em>Подробнее →</em></a>'
         '<button type="button" class="v4-partner" data-open="dlg-match"><b>Снять или купить в Валенсии</b><span>Передадим заявку агенту, с которым работаем</span><em>Оставить заявку →</em></button>'
         '</div></section>')

OTHER = ('<section class="pz" aria-labelledby="h-pz"><div class="kg-sh"><div><p class="kg-eye">Партнёры</p>'
         '<h2 class="pzh" id="h-pz">Другие специалисты</h2></div></div><!--spec--><div class="spg">' + c_oae + c_rast + '</div>' +
         katalog + '<!--/spec--></section>')

rest = rest.replace('@@ZHILE@@', '<div class="kg-block">' + ZHILE + OTHER + '</div>', 1)

new = s[:h0] + '<!--v4-->' + CSS + hero + FORM + '\n' + SERV + '\n' + TRIP + '\n' + rest
P.write_text(new, encoding='utf-8')
print('ok', len(s), '->', len(new))

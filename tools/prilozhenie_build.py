#!/usr/bin/env python3
"""Страница «Kalmykov Group на телефон» (/prilozhenie/ и /prilozhenie/ua), 30.12.2026, «да» Евгения.
Тексты правятся здесь, потом python3 tools/prilozhenie_build.py. Шапку и подвал одевает общий вид сайта (kg_v2, novyy_vid).
Установка и уведомления — sait/pwa.js и sait/_kg/push.js. Адрес страницы стоит в боте и в подвале сайта, не переименовывать."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent; SITE = ROOT.parent / 'sait'; sys.path.insert(0, str(ROOT))
SHARE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V3M8 7l4-4 4 4"/><path d="M7 10H5v11h14V10h-2"/></svg>'
PLUS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3.5" y="3.5" width="17" height="17" rx="4"/><path d="M12 8v8M8 12h8"/></svg>'
DOTS = '<svg viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="5" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="12" cy="19" r="2"/></svg>'
DOWN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v16M6 14l6 6 6-6"/></svg>'
CROSS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M5 5l14 14M19 5L5 19"/></svg>'
KG = '<img src="/icon-192.png" alt="" width="44" height="44">'
T = {
 'ru': dict(f='index.html', lang='ru', man='/manifest.webmanifest', can='/prilozhenie/',
  title='Kalmykov Group на телефон: как поставить на Android и iPhone', desc='Поставьте сайт Kalmykov Group на телефон, как приложение. Android и iPhone, меньше минуты, бесплатно и без магазина приложений',
  h1='Поставьте Kalmykov Group на телефон', p='На экране появится значок KG, и всё для жизни в Испании будет под рукой. Это бесплатно и занимает меньше минуты, магазин приложений не нужен',
  ins_h='Вы открыли страницу внутри другого приложения', ins_p='Отсюда значок не поставится. Скопируйте ссылку и откройте её в Safari', ins_c='Скопировать ссылку', ins_ok='Скопировал, вставьте в Safari',
  a='Android', i='iPhone', btn='Поставить на телефон', done='Готово, значок KG уже на экране телефона',
  btn_p='Нажмите кнопку и подтвердите установку. Больше ничего делать не нужно', hlp='Кнопка не сработала?',
  A=[(CROSS, 'Слева вверху есть крестик?', 'Значит, страница открылась внутри другого приложения. Нажмите три точки справа вверху и выберите строку, где написано «Открыть в Chrome», потом снова нажмите жёлтую кнопку. Крестика нет, переходите к шагу 2', 'okno', 213),
     (DOTS, 'Нажмите три точки', 'Они в самом верху экрана справа', 'tri-tochki', 341),
     (DOWN, 'Пролистайте меню вниз', 'Ниже строки «Перевести» будет «Добавить на главный экран» или «Установить приложение», нажмите туда. «Поделиться» и «Отправить на своё устройство» не подходят, они только пересылают ссылку', 'vniz', 407),
     (PLUS, 'Подтвердите', 'Нажмите «Установить». Значок KG появится рядом с остальными приложениями')],
  I=[(SHARE, 'Откройте эту страницу в Safari и нажмите «Поделиться»', 'Это квадрат со стрелкой вверх. Если его не видно, сначала нажмите три точки внизу экрана'),
     (PLUS, 'Выберите «На экран “Домой”»', 'Пролистайте список вниз, этот пункт ниже. Если его нет, нажмите «Ещё»'),
     (KG, 'Нажмите «Добавить»', 'Кнопка справа вверху. Значок KG появится на экране, дальше заходите с него')],
  n_h='Важные новости сами придут на телефон', n_p='Новый закон, сроки документов, забастовка. Присылаю 1–2 раза в неделю и только важное, выключить можно здесь же', on='Включить уведомления', off='Выключить уведомления',
  s_on='Уведомления включены', s_ios='На iPhone сначала поставьте значок, потом откройте сайт с него. Там появится вопрос про уведомления, нажмите «Да». Нужна система iOS 16.4 или новее',
  s_den='Уведомления для сайта запрещены в телефоне. Разрешите их в настройках браузера для kalmykovgroup.com и вернитесь сюда', s_no='В этом браузере уведомлений нет. Откройте страницу в Chrome', s_err='Не получилось включить. Проверьте интернет и нажмите ещё раз',
  q_h='Что ещё спрашивают', q=[('Почему нет в Google Play и App Store?', 'Там оно и не нужно. Значок ставится прямо с сайта, почти не занимает места и всегда показывает свежую версию'),
     ('Как удалить?', 'Так же, как любое приложение: подержите палец на значке и выберите «Удалить». Уведомления после этого не приходят'),
     ('Какие данные вы получаете?', 'Имя и телефон не нужны. Если вы включили уведомления, у нас хранится только технический адрес, по которому их доставляет Google или Apple')]),
 'uk': dict(f='ua.html', lang='uk', man='/manifest-ua.webmanifest', can='/prilozhenie/ua',
  title='Kalmykov Group на телефон: як поставити на Android та iPhone', desc='Поставте сайт Kalmykov Group на телефон, як застосунок. Android та iPhone, менше хвилини, безкоштовно і без магазину застосунків',
  h1='Поставте Kalmykov Group на телефон', p='На екрані з’явиться значок KG, і все для життя в Іспанії буде під рукою. Це безкоштовно і займає менше хвилини, магазин застосунків не потрібен',
  ins_h='Ви відкрили сторінку всередині іншого застосунку', ins_p='Звідси значок не поставиться. Скопіюйте посилання і відкрийте його в Safari', ins_c='Скопіювати посилання', ins_ok='Скопійовано, вставте в Safari',
  a='Android', i='iPhone', btn='Поставити на телефон', done='Готово, значок KG уже на екрані телефона',
  btn_p='Натисніть кнопку і підтвердьте встановлення. Більше нічого робити не потрібно', hlp='Кнопка не спрацювала?',
  A=[(CROSS, 'Ліворуч угорі є хрестик?', 'Отже, сторінка відкрилася всередині іншого застосунку. Натисніть три крапки праворуч угорі і виберіть рядок, де написано «Відкрити в Chrome», потім знову натисніть жовту кнопку. Хрестика немає, переходьте до кроку 2', 'okno', 213),
     (DOTS, 'Натисніть три крапки', 'Вони на самому верху екрана праворуч', 'tri-tochki', 341),
     (DOWN, 'Прогорніть меню вниз', 'Нижче рядка «Перекласти» буде «Додати на головний екран» або «Встановити додаток», натисніть туди. «Поділитися» і «Надіслати на свій пристрій» не підходять, вони лише пересилають посилання', 'vniz', 407),
     (PLUS, 'Підтвердьте', 'Натисніть «Встановити». Значок KG з’явиться поруч з іншими застосунками')],
  I=[(SHARE, 'Відкрийте цю сторінку в Safari і натисніть «Поширити»', 'Це квадрат зі стрілкою вгору. Якщо його не видно, спочатку натисніть три крапки внизу екрана'),
     (PLUS, 'Виберіть «На початковий екран»', 'Прогорніть список униз, цей пункт нижче. Якщо його немає, натисніть «Більше»'),
     (KG, 'Натисніть «Додати»', 'Кнопка праворуч угорі. Значок KG з’явиться на екрані, далі заходьте з нього')],
  n_h='Важливі новини самі прийдуть на телефон', n_p='Новий закон, строки документів, страйк. Надсилаю 1–2 рази на тиждень і тільки важливе, вимкнути можна тут же', on='Увімкнути сповіщення', off='Вимкнути сповіщення',
  s_on='Сповіщення увімкнено', s_ios='На iPhone спочатку поставте значок, потім відкрийте сайт з нього. Там з’явиться запитання про сповіщення, натисніть «Так». Потрібна система iOS 16.4 або новіша',
  s_den='Сповіщення для сайту заборонені в телефоні. Дозвольте їх у налаштуваннях браузера для kalmykovgroup.com і поверніться сюди', s_no='У цьому браузері сповіщень немає. Відкрийте сторінку в Chrome', s_err='Не вдалося увімкнути. Перевірте інтернет і натисніть ще раз',
  q_h='Що ще запитують', q=[('Чому немає в Google Play та App Store?', 'Там він і не потрібен. Значок ставиться прямо із сайту, майже не займає місця і завжди показує свіжу версію'),
     ('Як видалити?', 'Так само, як будь-який застосунок: потримайте палець на значку і виберіть «Видалити». Сповіщення після цього не приходять'),
     ('Які дані ви отримуєте?', 'Ім’я і телефон не потрібні. Якщо ви увімкнули сповіщення, у нас зберігається тільки технічна адреса, за якою їх доставляє Google або Apple')]),
}
CSS = '''<style id="pr-css">
.pr{max-width:860px;margin:0 auto;padding:18px 16px 70px;color:#2B2622;font:17px/1.5 Inter,system-ui,sans-serif}.pr *{box-sizing:border-box}.pr [hidden]{display:none!important}
.pr-top{display:flex;gap:18px;align-items:center;background:#FFF1CC;border-radius:22px;padding:22px}.pr-top>img{border-radius:22px;flex:none;width:92px;height:92px}.pr h1{font-size:32px;line-height:1.15;margin:0 0 8px;font-weight:900}.pr p{margin:0}#pr-bk{padding:0!important;margin:0 0 12px!important;width:auto!important;max-width:none!important;background:none!important}
.pr h2{font-size:23px;line-height:1.25;margin:0 0 8px;font-weight:800}.pr-c{background:#fff;border:1px solid #EADFCB;border-radius:20px;padding:20px;margin-top:16px}.pr-in{background:#FDE9E4;border-color:#E7A797}
.pr button,.pr .pr-b{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:12px 22px;border:0;border-radius:999px;background:#F6C34A;color:#2B2622;font:800 17px/1.2 Inter,system-ui,sans-serif;text-decoration:none;cursor:pointer}
.pr .pr-big{width:100%;min-height:68px;font-size:21px;margin-bottom:12px}.pr #pr-h{scroll-margin-top:90px;margin-top:14px;border-top:1px solid #EFE6D6}.pr .pr-s{background:#fff;border:1px solid #CDBE9F}.pr-in .pr-b,.pr-in button{margin:12px 8px 0 0}
.pr-t{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:18px}.pr .pr-t button{background:#F5EEE0}.pr .pr-t button[aria-selected=true]{background:#2B2622;color:#fff}
.pr-st{list-style:none;margin:0;padding:0;counter-reset:s}.pr-st li{display:grid;grid-template-columns:64px 1fr;gap:16px;align-items:start;padding:14px 0;border-top:1px solid #EFE6D6;counter-increment:s}.pr-st li:first-child{border-top:0}
.pr-st i{position:relative;width:64px;height:64px;border-radius:16px;background:#F5EEE0;display:grid;place-items:center}.pr-st i svg{width:34px;height:34px}.pr-st i img{border-radius:10px}.pr-st i::before{content:counter(s);position:absolute;left:-6px;top:-6px;width:26px;height:26px;border-radius:50%;background:#F6C34A;font:800 14px/26px Inter,sans-serif;text-align:center}
.pr-st b{display:block;font-size:18px;line-height:1.3;margin-bottom:3px}.pr-sk{display:block;width:100%;max-width:420px;height:auto;margin-top:10px;border:1px solid #DCCFB6;border-radius:14px}.pr-m{font-weight:700;margin-top:12px!important}.pr-n button{margin-top:14px}.pr details{border-top:1px solid #EFE6D6;padding:12px 0}.pr details:first-of-type{border-top:0}.pr summary{font-weight:700;cursor:pointer}.pr details p{margin-top:6px}
@media(max-width:600px){.pr-top{padding:16px;gap:14px;align-items:flex-start}.pr-top>img{width:64px;height:64px;border-radius:16px}.pr h1{font-size:25px}.pr{padding-left:10px;padding-right:10px}.pr-c{padding:16px}}
</style>'''
JS = '''<script>(function(){var D=document,$=function(i){return D.getElementById(i)},U=navigator.userAgent||'',ios=/iPhone|iPad|iPod/.test(U)||(/Macintosh/.test(U)&&navigator.maxTouchPoints>1),
st=matchMedia('(display-mode: standalone)').matches||navigator.standalone,app=/FBAN|FBAV|FB_IAB|Instagram|TikTok|musical_ly|BytedanceWebview|Telegram|; wv\\)/i.test(U)||!!window.TelegramWebviewProxy;
function tab(i){$('pr-a').hidden=i;$('pr-i').hidden=!i;$('pr-ta').setAttribute('aria-selected',!i);$('pr-ti').setAttribute('aria-selected',i)}
$('pr-ta').onclick=function(){tab(false)};$('pr-ti').onclick=function(){tab(true)};tab(ios);
if(st){$('pr-how').hidden=true;$('pr-ok').hidden=false}
var and=/Android/i.test(U),ust=/[?&]ust=1/.test(location.search),H=$('pr-h');if(!and&&!ios)H.open=true;
if(app&&ios&&!st){$('pr-in').hidden=false;$('pr-cp').onclick=function(){var u='https://kalmykovgroup.com'+location.pathname,b=this,ok=function(){b.textContent=b.dataset.ok};if(navigator.clipboard)navigator.clipboard.writeText(u).then(ok,function(){prompt('',u)});else prompt('',u)}}
/* Кнопка на Android видна всегда. Браузер разрешил установку — ставим сразу. Нет — страница открыта внутри другого приложения (или Chrome ещё не готов):
   переходим в настоящий Chrome с меткой ust=1. Остались на месте или и там не вышло — раскрываем шаги */
function help(){H.open=true;H.scrollIntoView({behavior:'smooth',block:'start'})}
$('pr-go').onclick=function(){var e=window.kgBip;if(e){window.kgBip=null;e.prompt();return}
if(!and||ust)return help();
location.href='intent://kalmykovgroup.com'+location.pathname+'?ust=1&src='+encodeURIComponent((new URLSearchParams(location.search).get('src')||'app-in').slice(0,30))+'#Intent;scheme=https;package=com.android.chrome;end';
setTimeout(function(){if(D.visibilityState=='visible')help()},1800)};
if(ust&&!st)setTimeout(function(){if(!window.kgBip)H.open=true},2500);
addEventListener('appinstalled',function(){$('pr-how').hidden=true;$('pr-ok').hidden=false});
var m=$('pr-m'),on=$('pr-on'),off=$('pr-off');
function vid(s){on.hidden=s!='off';off.hidden=s!='on';m.textContent=s=='on'?m.dataset.on:s=='denied'?m.dataset.den:s=='no'?(ios&&!st?m.dataset.ios:m.dataset.no):''}
addEventListener('load',function(){var P=window.kgPush;if(!P)return vid('no');P.state().then(vid,function(){vid('no')});
on.onclick=function(){on.disabled=true;P.on().then(vid,function(){vid('off');m.textContent=m.dataset.err}).then(function(){on.disabled=false})};off.onclick=function(){P.off().then(vid)}})})()</script>'''


def shagi(x): return '<ol class="pr-st">' + ''.join(f'<li><i>{i}</i><div><b>{b}</b><p>{p}</p>' + (f'<img class="pr-sk" src="/prilozhenie/img/{k[0]}.webp" alt="" width="720" height="{k[1]}" loading="lazy">' if k else '') + '</div></li>' for i, b, p, *k in x) + '</ol>'


def stranica(t):
    U = 'https://kalmykovgroup.com'
    return f'''<!doctype html><html lang="{t['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t['title']}</title><meta name="description" content="{t['desc']}">
<link rel="canonical" href="{U}{t['can']}"><link rel="alternate" hreflang="ru" href="{U}/prilozhenie/"><link rel="alternate" hreflang="uk" href="{U}/prilozhenie/ua"><link rel="alternate" hreflang="x-default" href="{U}/prilozhenie/">
<meta property="og:title" content="{t['h1']}"><meta property="og:description" content="{t['desc']}"><meta property="og:image" content="{U}/icon-512.png"><meta property="og:url" content="{U}{t['can']}"><meta property="og:type" content="website">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="{t['man']}"><meta name="theme-color" content="#0a0a0d"><script src="/pwa.js?v=6" defer></script>
{CSS}</head><body><main class="pr"><div class="wrap" id="pr-bk"></div>
<div class="pr-top"><img src="/icon-192.png" alt="" width="92" height="92"><div><h1>{t['h1']}</h1><p>{t['p']}</p></div></div>
<section class="pr-c pr-in" id="pr-in" hidden><h2>{t['ins_h']}</h2><p>{t['ins_p']}</p><button type="button" class="pr-s" id="pr-cp" data-ok="{t['ins_ok']}">{t['ins_c']}</button></section>
<section class="pr-c" id="pr-ok" hidden><h2>{t['done']}</h2></section>
<section class="pr-c" id="pr-how"><div class="pr-t" role="tablist"><button type="button" role="tab" id="pr-ta" aria-controls="pr-a">{t['a']}</button><button type="button" role="tab" id="pr-ti" aria-controls="pr-i">{t['i']}</button></div>
<div id="pr-a" role="tabpanel"><button type="button" class="pr-big" id="pr-go">{t['btn']}</button><p>{t['btn_p']}</p><details id="pr-h"><summary>{t['hlp']}</summary>{shagi(t['A'])}</details></div><div id="pr-i" role="tabpanel" hidden>{shagi(t['I'])}</div></section>
<section class="pr-c pr-n"><h2>{t['n_h']}</h2><p>{t['n_p']}</p><button type="button" id="pr-on" hidden>{t['on']}</button><button type="button" class="pr-s" id="pr-off" hidden>{t['off']}</button><p class="pr-m" id="pr-m" role="status" data-on="{t['s_on']}" data-ios="{t['s_ios']}" data-den="{t['s_den']}" data-no="{t['s_no']}" data-err="{t['s_err']}"></p></section>
<section class="pr-c"><h2>{t['q_h']}</h2>{''.join(f'<details><summary>{a}</summary><p>{b}</p></details>' for a, b in t['q'])}</section>
</main>{JS}</body></html>
'''


def main():
    d = SITE / 'prilozhenie'; d.mkdir(exist_ok=True)
    for t in T.values(): (d / t['f']).write_text(stranica(t), encoding='utf-8')
    print('prilozhenie: 2 страницы')


if __name__ == '__main__': main()

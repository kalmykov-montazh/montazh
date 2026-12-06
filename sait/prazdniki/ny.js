/* Новогоднее оформление kalmykovgroup.com, v5 (06.12.2026, редизайн Premium Corporate).
   Временный декоративный слой поверх основного дизайна, сам основной дизайн не меняет.
   Включается и выключается скриптом «праздники v2» в index.html (класс fest2-ny на body):
   с 28 ноября по 6 января включительно, 7 января сайт сам возвращается к обычному виду.
   Что делает: несколько тонких золотых снежинок в правой части панорамы и на шапке,
   маленькая плашка поздравления (.fcard, стиль в kg.css), шапка Санты на фото (ava_ny.jpg).
   Чего НЕ делает (решение 06.12.2026): снег по всему экрану, узор на фоне, ветки и шары поверх блоков,
   непрерывные анимации. Старые версии: v4 (фон в снежинках, снег, ветки) — ny_v4.js, v3 — ny_v3.js, v2 — ny_v2.js.
   Проверка в любой день: kalmykovgroup.com/?fest=ny */
(function(){
if(window.__kgNY)return;window.__kgNY=1;
var d=document;
var flake=function(x,y,s,o){return '<g transform="translate('+x+' '+y+') scale('+s+')" opacity="'+o+'"><g stroke="#D6B15C" stroke-width="1.6" stroke-linecap="round" fill="none"><path d="M0-14V14M-12-7 12 7M-12 7 12-7"/><path d="M-4-11 0-7 4-11M-4 11 0 7 4 11M-13-2-9-4-10-9M13 2 9 4 10 9M-13 2-9 4-10 9M13-2 9-4 10-9"/></g></g>'};
var css='.kg-ny{position:absolute;z-index:2;pointer-events:none}'+
'.kg-ny-hero{right:4%;top:18%;width:220px;height:150px;opacity:.9}'+
'.kg-ny-top{position:relative;display:inline-block;width:18px;height:18px;margin-left:-4px;vertical-align:top}'+
'.kg-ny svg{width:100%;height:100%;overflow:visible}'+
'@media (max-width:699px){.kg-ny-hero{right:-10px;top:40px;width:130px;height:90px;opacity:.6}}'+
'@media (prefers-reduced-motion:no-preference){.kg-ny-hero{animation:kgNyIn 1.4s ease-out both}}'+
'@keyframes kgNyIn{from{opacity:0;transform:translateY(-6px)}}';
var st=d.createElement('style');st.textContent=css;d.head.appendChild(st);
var cv=d.querySelector('.cover');
if(cv){var w=d.createElement('div');w.className='kg-ny kg-ny-hero';w.setAttribute('aria-hidden','true');
 w.innerHTML='<svg viewBox="0 0 220 150">'+flake(40,40,1.1,.85)+flake(150,28,.7,.7)+flake(190,100,1,.75)+flake(95,112,.55,.6)+'</svg>';cv.appendChild(w)}
var lg=d.querySelector('.kg-logo');
if(lg){var t=d.createElement('i');t.className='kg-ny kg-ny-top';t.setAttribute('aria-hidden','true');
 t.innerHTML='<svg viewBox="-16 -16 32 32">'+flake(0,0,.9,1)+'</svg>';lg.appendChild(t)}
})();

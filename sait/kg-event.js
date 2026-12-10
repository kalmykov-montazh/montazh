/* Kalmykov Group — баннер события (вебинар, эфир, акция). 04.12.2026
   Многоразовый: всё задаётся атрибутами в HTML, код не трогаем.
     <a class="kg-event" hidden data-until="2026-12-15T23:59" href="ССЫЛКА РЕГИСТРАЦИИ"> … </a>
   data-until — до какого момента показывать, время по Мадриду (Europe/Madrid), формат ГГГГ-ММ-ДДTЧЧ:ММ.
   data-from   — с какого момента показывать (необязательно).
   Баннер в HTML стоит с hidden: если дата прошла или скрипт не загрузился, устаревший анонс не мелькнёт.
   Для следующего события: поменять текст, ссылку и data-until.

   v3 06.12.2026: обратный отсчёт .kg-ev-cd (см. countdown ниже).
   v2 06.12.2026 (редизайн):
   - data-max="10" (и data-max-m="6" для телефона) на контейнере — показывать не больше N карточек (подборка сервисов на главной
     может расти, лишние и просроченные не показываются, сетка не ломается);
   - <span data-svc-count>20</span> — число сервисов в полном каталоге /poezdki/ считается само,
     текст «Все N сервисов» обновляется без правки главной. */
(function(){
  function madridNow(){
    try{
      // "2026-12-15 17:00:00" — текущее время в Мадриде, сравниваем как строки
      return new Date().toLocaleString('sv-SE',{timeZone:'Europe/Madrid',hour12:false}).replace(' ','T').slice(0,16);
    }catch(e){
      // запасной вариант: зимой Мадрид = UTC+1, летом UTC+2
      var d=new Date(),m=d.getUTCMonth(),off=(m>2&&m<10)?2:1;
      return new Date(d.getTime()+off*36e5).toISOString().slice(0,16);
    }
  }
  function run(){
    var now=madridNow();
    document.querySelectorAll('.kg-event[data-until]').forEach(function(el){
      var until=el.getAttribute('data-until'),from=el.getAttribute('data-from');
      var on=now<=until&&(!from||now>=from);
      if(on){el.hidden=false}else{el.remove()}
    });
  }
  /* 10.12.2026 (Евгений): подборки на главной меняются раз в неделю — data-rotate="week" на контейнере.
     Карточки с data-until (акции до даты) и data-pin остаются первыми, остальные перемешиваются по номеру недели,
     дальше cap() показывает первые N. Так за месяц каждая карточка побывает наверху, а клики (/go/…?src=home)
     покажут, что заходит лучше. */
  function rotate(){
    var d=new Date(),y=d.getUTCFullYear(),w=Math.floor((Date.UTC(y,d.getUTCMonth(),d.getUTCDate())-Date.UTC(y,0,1))/6048e5);
    document.querySelectorAll('[data-rotate="week"]').forEach(function(box){
      var seed=(y*100+w)*2654435761%4294967296,rnd=function(){seed=(seed*1664525+1013904223)%4294967296;return seed/4294967296};
      var kids=Array.prototype.slice.call(box.children),fixed=[],free=[];
      kids.forEach(function(c){(c.hasAttribute('data-until')||c.hasAttribute('data-pin')?fixed:free).push(c)});
      for(var i=free.length-1;i>0;i--){var j=Math.floor(rnd()*(i+1)),t=free[i];free[i]=free[j];free[j]=t}
      fixed.concat(free).forEach(function(c){box.appendChild(c)});
    });
  }
  function cap(){
    document.querySelectorAll('[data-max]').forEach(function(box){
      var mm=box.getAttribute('data-max-m'),max=+((mm&&window.innerWidth<700)?mm:box.getAttribute('data-max'))||0,n=0;if(!max)return;
      Array.prototype.forEach.call(box.children,function(c){
        if(c.hidden||getComputedStyle(c).display==='none')return;
        n++;if(n>max)c.hidden=true;
      });
    });
  }
  function count(){
    var els=document.querySelectorAll('[data-svc-count]');if(!els.length||!window.fetch)return;
    var go=function(){fetch('/poezdki/',{credentials:'omit'}).then(function(r){return r.ok?r.text():''}).then(function(t){
      var n=(t.match(/class="it[ "]/g)||[]).length;if(n>=5)els.forEach(function(e){e.textContent=n});
    }).catch(function(){})};
    if('requestIdleCallback' in window)requestIdleCallback(go,{timeout:4000});else setTimeout(go,1500);
  }
  /* v3 06.12.2026: обратный отсчёт до начала события — <span class="kg-ev-cd" data-to="2026-12-15T17:00:00+01:00">
     с четырьмя <i><b>…</b>подпись</i> (дни, часы, минуты, секунды). Время с поясом Мадрида (зимой +01:00, летом +02:00).
     Когда событие началось — отсчёт прячется, баннер остаётся до data-until. */
  function countdown(){
    document.querySelectorAll('.kg-ev-cd[data-to]').forEach(function(el){
      var to=Date.parse(el.getAttribute('data-to')),b=el.querySelectorAll('b');if(isNaN(to)||b.length<4)return;
      function p(n){return n<10?'0'+n:''+n}
      function tick(){
        var s=Math.floor((to-Date.now())/1000);
        if(s<=0){el.hidden=true;clearInterval(t);return}
        b[0].textContent=Math.floor(s/86400);b[1].textContent=p(Math.floor(s%86400/3600));
        b[2].textContent=p(Math.floor(s%3600/60));b[3].textContent=p(s%60);
      }
      var t=setInterval(tick,1000);tick();
    });
  }
  function all(){run();rotate();cap();count();countdown()}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',all);else all();
})();

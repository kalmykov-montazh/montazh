/* Kalmykov Group — баннер события (вебинар, эфир, акция). 04.12.2026
   Многоразовый: всё задаётся атрибутами в HTML, код не трогаем.
     <a class="kg-event" hidden data-until="2026-12-15T23:59" href="ССЫЛКА РЕГИСТРАЦИИ"> … </a>
   data-until — до какого момента показывать, время по Мадриду (Europe/Madrid), формат ГГГГ-ММ-ДДTЧЧ:ММ.
   data-from   — с какого момента показывать (необязательно).
   Баннер в HTML стоит с hidden: если дата прошла или скрипт не загрузился, устаревший анонс не мелькнёт.
   Для следующего события: поменять текст, ссылку и data-until.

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
  function all(){run();cap();count()}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',all);else all();
})();

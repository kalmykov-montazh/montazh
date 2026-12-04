/* Kalmykov Group — баннер события (вебинар, эфир, акция). 04.12.2026
   Многоразовый: всё задаётся атрибутами в HTML, код не трогаем.
     <a class="kg-event" hidden data-until="2026-12-15T23:59" href="ССЫЛКА РЕГИСТРАЦИИ"> … </a>
   data-until — до какого момента показывать, время по Мадриду (Europe/Madrid), формат ГГГГ-ММ-ДДTЧЧ:ММ.
   data-from   — с какого момента показывать (необязательно).
   Баннер в HTML стоит с hidden: если дата прошла или скрипт не загрузился, устаревший анонс не мелькнёт.
   Для следующего события: поменять текст, ссылку и data-until. */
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
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',run);else run();
})();

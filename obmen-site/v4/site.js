/* obmen-gagarina.site — спільний скрипт усіх сторінок (26.12.2026, дизайн v4) */
(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var RU=/^\/ru(\/|$)/.test(location.pathname)||document.documentElement.lang==='ru',T=function(u,r){return RU?r:u};
/* лічильник без cookies */
try{var q=new URLSearchParams(location.search),d=JSON.stringify({p:location.pathname,r:document.referrer,s:q.get('src')||q.get('utm_source')||''});
if(navigator.sendBeacon)navigator.sendBeacon('/hit.php',new Blob([d],{type:'application/json'}));else fetch('/hit.php',{method:'POST',body:d,keepalive:true})}catch(e){}
/* меню */
var nav=$('#nav'),bg=$('.burger');
if(bg)bg.onclick=function(e){e.stopPropagation();var o=nav.classList.toggle('open');bg.setAttribute('aria-expanded',o)};
document.addEventListener('click',function(e){if(nav&&nav.classList.contains('open')&&(!nav.contains(e.target)||e.target.closest('a'))){nav.classList.remove('open');bg.setAttribute('aria-expanded',false)}});
/* відкрито / зачинено за Києвом */
function status(){var el=$('#hours-status');if(!el)return;
 var p={};new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Kyiv',day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date()).forEach(function(x){p[x.type]=x.value});
 var m=+p.hour*60+ +p.minute,md=p.day+'/'+p.month,ny=md==='01/01'||(md==='31/12'&&m>=1125),o=!ny&&m>=540&&m<1125;
 el.className='stb '+(o?'open':'closed');el.textContent=ny?T('Зачинено до 2 січня','Закрыто до 2 января'):o?T('Відкрито до 18:45','Открыто до 18:45'):(innerWidth<1000?T('Відкриємось о 9:00','Откроемся в 9:00'):innerWidth<1300?T('Зачинено, відкриємось о 9:00','Закрыто, откроемся в 9:00'):m<540?T('Зараз зачинено, відкриємось сьогодні о 9:00','Сейчас закрыто, откроемся сегодня в 9:00'):T('Зараз зачинено, відкриємось завтра о 9:00','Сейчас закрыто, откроемся завтра в 9:00'))}
status();setInterval(status,60000);
/* курс */
var R=null,dec=function(k){return k==='EURUSD'?3:2};
$$('td[data-k]').forEach(function(td){var v=parseFloat($('.n',td).textContent);if(!isNaN(v)){R=R||{};(R[td.dataset.k]=R[td.dataset.k]||{})[td.dataset.s]=v}});
function board(){if(!R)return;
 $$('td[data-k]').forEach(function(td){var k=td.dataset.k,v=R[k]&&R[k][td.dataset.s];if(v==null)return;$('.n',td).textContent=(+v).toFixed(dec(k));
  var p=td.dataset.p,D=p?+(v-p).toFixed(3):0,s=$('.d',td);s.className='d'+(D>0?' up':D<0?' dn':'');s.textContent=D?(D>0?'▲ ':'▼ ')+Math.abs(D).toFixed(dec(k)):''});
 if(R.updated&&$('#last-updated'))$('#last-updated').textContent=T('Оновлено: ','Обновлено: ')+R.updated;
 if($('.home')&&R.USD)document.title='$ '+(+R.USD.buy).toFixed(2)+' / '+(+R.USD.sell).toFixed(2)+T(' — Обмін валют Харків на Гагаріна: курс долара, євро, злотого',' — Обмен валют Харьков на Гагарина: курс доллара, евро, злотого');
 var wk=$('.wk');if(wk&&R[wk.dataset.k])wk.innerHTML=week(wk.dataset.k,+(R[wk.dataset.k].sell-wk.dataset.w).toFixed(2));
 calc()}
function week(k,d){var o=k==='EUR',n={USD:T('долар','доллар'),EUR:T('євро','евро'),PLN:T('злотий','злотый')}[k],h=T('За тиждень ','За неделю ')+n+' ';
 if(!d)return h+(o?T('не змінилося','не изменилось'):T('не змінився','не изменился'))+T(' в ціні',' в цене');
 return '<b class="'+(d>0?'up">▲':'dn">▼')+'</b> '+h+(d>0?(o?T('подорожчало','подорожало'):T('подорожчав','подорожал')):(o?T('подешевшало','подешевело'):T('подешевшав','подешевел')))+' на <b>'+Math.abs(d).toFixed(2).replace('.',',')+' грн</b>'}
function load(){if(!$('.board'))return;fetch('/rates.json?t='+Date.now(),{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){if(j&&j.USD){R=j;board()}}).catch(function(){})}
/* калькулятор: до $500 — різниця 0,10 грн, як написано під табло */
function calc(){var a=$('#ca'),f=$('#cf'),o=$('#cr');if(!a||!R||!R.USD)return;
 var s=parseFloat(a.value.replace(/\s/g,'').replace(',','.')),x=f.value.split('_'),k=x[0],buy=x[1]==='buy',c=R[k];if(!c||!(s>0)){o.textContent='—';return}
 if(k==='EURUSD'){var q=buy?s*c.buy:s/c.sell;o.title='';o.textContent=(buy?q:s)<499.995?T('подзвоніть','позвоните'):'≈ '+q.toFixed(q>=1000?0:2).replace(/\B(?=(\d{3})+(?!\d))/g,' ')+(buy?' USD':' EUR');return}
 var usd=buy?s*c.buy/R.USD.buy:s/R.USD.sell,small=usd<499.995,rate=buy?c.buy-(small?.1:0):c.sell+(small?.1:0),v=buy?s*rate:s/rate;
 o.textContent='≈ '+v.toFixed(v>=1000?0:2).replace(/\B(?=(\d{3})+(?!\d))/g,' ')+' '+(buy?'грн':k);o.title=T('Курс ','Курс ')+rate.toFixed(2)}
if($('#ca')){$('#ca').oninput=calc;$('#cf').onchange=calc;$('#ca').onfocus=function(){this.select()}}
if($('.board')){calc();load();setInterval(load,300000);document.addEventListener('visibilitychange',function(){if(!document.hidden)load()})}
/* поділитися */
function pop(html){var p=document.createElement('div');p.className='pop';p.setAttribute('data-noi18n','1');p.innerHTML='<div>'+html+'</div>';p.onclick=function(e){if(e.target===p||e.target.closest('[data-x]'))p.remove()};document.body.appendChild(p);return p}
if($('#share-btn'))$('#share-btn').onclick=function(){if(!R)return;var f=function(k){return (+R[k].buy).toFixed(2)+' / '+(+R[k].sell).toFixed(2)};
 var t=T('Курс на Гагаріна (Харків)','Курс на Гагарина (Харьков)')+(R.updated?', '+R.updated:'')+':\n'+T('Долар ','Доллар ')+f('USD')+'\n'+T('Євро ','Евро ')+f('EUR')+'\n'+T('Злотий ','Злотый ')+f('PLN')+'\n'+T('Курс від $500','Курс от $500'),u='https://obmen-gagarina.site/'+(RU?'ru/':'')+'?src=share';
 if(/Android|iPhone|iPad/i.test(navigator.userAgent)&&navigator.share){navigator.share({text:t+'\n'+u}).catch(function(){});return}
 var E=encodeURIComponent,b=function(h,n,k){return '<a class="btn line" href="'+h+'" target="_blank" rel="noopener" data-share="'+k+'">'+n+'</a>'};
 var p=pop('<h2>'+T('Поділитися курсом','Поделиться курсом')+'</h2>'+b('https://t.me/share/url?url='+E(u)+'&text='+E(t),'Telegram','telegram')+b('https://wa.me/?text='+E(t+'\n'+u),'WhatsApp','whatsapp')+b('https://www.facebook.com/sharer/sharer.php?u='+E(u),'Facebook','facebook')+b('mailto:?body='+E(t+'\n'+u),T('Пошта','Почта'),'email')+'<button type="button" class="btn gold" data-share="copy">'+T('Копіювати текст','Копировать текст')+'</button><button type="button" class="btn line" data-x>'+T('Закрити','Закрыть')+'</button>');
 $('[data-share=copy]',p).onclick=function(){var b=this;navigator.clipboard&&navigator.clipboard.writeText(t+'\n'+u).then(function(){b.textContent=T('Скопійовано','Скопировано')})}};
/* мапа і графік — коли доходить до екрана */
function near(el,cb){if(!el)return;if(!('IntersectionObserver' in window)){cb();return}var io=new IntersectionObserver(function(e){if(e[0].isIntersecting){io.disconnect();cb()}},{rootMargin:'300px'});io.observe(el)}
near($('.map[data-src]'),function(){var m=$('.map'),f=document.createElement('iframe');f.title=T('Мапа','Карта');f.src=m.dataset.src;m.appendChild(f)});
var ch=$('#chart');
if(ch)fetch('/history.php').then(function(r){return r.json()}).then(function(j){if(!j.days||j.days.length<2)return;ch.hidden=false;var ccy=ch.dataset.c,per=31,box=$('#ch-box'),A=[],X,Y;
 function fd(s){var p=s.split('-');return p[2]+'.'+p[1]}
 function draw(){var all=j.days.filter(function(x){return x[ccy]}),from=new Date(Date.now()-per*864e5).toISOString().slice(0,10);A=all.filter(function(x){return x.d>=from});if(A.length<2)A=all.slice(-2);if(A.length<2){box.textContent='—';return}
  var W=box.clientWidth,H=box.clientHeight,v=[];A.forEach(function(x){v.push(x[ccy][0],x[ccy][1])});var mn=Math.min.apply(0,v),mx=Math.max.apply(0,v),pd=Math.max((mx-mn)*.12,.05);mn-=pd;mx+=pd;
  var L=42,B=22;X=function(i){return L+i*(W-L-8)/(A.length-1)};Y=function(z){return 6+(mx-z)/(mx-mn)*(H-B-6)};
  var g='',i;for(i=0;i<4;i++){var z=mn+(mx-mn)*(i+.5)/4;g+='<path d="M'+L+' '+Y(z)+'H'+W+'" stroke="var(--line)"/><text x="0" y="'+(Y(z)+4)+'">'+z.toFixed(2)+'</text>'}
  var st=Math.max(1,Math.ceil((A.length-1)/(W<500?4:8)));A.forEach(function(x,i){var last=i===A.length-1;if((i%st===0&&A.length-1-i>=st*.6)||last)g+='<text x="'+X(i)+'" y="'+(H-3)+'" text-anchor="'+(last?'end':i?'middle':'start')+'">'+fd(x.d)+'</text>'});
  var ln=function(k,c){return '<polyline fill="none" stroke="'+c+'" stroke-width="2.5" stroke-linejoin="round" points="'+A.map(function(x,i){return X(i).toFixed(1)+','+Y(x[ccy][k]).toFixed(1)}).join(' ')+'"/>'};
  box.innerHTML='<svg role="img" aria-label="'+T('Графік курсу','График курса')+'">'+g+ln(0,'var(--ch1)')+ln(1,'var(--ch2)')+'<g id="ch-h"></g></svg>';
  var f=A[0][ccy],l=A[A.length-1][ccy],D=+(l[0]-f[0]).toFixed(2);
  $('#ch-lg').innerHTML='<span><i style="background:var(--ch1)"></i>'+T('купівля','покупка')+' <b>'+l[0].toFixed(2)+'</b></span><span><i style="background:var(--ch2)"></i>'+T('продаж','продажа')+' <b>'+l[1].toFixed(2)+'</b></span><span>'+T('з ','с ')+fd(A[0].d)+': <b style="color:'+(D>0?'var(--up)':D<0?'var(--dn)':'')+'">'+(D>0?'▲ ':D<0?'▼ ':'')+Math.abs(D).toFixed(2)+'</b></span>'}
 function tip(x){if(!X||A.length<2)return;var r=box.getBoundingClientRect(),q=r.width/box.offsetWidth||1,b=0,m=1e9;A.forEach(function(p,i){var z=Math.abs(X(i)-(x-r.left)/q);if(z<m){m=z;b=i}});var p=A[b],c=p[ccy],t=$('.tip',box);
  if(!t){t=document.createElement('div');t.className='tip';box.appendChild(t)}
  $('#ch-h').innerHTML='<path d="M'+X(b)+' 0V'+(box.clientHeight-22)+'" stroke="var(--mut)" stroke-dasharray="3 3"/><circle cx="'+X(b)+'" cy="'+Y(c[0])+'" r="4.5" fill="var(--ch1)" stroke="#fff" stroke-width="2"/><circle cx="'+X(b)+'" cy="'+Y(c[1])+'" r="4.5" fill="var(--ch2)" stroke="#fff" stroke-width="2"/>';
  t.innerHTML='<b>'+fd(p.d)+'.'+p.d.slice(0,4)+'</b>'+T('Продаж ','Продажа ')+c[1].toFixed(2)+'<br>'+T('Купівля ','Покупка ')+c[0].toFixed(2);var w=t.offsetWidth;t.style.left=(X(b)+w+14>box.offsetWidth?X(b)-w-10:X(b)+10)+'px'}
 box.onmousemove=function(e){tip(e.clientX)};box.onmouseleave=function(){var t=$('.tip',box);t&&t.remove();$('#ch-h')&&($('#ch-h').innerHTML='')};
 ['touchstart','touchmove'].forEach(function(n){box.addEventListener(n,function(e){tip(e.touches[0].clientX)},{passive:true})});
 function tabs(id,cur,cb){$$('#'+id+' button').forEach(function(b){if(id==='ch-ccy'&&j.days.filter(function(x){return x[b.dataset.v]}).length<2){b.remove();return}b.classList.toggle('on',b.dataset.v===String(cur));b.onclick=function(){$$('#'+id+' button').forEach(function(x){x.classList.toggle('on',x===b)});cb(b.dataset.v);draw()}})}
 tabs('ch-ccy',ccy,function(v){ccy=v});tabs('ch-per',per,function(v){per=+v});draw();var rt;window.addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(draw,150)})}).catch(function(){});
/* кліки по партнерах */
document.addEventListener('click',function(e){var a=e.target.closest('a[data-trip]');if(a&&window.ogTrack)window.ogTrack('trip-'+a.dataset.trip)});
/* службове */
function adm(){var s=document.createElement('script');s.src='/kasa.js?v=2';document.body.appendChild(s)}
function hash(){if(location.hash==='#admin-g7x9'){history.replaceState(null,'',location.pathname);adm()}}
window.addEventListener('hashchange',hash);hash();
function two(el){var t=0;el.addEventListener('click',function(){var n=Date.now();if(n-t<700){t=0;adm()}else t=n})}
if($('.home')){var z=document.createElement('div');z.id='sl';z.style.cssText='position:absolute;right:0;bottom:0;width:110px;height:120px;z-index:2;touch-action:manipulation;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent';two(z);var bh=$('#last-updated');bh=bh&&bh.closest('p').parentNode.querySelector('h1,h2');if(bh){bh.style.touchAction='manipulation';bh.style.webkitUserSelect=bh.style.userSelect='none';two(bh)}var ft=$('.ft');if(ft){ft.style.position='relative';ft.appendChild(z)}}
})();

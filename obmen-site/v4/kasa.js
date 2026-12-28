/* Вікно оновлення курсу. Пароль перевіряє сервер (rates.php → auth.php), у коді його немає */
(function(){
if(document.getElementById('kasa'))return;
var K=[['usd','USD',.01],['eur','EUR',.01],['pln','PLN',.01],['eurusd','EUR/USD',.001]],pw='';try{pw=sessionStorage.getItem('admin_pw')||''}catch(e){}
var p=document.createElement('div');p.className='pop';p.id='kasa';p.setAttribute('data-noi18n','1');document.body.appendChild(p);
p.onclick=function(e){if(e.target===p||e.target.closest('[data-x]'))p.remove()};
function $(s){return p.querySelector(s)}
function login(m){p.innerHTML='<div><h2>Оновлення курсів</h2><input type="password" placeholder="Пароль" autocomplete="current-password"><p class="er"></p><button type="button" class="btn gold" data-go>Увійти</button><button type="button" class="btn line" data-x>Закрити</button></div>';
 $('.er').textContent=m||'';$('input').focus();var go=function(){var v=$('input').value,f=new FormData();f.append('action','check');f.append('pass',v);
  fetch('/rates.php',{method:'POST',body:f}).then(function(r){return r.json()}).then(function(j){if(j.ok){pw=v;try{sessionStorage.setItem('admin_pw',v)}catch(e){}form()}else $('.er').textContent=j.error||'Невірний пароль'}).catch(function(){$('.er').textContent='Помилка з’єднання з сервером'})};
 $('[data-go]').onclick=go;$('input').onkeydown=function(e){if(e.key==='Enter')go()}}
function form(){fetch('/rates.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).then(function(R){
 p.innerHTML='<div><h2>Оновлення курсів</h2><div class="r3"><span></span><span>Купівля</span><span>Продаж</span></div>'+K.map(function(k){return '<div class="r3"><span>'+k[1]+'</span><input type="number" inputmode="decimal" step="'+k[2]+'" id="k_'+k[0]+'_buy"><input type="number" inputmode="decimal" step="'+k[2]+'" id="k_'+k[0]+'_sell"></div>'}).join('')+'<p class="er"></p><p class="ok"></p><button type="button" class="btn gold" data-go>Зберегти курси</button><button type="button" class="btn line" data-np>Змінити пароль</button><button type="button" class="btn line" data-x>Закрити</button></div>';
 $('[data-np]').onclick=newp;
 K.forEach(function(k){var c=R[k[0].toUpperCase()]||{};$('#k_'+k[0]+'_buy').value=c.buy;$('#k_'+k[0]+'_sell').value=c.sell});
 $('[data-go]').onclick=function(){var b=this,f=new FormData(),bad='';f.append('pass',pw);$('.er').textContent=$('.ok').textContent='';
  K.forEach(function(k){var a=parseFloat($('#k_'+k[0]+'_buy').value),s=parseFloat($('#k_'+k[0]+'_sell').value);if(!(a>0)||!(s>0))bad='Заповніть '+k[1];else if(a>s)bad=k[1]+': купівля більша за продаж';f.append(k[0]+'_buy',a);f.append(k[0]+'_sell',s)});
  if(bad){$('.er').textContent=bad;return}
  b.disabled=true;b.textContent='Збереження…';fetch('/rates.php',{method:'POST',body:f}).then(function(r){return r.json()}).then(function(j){if(j.ok){$('.ok').textContent='Курси збережено, всі відвідувачі бачать нові';setTimeout(function(){location.reload()},1200)}else $('.er').textContent='Помилка: '+(j.error||'невідома')}).catch(function(){$('.er').textContent='Помилка з’єднання з сервером'}).then(function(){b.disabled=false;b.textContent='Зберегти курси'})}
 }).catch(function(){login('Помилка з’єднання з сервером')})}
function newp(){p.innerHTML='<div><h2>Новий пароль</h2><input type="password" placeholder="Новий пароль, від 8 знаків" autocomplete="new-password"><input type="password" placeholder="Ще раз" autocomplete="new-password"><p class="er"></p><p class="ok"></p><button type="button" class="btn gold" data-go>Зберегти пароль</button><button type="button" class="btn line" data-x>Закрити</button></div>';
 var i=p.querySelectorAll('input');i[0].focus();$('[data-go]').onclick=function(){$('.er').textContent='';if(i[0].value!==i[1].value){$('.er').textContent='Паролі не збігаються';return}
  var v=i[0].value,f=new FormData();f.append('action','newpass');f.append('pass',pw);f.append('new',v);
  fetch('/rates.php',{method:'POST',body:f}).then(function(r){return r.json()}).then(function(j){if(!j.ok){$('.er').textContent=j.error||'Не вдалося';return}pw=v;try{sessionStorage.setItem('admin_pw',v)}catch(e){}$('.ok').textContent='Пароль змінено';setTimeout(form,1200)}).catch(function(){$('.er').textContent='Помилка з’єднання з сервером'})}}
if(pw)form();else login();
})();

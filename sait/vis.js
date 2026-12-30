/* 21.12.2026: счётчик заходов по соцсетям (свой, без куки). Один раз за визит шлёт сеть в /p/vis. Смотреть — /sait в боте
   29.12.2026 (да Евгения): откуда пришёл человек, помним до закрытия вкладки и дописываем в кнопки оплаты Stripe
   (client_reference_id=web__<откуда>__<страница>). Кто принёс продажу, пишет sait/functions/tg/stripe.js. Метка группы Facebook: ?src=fbg-<код>
   30.12.2026 (да Евгения): ссылка в нашем ответе человеку под комментарием — ?src=fbk, ytk, thk. Идёт в свою сеть и ещё отдельной строкой */
(function(){try{
var q=new URLSearchParams(location.search),s=(q.get('src')||q.get('utm_source')||'').toLowerCase(),p=location.pathname.replace(/\/$/,''),r='',n='',M=/^fbg-[a-z0-9]{2,20}$/;
try{r=document.referrer?new URL(document.referrer).hostname:''}catch(e){}
var S={fbg:'fbg',fb:'fb',ig:'ig',tt:'tt',yt:'yt',th:'th',nov:'tg',ek:'tg',tg:'tg',tgnews:'tg',tgeko:'tg',kripto:'tg',wa:'wa',bot:'bot',x:'x',bs:'bs',li:'li',pin:'pin',lichka:'dm',dm:'dm'};
var P={'/ig':'ig','/fb':'fb','/fbg':'fbg','/tt':'tt','/yt':'yt','/th':'th','/tg':'tg','/wa':'wa','/x':'x','/bs':'bs','/li':'li','/pin':'pin'};
if(s){n=S[s]||(/^fbp/.test(s)?'fb':/^(ig|tt|yt|th|fbg|fb|pin|li|x|bs)/.test(s)?s.match(/^(ig|tt|yt|th|fbg|fb|pin|li|x|bs)/)[1]:'')}
if(!n&&P[p])n=P[p];
if(!n&&r){n=/facebook|fb\.com|fb\.me/.test(r)?'fb':/instagram/.test(r)?'ig':/threads/.test(r)?'th':/tiktok/.test(r)?'tt':/youtube|youtu\.be/.test(r)?'yt':/telegram|t\.me/.test(r)?'tg':/whatsapp/.test(r)?'wa':/pinterest/.test(r)?'pin':/linkedin/.test(r)?'li':/^(t\.co|x\.com|twitter\.com)$/.test(r)?'x':/bsky/.test(r)?'bs':/google\./.test(r)?'google':/bing\.|duckduckgo|yahoo|yandex|ecosia/.test(r)?'bing':/chatgpt|openai|perplexity|claude|gemini|copilot/.test(r)?'ai':/awin|tradedoubler|webgains|travelpayouts|cj\.com|addrevenue|linkshare/.test(r)?'partner':'other'}
if(!n)n=s?'other':'direct';
var svoy=r==location.hostname,c=s.replace(/[^a-z0-9_-]/g,'').slice(0,40)||n;
try{if(!svoy&&(s||!sessionStorage.getItem('kgs')))sessionStorage.setItem('kgs',c)}catch(e){}
document.addEventListener('click',function(e){try{
var a=e.target.closest&&e.target.closest('a[href*="buy.stripe.com"]');if(!a||sessionStorage.getItem('kg_pin'))return;
var u=new URL(a.href),k=sessionStorage.getItem('kgs')||'direct';if(u.hostname!='buy.stripe.com'||/^tg/.test(u.searchParams.get('client_reference_id')||''))return;
u.searchParams.set('client_reference_id','web__'+k+'__'+((p.split('/').pop()||'home').replace(/\.html$/,'').replace(/[^A-Za-z0-9-]/g,'').slice(0,90)||'home'));a.href=u.toString();
}catch(x){}},true);
if(sessionStorage.getItem('kgv'))return;sessionStorage.setItem('kgv','1');
if(svoy||n=='partner')return;
var z='/p/vis?n='+n+(M.test(s)?'&g='+s.slice(4):'')+(/^(fb|yt|th)k$/.test(s)?'&k=1':'');
navigator.sendBeacon?navigator.sendBeacon(z):fetch(z,{keepalive:true});
}catch(e){}})();

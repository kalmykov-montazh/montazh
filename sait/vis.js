/* 21.12.2026: счётчик заходов по соцсетям (свой, без куки). Один раз за визит шлёт сеть в /p/vis. Смотреть — /sait в боте */
(function(){try{
if(sessionStorage.getItem('kgv'))return;sessionStorage.setItem('kgv','1');
var q=new URLSearchParams(location.search),s=(q.get('src')||q.get('utm_source')||'').toLowerCase(),p=location.pathname.replace(/\/$/,''),r='',n='';
try{r=document.referrer?new URL(document.referrer).hostname:''}catch(e){}
if(r==location.hostname)return;
var S={fbg:'fbg',fb:'fb',ig:'ig',tt:'tt',yt:'yt',th:'th',nov:'tg',ek:'tg',tg:'tg',tgnews:'tg',tgeko:'tg',kripto:'tg',wa:'wa',bot:'bot',x:'x',bs:'bs',li:'li',pin:'pin',lichka:'dm',dm:'dm'};
var P={'/ig':'ig','/fb':'fb','/fbg':'fbg','/tt':'tt','/yt':'yt','/th':'th','/tg':'tg','/wa':'wa','/x':'x','/bs':'bs','/li':'li','/pin':'pin'};
if(s){n=S[s]||(/^fbp/.test(s)?'fb':/^(ig|tt|yt|th|fbg|fb|pin|li|x|bs)/.test(s)?s.match(/^(ig|tt|yt|th|fbg|fb|pin|li|x|bs)/)[1]:'')}
if(!n&&P[p])n=P[p];
if(!n&&r){n=/facebook|fb\.com|fb\.me/.test(r)?'fb':/instagram/.test(r)?'ig':/threads/.test(r)?'th':/tiktok/.test(r)?'tt':/youtube|youtu\.be/.test(r)?'yt':/telegram|t\.me/.test(r)?'tg':/whatsapp/.test(r)?'wa':/pinterest/.test(r)?'pin':/linkedin/.test(r)?'li':/^(t\.co|x\.com|twitter\.com)$/.test(r)?'x':/bsky/.test(r)?'bs':/google\./.test(r)?'google':/bing\.|duckduckgo|yahoo|yandex|ecosia/.test(r)?'bing':/chatgpt|openai|perplexity|claude|gemini|copilot/.test(r)?'ai':/awin|tradedoubler|webgains|travelpayouts|cj\.com|addrevenue|linkshare/.test(r)?'partner':'other'}
if(!n)n=s?'other':'direct';
if(n=='partner')return;
navigator.sendBeacon?navigator.sendBeacon('/p/vis?n='+n):fetch('/p/vis?n='+n,{keepalive:true});
}catch(e){}})();

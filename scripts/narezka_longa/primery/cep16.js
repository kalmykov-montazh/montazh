// Цепочка заказов обложек у GPT (26.12.2026). На странице проекта ChatGPT создать input aria-label=KGKOD, загрузить в него 3 живых кадра segodnya_1..3.jpg, FORMAT_SHORTS_bez_lica.jpg и zakaz*.json, потом выполнить этот скрипт.
// Запуск: kgvse(['s08','s02']). Журнал — window.kglog, адрес чата каждой обложки — sessionStorage kg16_<код>. Страницу не перезагружать, пока идёт цепочка.
const S=ms=>new Promise(r=>setTimeout(r,ms));window.kglog=window.kglog||[];
{const s=document.querySelector('[aria-label=KGKOD]');if(s&&s.files.length){const F=[...s.files];window.KF=['segodnya_1.jpg','segodnya_2.jpg','segodnya_3.jpg','FORMAT_SHORTS_bez_lica.jpg'].map(n=>F.find(f=>f.name==n));window.KZ=JSON.parse(await F.find(f=>f.name.endsWith('.json')).text());s.remove()}}
window.kgvse=async(K)=>{const L=window.kglog;for(const k of K){if(sessionStorage.getItem('kg16_'+k))continue;
if(location.pathname.includes('/c/')){const a=document.querySelector('button[aria-label="Новый чат в kalmykovgroup.com"]');if(!a){L.push(k+' нет кнопки');break}a.click()}
for(let i=0;i<20&&location.pathname.includes('/c/');i++)await S(500);await S(4000);
const dt=new DataTransfer();window.KF.forEach(f=>dt.items.add(f));
const e=[...document.querySelectorAll('.ProseMirror[contenteditable=true]')].filter(e=>e.getBoundingClientRect().height>0).pop();const q=e&&e.closest('form');const f=q&&[...q.querySelectorAll('input[type=file]')].find(x=>x.getAttribute('aria-label')=='Прикрепить файлы');
if(!f||!e||location.pathname.includes('/c/')||!location.pathname.includes('6b15bee8676881918b69e3fb2c6c6e42')){L.push(k+' нет поля '+location.pathname);break}
f.files=dt.files;f.dispatchEvent(new Event('change',{bubbles:true}));await S(4000);
let X=window.KZ.T;['{1}','{2}','{3}','{O}','{D}','{F}'].forEach((m,i)=>{X=X.split(m).join(window.KZ.J[k][i])});
e.focus();document.execCommand('selectAll');document.execCommand('insertText',false,X);let n,c,b;
for(let i=0;i<20;i++){await S(2000);n=q.querySelectorAll('button[aria-label^="Удалить"]').length;c=(e.innerText.match(/Это Claude/g)||[]).length;b=q.querySelector('button[aria-label="Отправить"]');if(i>3&&n===4&&c===1&&b&&!b.disabled)break}
if(n!==4||c!==1||!b||b.disabled){L.push(k+' стоп фото '+n+' текст '+c+' '+!!b);break}
b.click();for(let i=0;i<40&&!location.pathname.includes('/c/');i++)await S(500);await S(3000);
sessionStorage.setItem('kg16_'+k,location.href);L.push(k+' '+location.pathname.slice(-36));await S(25000)}L.push('конец')};1

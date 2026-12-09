window.KGNEW=async function(KEY,FNAME,TITLE,DESC,PRICE,TAGS,KEEP,CARDT,CARDL,CARDI){
const sl=ms=>new Promise(r=>setTimeout(r,ms));
for(let i=0;i<40 && !document.querySelector('#listing-tags-input');i++) await sl(500);
const BASE='https://kalmykovgroup.pages.dev/etsy-img-3820c0f5/';
const setv=(el,v)=>{const proto=el.tagName==='TEXTAREA'?HTMLTextAreaElement.prototype:HTMLInputElement.prototype;Object.getOwnPropertyDescriptor(proto,'value').set.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));};
const log=[];
// 1. photos: remove copied ones
let delAll=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='Удалить все');
if(delAll && document.querySelectorAll('[aria-label^="Перетащите"], img[src*="etsystatic"]').length){delAll.click();await sl(800);
 const c=[...document.querySelectorAll('[role=dialog] button, [role=alertdialog] button')].filter(x=>x.textContent.trim()==='Удалить все'&&x.offsetParent);c.length&&c[c.length-1].click();await sl(1500);log.push('photos cleared');}
// 2. load images
const blobs=[];for(const n of [1,2,3]){blobs.push(await (await fetch(BASE+KEY+'-'+n+'.jpg')).blob());}
// 3. video
const bmps=await Promise.all(blobs.map(b=>createImageBitmap(b)));
const cv=document.createElement('canvas');cv.width=1440;cv.height=1080;const g=cv.getContext('2d');
const st=cv.captureStream(30);const rec=new MediaRecorder(st,{mimeType:'video/mp4;codecs=avc1',videoBitsPerSecond:5e6});const ch=[];rec.ondataavailable=e=>e.data.size&&ch.push(e.data);
const T=[3.6,3.6,3.6],CARD=2.6,FADE=0.5,TOT=T.reduce((a,b)=>a+b,0)+CARD;
function drawImg(bm,t,dur,alpha){const z=1+0.07*(t/dur);const w=1440*z,h=1080*z;g.globalAlpha=alpha;g.drawImage(bm,(1440-w)/2,(1080-h)/2,w,h);g.globalAlpha=1;}
function card(a){g.globalAlpha=a;g.fillStyle='#0b0b0b';g.fillRect(0,0,1440,1080);g.strokeStyle='#c9a24a';g.lineWidth=6;g.strokeRect(60,60,1320,960);
 g.strokeRect(620,250,200,200);g.fillStyle='#c9a24a';g.textAlign='center';g.font='bold 110px Georgia';g.fillText('KG',720,392);
 g.fillStyle='#f6efe2';g.font='bold 64px Georgia';CARDT.split('|').forEach((l,i)=>g.fillText(l,720,560+i*78));
 g.fillStyle='#c9a24a';g.font='40px Arial';g.fillText(CARDL,720,800);g.font='bold 44px Arial';g.fillText(CARDI,720,880);g.globalAlpha=1;}
rec.start(250);const t0=performance.now();
await new Promise(res=>{function f(){const t=(performance.now()-t0)/1000;g.fillStyle='#14283c';g.fillRect(0,0,1440,1080);
 let acc=0;for(let i=0;i<3;i++){const s=acc,e=acc+T[i];if(t>=s&&t<e+FADE){const a=t<s+FADE&&i>0?(t-s)/FADE:1;drawImg(bmps[i],t-s,T[i]+FADE,Math.min(1,a));}acc=e;}
 if(t>=acc){card(Math.min(1,(t-acc)/FADE));}
 if(t<TOT)requestAnimationFrame(f);else res();}f();});
rec.stop();await new Promise(r=>rec.onstop=r);
const vid=new File([new Blob(ch,{type:'video/mp4'})],KEY.replace('_','-')+'-video.mp4',{type:'video/mp4'});log.push('video '+Math.round(vid.size/1024)+'KB');
// 4. upload photos + video
const dt=new DataTransfer();blobs.forEach((b,i)=>dt.items.add(new File([b],FNAME+'-'+(i+1)+'.jpg',{type:'image/jpeg'})));
let mi=[...document.querySelectorAll('input[type=file]')].find(i=>/image\/jpeg/.test(i.accept))||document.querySelector('input[type=file]');mi.files=dt.files;mi.dispatchEvent(new Event('change',{bubbles:true}));await sl(6000);
const dv=new DataTransfer();dv.items.add(vid);mi=[...document.querySelectorAll('input[type=file]')].find(i=>/video\/mp4/.test(i.accept))||document.querySelector('input[type=file]');mi.files=dv.files;mi.dispatchEvent(new Event('change',{bubbles:true}));await sl(8000);
// 5. texts
setv(document.querySelector('#listing-title-input'),TITLE);
const ds=document.querySelector('#listing-description-textarea')||document.querySelector('textarea[name=description]');setv(ds,DESC);
setv(document.querySelector('#listing-price-input'),PRICE);
const inp=document.querySelector('#listing-tags-input');let root=inp;for(let i=0;i<6;i++)root=root.parentElement;
for(let k=0;k<20;k++){const b=root.querySelector('button[aria-label^="Удалить тег"]');if(!b)break;b.click();await sl(150);}
const add=[...root.querySelectorAll('button')].find(b=>b.textContent.trim()==='Добавить');
for(const tg of TAGS){inp.focus();setv(inp,tg);await sl(120);add.click();await sl(200);}
log.push('tags '+root.querySelectorAll('button[aria-label^="Удалить тег"]').length);
// 6. digital files: remove copied files not in KEEP
for(let k=0;k<5;k++){const rows=[...document.querySelectorAll('*')].filter(e=>e.children.length===0&&/\.pdf$/i.test(e.textContent.trim()));const bad=rows.find(e=>!KEEP.includes(e.textContent.trim()));if(!bad)break;let p=bad;let btn=null;for(let j=0;j<6&&p&&!btn;j++){p=p.parentElement;btn=p&&[...p.querySelectorAll('button')].find(b=>b.textContent.trim()==='Удалить'||b.getAttribute('aria-label')==='Удалить');}if(!btn)break;btn.click();await sl(800);log.push('removed '+bad.textContent.trim());}
log.push('media '+document.querySelectorAll('[aria-label^="Перетащите для изменения позиции"]').length);
return log.join(' | ');};

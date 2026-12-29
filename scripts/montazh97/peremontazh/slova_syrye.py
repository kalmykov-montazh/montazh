# slova_syrye.py N — ЧТО ВЫРЕЗАНО ИЗ РЕЧИ. Правило Евгения 23.12.2026 15:26: «Ты вырезаешь мои слова только там, где я говорю повтор, перезапись с таких-то слов.
# Паузы подрезаешь. Всё остальное не вырезаешь без моего согласия». Для ВСЕХ видов: обычный шортс, склейка, склейка из нескольких записей.
# Слушает в сырой записи всё, что не попало в cuts (начало, промежутки, конец), и печатает, что там сказано:
#   вырезан дубль  — он сам сказал «заново / со слов / перезапись / повтор», можно
#   вместо хука    — только склейка: начало записи о том же, что записанный им новый хук, можно
#   вместо концовки — только склейка: старый призыв в конце записи («напишите в личку… пошёл работать»), вместо него записан новый, можно
#   ВЫРЕЗАНО       — причины нет, sostav.py ролик не пропустит. Вернуть слова в cuts. Если Евгений САМ согласился вырезать — начало фразы в поле mozhno и строкой в журнал, когда он это сказал
#   «заново» есть, но слов потом в ролике почти нет — тоже ВЫРЕЗАНО. Прочитал сырую запись глазами и это правда дубль — секунду в поле dubl_prochitan: [48.0]
# Поле do_pravila (стоит у роликов, собранных до 23.12.2026 15:26) — края и куски склейки только показывает. Новым роликам НЕ СТАВИТЬ.
import json,sys,os,subprocess,re
import numpy as np
sys.path.insert(0,'/home/claude/p2'); import rezy
n=sys.argv[1]; s=json.load(open('/home/claude/spec.json'))[n]; skl=not s.get('nohook'); old=bool(s.get('do_pravila'))
norm=lambda t: re.sub(r'[^а-яa-z0-9 ]','',t.lower().replace('ё','е'))
kor=lambda t: {q[:5] for q in norm(t).split() if len(q)>3 or q.isdigit()}
ZAN=r'занов|со слов|перезапис|за нов|дубль|\bповтор(яю|ю)?\b|\bзан\w+ (со? )?слов'
def slushat(w,d,a,b):                                     # распознавалка берёт до 15 с, длинное делим в самом тихом месте
    o=[]
    while b-a>14:
        i=int((a+8)*100); r=a+8+int(np.argmin(np.convolve(d[i:i+600],np.ones(15),'same')[8:-8])+8)/100; o.append(rezy.tr(w,a,r)); a=r
    return ' '.join(o+[rezy.tr(w,a,b)])
Z={}                                                     # запись -> взятые куски
for q in (s.get('parts') or [s]): Z.setdefault(q['raw'],[]).extend([c[0],c[1]] for c in q['cuts'])
if s.get('end_raw') and s.get('raw') in Z: Z[s['raw']].append(list(s['end_raw'])[:2])
k=0
for raw,c in Z.items():
    R=os.path.normpath('/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/'+raw+'.mp4'); w=f'/tmp/syr{n}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',R,'-ac','1','-ar','16000',w],check=True)
    _,d=rezy.load(w); c.sort(); T=len(d)/100; G=[(a,b,0) for (_,a),(b,_) in zip(c,c[1:]) if b-a>.35]
    G=[(0,c[0][0],-1)]*(c[0][0]>.35)+G+[(c[-1][1],T,1)]*(T-c[-1][1]>.35)
    for a,b,kray in G:
        if (np.convolve(d[int(a*100):int(b*100)]>-40,np.ones(5),'same')>=4).sum()<25: continue   # тишина
        t=slushat(w,d,a,b); q=norm(re.sub(r'\[[^\]]*\]|\*[^*]*\*|\([^)]*\)',' ',t))   # «[звук птиц]», «*шум*» — пометка распознавалки о шуме, а не слова (29.12.2026)
        if len(q.split())<2: continue
        # 29.12.2026: маленькая распознавалка не слышит «заново» или сочиняет слова в тишине. Прочитал место большой распознавалкой, и он там сам велел переписать —
        # zanovo: [[секунда, "его слова оттуда"]]. Принимается только с его словом «заново / со слов / повтор» и только если секунда внутри вырезанного куска
        zv=next((x for x in s.get('zanovo',[]) if a<=x[0]<=b and re.search(ZAN,norm(x[1]))),None)
        if zv: print('вырезан дубль',f'{a:.1f}–{b:.1f}: на {zv[0]} с он сказал «{zv[1]}» (прочитано по полной записи) |',t.strip()[:200]); continue
        zz=list(re.finditer(ZAN,q)); zan=zz[-1] if zz else None; m=any(norm(x) in q for x in s.get('mozhno',[])); K=kor(t); H=kor(s.get('hook',''))
        nov=bool(zan) and len(q[zan.end():].split())>8       # выброшено и то, что сказано ПОСЛЕ «заново», то есть удачный дубль
        net=''                                                # слова «неудачного дубля», которых в новом дубле нет: значит, ушла мысль или «заново» было обычным словом
        if zan and not m and not nov and not any(a-1<=x<=b+1 for x in s.get('dubl_prochitan',[])):
            y=next((x for x in c if x[0]>=b-.05),None); D=kor(q[:zan.start()]); p=kor(slushat(w,d,y[0],min(T,y[0]+max(15,1.3*(b-a))))) if y else set()
            if len(D)>=3 and len(D&p)<.4*len(D): net=' '.join(sorted(D-p))
        huk=skl and kray==-1 and len(K&H)>=.35*max(1,min(len(K),len(H)))
        kon=skl and kray==1 and re.search(r'личк|шапк\w* проф|на моем сайте|пошел работать|подпис(ыв|ат)',' '.join(q.split()[:20]))
        slovo='по его согласию' if m else 'вырезан дубль' if zan and not nov and not net else 'вместо хука' if huk else 'вместо концовки' if kon else 'ВЫРЕЗАНО'
        if slovo=='ВЫРЕЗАНО' and old and (skl or s.get('parts') or kray): slovo='срезано до правила'
        k+=slovo=='ВЫРЕЗАНО'; print(slovo,f'{a:.1f}–{b:.1f}:',t.strip(),'| похоже на дубль, но в новом дубле нет слов: '+net if net else '')
    os.remove(w)
print('слова: вырезанных мест без причины',k)

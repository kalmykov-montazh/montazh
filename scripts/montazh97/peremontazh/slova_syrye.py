# slova_syrye.py N — ЧТО ВЫРЕЗАНО ИЗ РЕЧИ (Евгений 22–23.12.2026: «не режь ты мои слова»). Слушает в сырой записи промежутки между кусками cuts и печатает, что там сказано.
# Каждая строка «ВЫРЕЗАНО» должна объясняться его «заново / со слов / перезаписываю» или его «вырезай» в чате (поле mozhno в spec.json: ["начало фразы", …]).
# Для обычных шортсов (одна запись). В склейках куски выбраны из разных мест нарочно, там не нужно.
import json,sys,os,subprocess,re
import numpy as np
sys.path.insert(0,'/home/claude/p2'); import rezy
n=sys.argv[1]; s=json.load(open('/home/claude/spec.json'))[n]
if not s.get('nohook') or s.get('parts'): sys.exit(0)
R='/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/'+s['raw']+'.mp4'; w=f'/tmp/syr{n}.wav'
subprocess.run(['ffmpeg','-v','error','-y','-i',R,'-ac','1','-ar','16000',w],check=True)
_,d=rezy.load(w); c=sorted([q[0],q[1]] for q in s['cuts']); e=s.get('end_raw'); c+=[list(e)] if e else []; c.sort(); G=[(a[1],b[0]) for a,b in zip(c,c[1:]) if b[0]-a[1]>.35]
norm=lambda t: re.sub(r'[^а-яa-z0-9 ]','',t.lower().replace('ё','е')); k=0
for a,b in G:
    if (np.convolve(d[int(a*100):int(b*100)]>-40,np.ones(5),'same')>=4).sum()<25: continue   # тишина
    t=rezy.tr(w,a,b); q=norm(t)
    if len(q.split())<2: continue
    ok=bool(re.search(r'занов|со слов|перезапис|за нов|дубль',q)) or any(norm(m) in q for m in s.get('mozhno',[])); k+=not ok
    print('ВЫРЕЗАНО' if not ok else 'вырезан дубль',f'{a:.1f}–{b:.1f}:',t.strip())
print('слова: вырезанных мест без причины',k); os.remove(w)

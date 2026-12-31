#!/usr/bin/env python3
# ochered.py — ЖИВОЙ СПИСОК ВЫХОДА ШОРТСОВ (Евгений 27.12.2026 04:48: «вставляем свой ролик, и чтобы ничего не терялось»). Порядок — README.md рядом
# Список — ochered.json, для чтения — SPISOK.md (пишется сам). Главное — папка «Готовые»: sverka сравнивает с ней и находит роликов без даты
#   pokaz [дней]                        показать
#   vstavit "<папка>" ДД.ММ сем=внж [до=ДД.ММ] [срок=ДД.ММ] [обл=1]   свой ролик на день; до= — любой день от ДД.ММ до этой даты
#   dobavit "<папка>" ДД.ММ сем=внж [срок=…]    обычный новый ролик: первый свободный день не раньше ДД.ММ
#   vernut "<папка>"                    ролик сняли с соцсетей (место отдали новости) — вернуть и дать ближайшее свободное место
#   ubrat "<папка>"                     больше не ставить (только по слову Евгения)
#   sverka <файл со списком папок «Готовых»>    кто без даты, кто не вышел вовремя, кто пропал
import sys,json,os,re,datetime as D
Z=os.path.dirname(os.path.abspath(__file__)); F=os.environ.get('OCH') or Z+'/ochered.json'; S=json.load(open(F)) if os.path.exists(F) else []
SEG=D.date.fromisoformat(os.environ['SEGODNYA']) if os.environ.get('SEGODNYA') else (D.datetime.now(D.timezone(D.timedelta(hours=1)))).date(); CH=int(os.environ.get('CHAS') or D.datetime.now(D.timezone(D.timedelta(hours=1))).hour)
STOIT=SEG+D.timedelta(3 if CH>=20 else 2)   # по эту дату всё уже в соцсетях: раскладка в 20:23 ставит сегодня+3, до неё стоит сегодня+2
FS=F+'.stoit'; os.path.exists(FS) and (STOIT:=max(STOIT,D.date.fromisoformat(open(FS).read().strip())))   # раскладка через день ставит сегодня+4: последний занятый день пишет sverka
d_=D.date.fromisoformat; HIT={'внж','деньги','здор'}; PIK=(2,5,6); N='ПН ВТ СР ЧТ ПТ СБ ВС'.split()
def dt(t):
    q=[int(x) for x in t.split('.')]; r=D.date(q[2] if len(q)>2 else SEG.year,q[1],q[0]); return r if len(q)>2 or r>=SEG-D.timedelta(60) else r.replace(year=r.year+1)
den=lambda x:[r for r in S if r['data']==x.isoformat()]
def okno(r,x):   # свободное окно дня: хитам 2, 5, 6, остальным 1, 3, 4, потом любое
    z={q['okno'] for q in den(x) if q is not r}; o=(2,5,6,1,3,4) if r['sem'] in HIT else (1,3,4,5,6,2); return next((k for k in o if k not in z),None)
def blizko(r,x):  # та же тема ближе 30 дней: пары в поле para у любого из двух
    for q in S:
        if q is r or not q['data']: continue
        if (q['papka'] in r.get('para',[]) or r['papka'] in q.get('para',[])) and abs((d_(q['data'])-x).days)<min(30,abs((d_(q['data'])-d_(r['data'])).days) if r.get('data') else 30): return q['papka']
def mozhno(r,x,zhestko=False):
    if x<=STOIT: return False
    if r.get('ne_ranshe') and x<d_(r['ne_ranshe']): return False
    if r.get('srok') and x>d_(r['srok']): return False
    if any(q['sem']==r['sem'] for q in den(x) if q is not r) and not zhestko: return False
    return not blizko(r,x) and okno(r,x) is not None
def postavit(r,x): r['okno']=okno(r,x); r['data']=x.isoformat()
def blizhajshee(r,ot,do=None):
    x=max(ot,STOIT+D.timedelta(1)); k=do or (d_(r['srok']) if r.get('srok') else x+D.timedelta(120))
    while x<=k:
        if mozhno(r,x): return x
        x+=D.timedelta(1)
def najti(p): return next((r for r in S if r['papka']==p),None)
def zapis():
    S.sort(key=lambda r:(r['data'] or '9',r['okno'] or 9)); json.dump(S,open(F,'w'),ensure_ascii=False,indent=0)
    if os.environ.get('OCH'): return
    o=['# Живой список выхода шортсов',f'Обновлён {SEG:%d.%m.%Y}. Руками не править, только ochered.py. ▫️ — обложка ещё старая. ⏰ — крайний срок','']
    for x in sorted({r['data'] for r in S if r['data']}): q=d_(x); L=den(q); o.append(f"- {N[q.weekday()]} {q:%d.%m} ({len(L)} из 6): "+' · '.join(f"{r['okno']} {r['papka']}"+('' if r.get('obl') else ' ▫️')+(f" ⏰{d_(r['srok']):%d.%m}" if r.get('srok') else '')+(' (НЕ СНЯТ)' if r.get('ne_snyat') else '') for r in sorted(L,key=lambda r:r['okno'])))
    b=[r['papka'] for r in S if not r['data']]; o+=['','БЕЗ ДАТЫ: '+(', '.join(b) if b else 'никого')]; open(Z+'/SPISOK.md','w').write('\n'.join(o)+'\n')
def vstavit(r,x,do=None):
    if x<=STOIT and not do: return f'СТОП: {x:%d.%m} уже стоит в соцсетях (по {STOIT:%d.%m}). Нужно слово Евгения, какой ролик снять; снять через snyat.yml, потом vernut'
    t=next((y for y in (x+D.timedelta(k) for k in range(((do or x)-x).days+1)) if mozhno(r,y)),None)
    if t: postavit(r,t); return f'встал {t:%d.%m} окно {r["okno"]}, никого не двигали'
    t=next((y for y in (x+D.timedelta(k) for k in range(((do or x)-x).days+1)) if sum(q['sem']==r['sem'] for q in den(y))<2 and mozhno(r,y,True)),None)
    if t: postavit(r,t); return f'встал {t:%d.%m} окно {r["okno"]}, никого не двигали. В этот день уже есть похожая рубрика «{r["sem"]}»: '+', '.join(q['papka'].split('/')[-1] for q in den(t) if q['sem']==r['sem'] and q is not r)
    for y in (x+D.timedelta(k) for k in range(((do or x)-x).days+1)):   # мест нет: уступает один, без срока, сначала с той же темой, потом не хит
        if y<=STOIT: continue
        if blizko(r,y): continue
        tem=[q for q in den(y) if q['sem']==r['sem']]
        for q in sorted(tem or den(y),key=lambda q:(q['sem'] in HIT,q['okno'] in PIK)):
            if q.get('srok') or q.get('svoj'): continue
            b,o=q['data'],q['okno']; q['data']=None; q['okno']=None
            if okno(r,y) is None: q['data'],q['okno']=b,o; continue
            r['data']=y.isoformat(); r['okno']=o; q['data']=b; n=None; q_ne=y+D.timedelta(1)
            n=blizhajshee(q,q_ne)
            if n: q['data']=None; postavit(q,n); return f'встал {y:%d.%m} окно {o}; «{q["papka"]}» переехал на {n:%d.%m} окно {q["okno"]}'
            r['data']=r['okno']=None; q['okno']=o
    return 'СТОП: места нет, у всех крайний срок или та же тема ближе 30 дней. Показать Евгению'
def main(a):
    k=dict(x.split('=',1) for x in a[1:] if '=' in x); a=[x for x in a if '=' not in x] or ['pokaz']; kom=a[0]
    if kom=='pokaz':
        do=SEG+D.timedelta(int(a[1]) if len(a)>1 else 400)
        for x in sorted({r['data'] for r in S if r['data'] and d_(r['data'])<=do}): print(x,' · '.join(f"{r['okno']} {r['papka'].split('/')[-1]}" for r in sorted(den(d_(x)),key=lambda r:r['okno'])))
        return 0
    if kom=='sverka':
        G={l.strip().rstrip('/') for l in open(a[1]) if l.strip()}; P={r['papka'] for r in S}; pl=0; NR={}
        for l in (open(a[2]) if len(a)>2 else []):   # «Папка/Название/НЕ РАНЬШЕ 01.03.2027.txt» — ждёт своей даты
            m=re.match(r'(.*)/НЕ РАНЬШЕ (\d\d\.\d\d\.\d{4})',l.strip()); m and NR.update({m[1]:dt(m[2])})
        KP={re.sub(r'^\d+ ','',l.strip().rstrip('/')) for l in (open(a[3]) if len(a)>3 else [])}; stoit=STOIT   # «К публикации»: «353 37 Стало плохо»
        for r in [r for r in S if r['data'] and not r.get('ne_snyat')]:
            x=d_(r['data'])
            if r['papka'] in G and x<=SEG: r['data']=r['okno']=None; n=blizhajshee(r,SEG); print(f'НЕ ВЫШЕЛ {x:%d.%m}, снова в списке:',r['papka'],'→',n or 'МЕСТА НЕТ'); n and postavit(r,n); pl+=not n
            elif r['papka'] not in G and r['papka'].split('/')[-1] in KP: S.remove(r); stoit=max(stoit,x) if x<=SEG+D.timedelta(5) else stoit   # ролик поставили раньше его даты в списке: дальше сегодня+5 соцсети занятыми не бывают (31.12.2026)
            elif r['papka'] not in G and x<=STOIT: S.remove(r)   # ушёл в «К публикации» или вышел
            elif r['papka'] not in G: print('ПРОПАЛ из «Готовых», а дата',f'{x:%d.%m}:',r['papka']); pl+=1
        for g in sorted(G-P):
            if NR.get(g,SEG)>STOIT+D.timedelta(30): print('ждёт своей даты',f'{NR[g]:%d.%m.%Y}:',g); continue
            print('БЕЗ ДАТЫ:',g,'→ dobavit'); pl+=1
        if stoit>STOIT: open(FS,'w').write(stoit.isoformat()); print(f'в соцсетях занято по {stoit:%d.%m} включительно')
        zapis(); print('СВЕРКА:',f'в «Готовых» {len(G)}, в списке {len(S)}, вопросов {pl}'); return 1 if pl else 0
    r=najti(a[1])
    if kom=='ubrat': S.remove(r); zapis(); print('убран'); return 0
    if kom=='vernut': r=r or dict(papka=a[1],sem=k['сем'],data=None,okno=None); r in S or S.append(r); r['data']=r['okno']=None; n=blizhajshee(r,SEG); n and postavit(r,n); zapis(); print('вернулся',n or 'МЕСТА НЕТ'); return 0 if n else 1
    if not r: r=dict(papka=a[1],sem=k['сем'],data=None,okno=None); S.append(r)
    for q,z in (('сем','sem'),('обл','obl')):
        if q in k: r[z]=k[q] if q=='сем' else int(k[q])
    if 'срок' in k: r['srok']=dt(k['срок']).isoformat()
    st=(r['data'],r['okno']); r['data']=r['okno']=None; x=dt(a[2])
    if kom=='vstavit': r['svoj']=1; t=vstavit(r,x,dt(k['до']) if 'до' in k else None)
    else: n=blizhajshee(r,x); n and postavit(r,n); t=f'встал {n:%d.%m} окно {r["okno"]}' if n else 'СТОП: места нет'
    if t.startswith('СТОП'): r['data'],r['okno']=st; 
    if t.startswith('СТОП') and not st[0]: S.remove(r)
    zapis(); print(r['papka'],'—',t); return 1 if t.startswith('СТОП') else 0
if __name__=='__main__': sys.exit(main(sys.argv[1:]))

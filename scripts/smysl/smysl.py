#!/usr/bin/env python3
# smysl.py — ПРОВЕРКА СМЫСЛА, ОБЯЗАТЕЛЬНА ДЛЯ КАЖДОГО РОЛИКА (Евгений 23.12.2026 03:48: «чтобы без него не пропускала проверка»).
# Программы ловят срезанные слова, шум и паузы. Понять, что фраза не к месту, может только тот, кто прочитал текст. Поэтому:
#   1) smysl.py pokaz <ролик> [папка_распознанных_сырых]  — печатает весь текст по фразам, места склеек ✂ и вопрос для второго читателя
#   2) прочитать самому и отдать текст второму читателю (Muse, чат «kalmykovgroup.com — главный»; у неё лимит — GPT). Про монтаж ему не рассказывать
#   3) smysl.py ok <ролик> --chital "что проверил, своими словами" --vtoroy "Muse: ответ" [--syrye папка]   — ставит отметку
# ЭКОНОМИЯ ЛИМИТА (Евгений 23.12.2026 14:24): пересборки и правки читает только Claude, --vtoroy "без коллег: пересборка". Второй читатель — новые ролики, ОДНИМ файлом на всю пачку и один раз.
# Отметка привязана к тексту и резам. Поменял хоть слово или рез — отметка слетает, читать заново.
# Без отметки sostav.py и sostav_narezka.py пишут «СМЫСЛ НЕ ПРОЧИТАН» и ролик не попадает ни в «На проверке», ни в «Готовые».
# Ролик: номер из spec.json (126) или код нарезки (p05, путь к cfg.py тоже можно).
import sys,os,json,re,hashlib,runpy,glob,time
Z=os.path.dirname(os.path.abspath(__file__)); S=os.path.dirname(Z)
def _spec(n):
    for p in ('/home/claude/spec.json',f'{S}/montazh97/peremontazh/spec.json') if __name__!='__main__' else (f'{S}/montazh97/peremontazh/spec.json',):
        if os.path.exists(p):
            d=json.load(open(p)).get(str(n))
            if d: return d
def _cfg(n):
    if n.endswith('cfg.py') or n.endswith('.py'): p=n
    else:
        k=sorted(glob.glob(f'{S}/narezka_longa/primery/*/{n}.py')); p=k[-1] if k else None
    if p and os.path.exists(p): return runpy.run_path(p,init_globals={'D':os.path.dirname(os.path.abspath(p))})
def otpechatok(d=None,cfg=None):
    if d is not None: x=[d.get('hook'),d.get('text'),d.get('cuts'),[[q.get('raw'),q.get('cuts')] for q in d.get('parts') or []],d.get('ending'),d.get('end_text'),d.get('end_raw')]
    else: x=[[round(p['a'],2),round(p['b'],2),p['t'],[list(v) for v in p.get('vyrez',())]] for p in cfg['parts']]
    return hashlib.sha1(json.dumps(x,ensure_ascii=False).encode()).hexdigest()[:12]
def proverit(imya,d=None,cfg=None):   # для sostav.py и sostav_narezka.py: None — всё хорошо, иначе текст ошибки
    f=f'{Z}/otmetki/{imya}.json'; h=otpechatok(d,cfg); kak=f'прочитать текст целиком и поставить отметку: python3 scripts/smysl/smysl.py pokaz {imya}, потом ok (порядок — вверху smysl.py)'
    if not os.path.exists(f): return 'СМЫСЛ НЕ ПРОЧИТАН: '+kak
    if json.load(open(f)).get('otpechatok')!=h: return 'СМЫСЛ: текст или резы поменялись после прочтения, '+kak
def tekst(n):
    d=_spec(n)
    if d:
        r=[('ХУК',d['hook'])] if d.get('hook') and not d.get('nohook') else []
        r.append(('ТЕЛО',d.get('text',''))); r.append(('КОНЦОВКА',d.get('end_text') or f"голосом из банка, номер {d.get('ending')}")); return d,None,r
    c=_cfg(n)
    if c: return None,c,[(f"кусок {i+1}",p['t']) for i,p in enumerate(c['parts'])]
    sys.exit(f'нет такого ролика: {n}')
def dubli(n,d,papka):   # взята ли в ролик фраза, которую он забраковал словом «заново»
    # «заново» бывает словом самой фразы («бронируете заново») или относится к следующей. Прочитал это место глазами в сырой записи — секунду слова в spec: "dubli_ok":[17.8]
    bad=[]
    for q in d.get('parts') or [d]:
        f=f"{papka}/{q['raw'].split('/')[-1]}.json"
        if not os.path.exists(f): bad.append('нет распознанной сырой записи '+f); continue
        g=json.load(open(f))['g']; C=[(c[0],c[1]) for c in q['cuts']]; inn=lambda t:any(a-.1<=t<b-.05 for a,b in C); last=-9
        for i,(w,t) in enumerate(g):
            nx=g[i+1][0] if i+1<len(g) else ''
            if not (re.match(r'занов|перезап',w) or (w=='со' and nx.startswith('слов'))) or t-last<4: continue
            last=t; L=[x[0] for x in g[max(0,i-3):i] if inn(x[1])]
            if L and not any(abs(t-o)<.6 for o in d.get('dubli_ok') or []): bad.append(f'{t:.1f} с: перед его «{w}» в ролик взято «'+' '.join(x[0] for x in g[max(0,i-8):i] if inn(x[1]))+'»')
    return bad
VOPROS='''Это Claude. Прочитай текст короткого ролика как зритель, который видит его впервые. Ничего не переписывай. Ответь по пунктам:
1) есть ли фраза или 2–3 слова, которые не к месту, оборваны или ни к чему не относятся (процитируй);
2) есть ли место, где мысль перескочила и непонятно, о чём речь;
3) выполняет ли ролик то, что обещает первая фраза;
4) есть ли повтор или противоречие, сходятся ли счёт и цифры («3 вещи», а названо 2).
Всё в порядке — напиши «чисто».'''
if __name__=='__main__':
    if len(sys.argv)<3: sys.exit(open(__file__).read().split('import sys')[0])
    kom,n=sys.argv[1:3]; imya=re.sub(r'\.py$','',os.path.basename(n)); d,c,T=tekst(n)
    if kom=='pokaz':
        for k,t in T:
            print(f'\n[{k}]')
            for i,f in enumerate(re.split(r'(?<=[.!?…])\s+',t.strip()),1): print(f'  {i}. {f}')
        if d and len(sys.argv)>3: print('\nДУБЛИ:',*(dubli(n,d,sys.argv[3]) or ['нет']),sep='\n  ')
        print('\nКаждая фраза: понятна сама по себе? связана с прошлой и следующей? обещание хука выполнено? «первое, второе» и числа сходятся? нет ли остатка чужой мысли или неудачного дубля?\n\n--- ВТОРОМУ ЧИТАТЕЛЮ ---\n'+VOPROS+'\n\n'+' '.join(t for k,t in T if not t.startswith('голосом из банка')))
    elif kom=='ok':
        a=dict(zip(sys.argv[3::2],sys.argv[4::2])); ch,vt=a.get('--chital','').strip(),a.get('--vtoroy','').strip()
        if len(ch)<30: sys.exit('СТОП: --chital пустой или отписка. Напиши, о чём ролик и что проверил по смыслу')
        if len(vt)<8 or ':' not in vt: sys.exit('СТОП: нет ответа второго читателя, --vtoroy "Muse: …"')
        if d and not d.get('nohook') and '--syrye' not in a: sys.exit('СТОП: для склейки нужна папка распознанных сырых записей, --syrye папка')
        if d and '--syrye' in a:
            b=dubli(n,d,a['--syrye'])
            if b: sys.exit('СТОП, НЕУДАЧНЫЙ ДУБЛЬ:\n  '+'\n  '.join(b))
        os.makedirs(f'{Z}/otmetki',exist_ok=True); json.dump({'otpechatok':otpechatok(d,c),'kogda':time.strftime('%d.%m.%Y %H:%M'),'chital':ch,'vtoroy':vt},open(f'{Z}/otmetki/{imya}.json','w'),ensure_ascii=False,indent=1); print('СМЫСЛ',imya,'отметка стоит. Теперь git add, commit, push, потом сборка')
    else: sys.exit('команды: pokaz, ok')

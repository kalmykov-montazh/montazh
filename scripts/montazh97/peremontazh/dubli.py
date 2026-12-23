# dubli.py <папка с распознанными сырыми, json {"g":[[слово,сек]…]}> N… — НЕ ВЗЯТ ЛИ НЕУДАЧНЫЙ ДУБЛЬ (Евгений 23.12.2026, склейка 126: в ролик попало «деньги на жизнь» перед его «заново»).
# Фраза, которую он сам забраковал словом «заново / со слов / перезапишем», стоит в сырой записи ПРЯМО ПЕРЕД этим словом. Если наш кусок cuts заканчивается там — это брак.
# Строка «ДУБЛЬ» = переделать cuts: брать то, что сказано ПОСЛЕ «заново», или вырезать фразу целиком. Запускать для каждой склейки ДО сборки.
import json,sys,re,os
S=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'spec.json'))); P=sys.argv[1]; bad=0
for n in sys.argv[2:]:
    d=S[n]; f=f"{P}/{d['raw'].split('/')[-1]}.json"
    if not os.path.exists(f): print(n,'НЕТ РАСПОЗНАННОЙ СЫРОЙ',f); bad+=1; continue
    g=json.load(open(f))['g']; C=[(c[0],c[1]) for c in d['cuts']]; inn=lambda t: any(a-.1<=t<b-.05 for a,b in C); k0=bad; last=-9
    for i,(w,t) in enumerate(g):
        nx=g[i+1][0] if i+1<len(g) else ''
        if not (re.match(r'занов|перезап',w) or (w=='со' and nx.startswith('слов'))) or t-last<4: continue
        last=t; L=[x for x in g[max(0,i-3):i] if inn(x[1])]
        if L: bad+=1; print(n,f'ДУБЛЬ {t:.1f} с: перед «{w}» взято в ролик:',' '.join(x[0] for x in g[max(0,i-8):i] if inn(x[1])))
    if bad==k0: print(n,'дублей нет')
sys.exit(bad>0)

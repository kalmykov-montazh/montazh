# rezy2.py [id…]: каждый кусок — первые и последние слова по ДВУМ точным распознавалкам сырой записи; где рез режет слово
import json,runpy,re,sys,glob,difflib
ok=json.load(open('/home/claude/okna.json')); n=lambda s: re.sub(r'[^а-яa-z0-9]','',s.lower().replace('ё','е'))
for i in sys.argv[1:] or sorted(ok):
    C=runpy.run_path(f'/home/claude/kl/{i}/cfg.py'); R=json.load(open(f'/home/claude/res/r_{i}.json')); o=ok[i][0]
    W=[(n(w),a+o,b+o) for w,a,b,p in R['w'] if n(w)]; G=[(n(w),a+o) for w,a in R['g'] if n(w)]
    for k,p in enumerate(C['parts']):
        a,b=p['a'],p['b']
        wl=[x for x in W if a-1.2<x[1]<a+.9]; we=[x for x in W if b-1.3<x[2] and x[1]<b+.9]
        ge=[(x[0],round(x[1],2)) for x in G if b-1.2<x[1]<b+.9]; gl=[(x[0],round(x[1],2)) for x in G if a-1<x[1]<a+.9]
        cut=[x for x in W if x[1]+.04<b<x[2]-.06]; cuta=[x for x in W if x[1]+.12<a<x[2]-.06]
        fl=('КОНЕЦ В СЛОВЕ '+cut[0][0] if cut else '')+(' НАЧАЛО В СЛОВЕ '+cuta[0][0] if cuta else '')
        tx=p['t'].split(); print(f"{i}.{k} a={a:.2f} b={b:.2f} «{' '.join(tx[:2])} … {' '.join(tx[-2:])}» {fl}\n     нач W {[(x[0],round(x[1],2),round(x[2],2)) for x in wl]}\n     кон W {[(x[0],round(x[1],2),round(x[2],2)) for x in we]} G {ge}")

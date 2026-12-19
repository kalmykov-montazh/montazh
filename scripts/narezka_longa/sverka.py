# сверка субтитров с двумя независимыми распознавалками: python3 sverka.py [id…] (res/f_<id>.json)
import json,re,sys,glob,difflib,runpy
from collections import Counter
ids=sys.argv[1:] or sorted(f.split('f_')[1][:-5] for f in glob.glob('/home/claude/res/f_*.json'))
Z={'0':'ноль'}
def n(s): return re.sub(r'[^а-яa-z0-9%€]','',s.lower().replace('ё','е'))
for i in ids:
    C=runpy.run_path(f'/home/claude/kl/{i}/cfg.py'); R=json.load(open(f'/home/claude/res/f_{i}.json'))
    S=[(n(w),k) for k,p in enumerate(C['parts']) for w in p['t'].split() if n(w)]
    W=[n(w[0]) for w in R['w'] if n(w[0])]; G=[n(w[0]) for w in R['g'] if n(w[0])]; s=[a for a,_ in S]
    print('\n###',i); 
    for nm,H in (('W',W),('G',G)):
        for op,a,b,c,d in difflib.SequenceMatcher(None,s,H,autojunk=False).get_opcodes():
            if op!='equal' and not (a>=len(s)): print(f"  {nm} {op}: суб «{' '.join(s[max(0,a-2):a])} [{' '.join(s[a:b])}] {' '.join(s[b:b+2])}» звук «{' '.join(H[c:d])}»")

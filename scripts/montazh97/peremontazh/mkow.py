# точное время слов из готового ролика -> spec 'ow' [слово, начало, конец] от начала тела. python3 mkow.py N…
import json,re,sys
F='/home/claude/montazh/scripts/montazh97/peremontazh/spec.json'
def ow(n):
    r=json.load(open(f'/home/claude/w/got/pics/r_f_{n}.json')); t=json.load(open(f'/home/claude/w/got/pics/t_{n}.json')); a,b=t['body_start'],t['end_start']
    G=[[x[0],x[1]] for x in r['g'] if a-.12<=x[1]<b-.05]; NUM=re.compile(r'^(сто|дв|три|четыр|пят|шест|сем[иь]?|вос|девя|деся|один|перв|втор|тысяч|сорок)')
    for w,s,e,_ in r['w']:
        if not re.match(r'^\D{0,2}\d',w) or not a<=s<b: continue
        I=[i for i,g in enumerate(G) if s-.35<=g[1]<=e+.05 and NUM.match(g[0]) and g[0]!='семей']
        if I: k=I[0]; G=[g for i,g in enumerate(G) if i not in I]; G.insert(k,[re.sub(r'\D','',w),r and min(x for x in [q[1] for q in r['g'] if s-.35<=q[1]<=e+.05 and NUM.match(q[0])])])
    o=[]
    for i,(w,s) in enumerate(G):
        e=min(G[i+1][1] if i+1<len(G) else b-.05, s+.09*len(w)+.25); o.append([w,round(max(0,s-a),2),round(e-a,2)])
    return o
def owh(n):  # слова хука, время от начала ролика
    r=json.load(open(f'/home/claude/w/got/pics/r_f_{n}.json')); a=json.load(open(f'/home/claude/w/got/pics/t_{n}.json'))['body_start']
    return [[x[0],round(x[1],2)] for x in r['g'] if x[1]<a-.12]
if __name__=='__main__':
    S=json.load(open(F))
    for n in sys.argv[1:]: S[n]['ow']=ow(n); S[n]['owh']=owh(n); print(n,len(S[n]['ow']))
    json.dump(S,open(F,'w'),ensure_ascii=False,indent=1)

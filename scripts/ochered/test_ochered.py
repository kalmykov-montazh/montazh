# проверка живого списка: ни одна команда не теряет ролик, в дне не больше 6, крайние сроки держатся
import subprocess,json,os,shutil,sys,random,datetime as D
Z=os.path.dirname(os.path.abspath(__file__)); T='/tmp/och_test.json'; os.environ.update(OCH=T,SEGODNYA='2026-12-28',CHAS='21')
def go(*a): r=subprocess.run([sys.executable,Z+'/ochered.py',*a],capture_output=True,text=True); return r.returncode,(r.stdout+r.stderr).strip()
L=lambda:json.load(open(T))
def norma(n,chto):
    S=L(); assert len(S)==n,(chto,'роликов',len(S),'ждали',n); assert len({r['papka'] for r in S})==n
    d={}
    for r in S: d.setdefault(r['data'],[]).append(r['okno']); assert r['data'],(chto,'без даты',r); assert not r.get('srok') or r['data']<=r['srok'],(chto,'срок',r)
    for x,o in d.items(): assert len(o)==len(set(o))<=6 and all(1<=q<=6 for q in o),(chto,x,o)
def rovno():
    os.path.exists(T+'.stoit') and os.remove(T+'.stoit')   # свой набор, чтобы тест не зависел от дня: 40 дней по 5 роликов
    sem=['внж','аренда','покуп','отель','деньги','авто','штраф','здор','биз','жизнь']; S=[]
    for k in range(40):
        for j,w in enumerate((1,2,3,5,6)): S.append(dict(papka=f'Т/{k}-{j}',sem=sem[(k+j*2)%10],data=(D.date(2027,1,1)+D.timedelta(k)).isoformat(),okno=w))
    json.dump(S,open(T,'w')); return len(S)
n=rovno(); c,t=go('vstavit','Т/новость А','04.01','сем=новость'); assert c==0 and 'никого не двигали' in t,t; n+=1; norma(n,'свободное окно')
c,t=go('vstavit','Т/новость Б','04.01','сем=закон'); assert c==0 and 'переехал' in t,t; n+=1; norma(n,'вытеснение'); assert [r for r in L() if r['papka']=='Т/новость Б'][0]['data']=='2027-01-04'
c,t=go('vstavit','Т/гибко','04.01','до=07.01','сем=погода'); assert c==0 and 'никого не двигали' in t,t; n+=1; norma(n,'радиус дней')
c,t=go('vstavit','Т/срочно','30.12','сем=новость'); assert c==1 and 'СТОП' in t,t; norma(n,'ближние 3 дня не трогаем')
c,t=go('vernut','Т/снятый из соцсетей','сем=внж'); assert c==0,t; n+=1; norma(n,'вернули снятый')
random.seed(5)
for i in range(60):
    x=D.date(2027,1,1)+D.timedelta(random.randint(0,30)); c,t=go('vstavit',f'Т/шум {i}',f'{x:%d.%m}','сем='+random.choice(['внж','аренда','новость','закон'])); n+=c==0; norma(n,f'шум {i}: {t}')
S=L(); G=[r['papka'] for r in S if r['papka']!='Т/5-0']+['Т/забыли дать дату']; open('/tmp/och_g.txt','w').write('\n'.join(G)); c,t=go('sverka','/tmp/och_g.txt'); assert c==1 and 'БЕЗ ДАТЫ: Т/забыли' in t and 'ПРОПАЛ' in t and 'Т/5-0' in t,t
n=rovno(); os.environ['SEGODNYA']='2027-01-04'; S=L(); vse=[r['papka'] for r in S]; ush={r['papka'] for r in S if r['data']<='2027-01-07' and r['papka']!='Т/2-0'}
open('/tmp/och_g.txt','w').write('\n'.join(p for p in vse if p not in ush)); c,t=go('sverka','/tmp/och_g.txt'); assert c==0 and 'НЕ ВЫШЕЛ' in t,t; assert [r for r in L() if r['papka']=='Т/2-0'][0]['data']>'2027-01-07'; norma(n-len(ush),'не вышел вовремя')
n=rovno(); os.environ.update(SEGODNYA='2026-12-28',CHAS='21'); S=L(); u=[r['papka'] for r in S if r['data']=='2027-01-01']   # раскладка поставила сегодня+4
open('/tmp/och_g.txt','w').write('\n'.join(r['papka'] for r in S if r['papka'] not in u)); open('/tmp/och_n.txt','w').close(); open('/tmp/och_k.txt','w').write('\n'.join(f'{353+i} '+p.split('/')[1]+'/' for i,p in enumerate(u)))
c,t=go('sverka','/tmp/och_g.txt','/tmp/och_n.txt','/tmp/och_k.txt'); assert c==0 and 'занято по 01.01' in t,t; norma(n-len(u),'раскладка на 4 дня')
os.environ.update(SEGODNYA='2026-12-29',CHAS='10'); c,t=go('vstavit','Т/на занятый день','01.01','сем=новость'); assert c==1 and 'СТОП' in t,t; norma(n-len(u),'занятый день не трогаем')
S=json.load(open(Z+'/ochered.json')); assert len(S)==len({r['papka'] for r in S}); print('живой список: проверки пройдены, роликов в списке',len(S))

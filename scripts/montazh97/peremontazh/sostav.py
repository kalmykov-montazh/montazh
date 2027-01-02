# sostav.py N — ПРОВЕРКА СОСТАВА: ничего из утверждённого формата не потерялось (Евгений 22.12.2026 20:14).
# Нет кадрирования, полной концовки, плашки, обложки или субтитров — ролик в «Перемонтаж готовые» не попадает.
# Новое в формате добавили — дописать пункт сюда же. Убирать пункт можно только по слову Евгения.
import sys,os,json,re,subprocess
n=sys.argv[1]; v=sys.argv[2] if len(sys.argv)>2 else f'/home/claude/p3/v{n}'; L=open(f'{v}/log.txt').read(); bad=[]; vni=[]
spec={}
for p in('/home/claude/spec.json',os.path.join(os.path.dirname(os.path.abspath(__file__)),'spec.json')):
    if os.path.exists(p): spec=json.load(open(p)).get(n,{}); break
m=re.findall(r'кадрирование: волн (\d+)',L)
if not(m and int(m[-1])>=1) and 'ОКОШКО на' not in L and spec.get('kadr',1): bad.append('нет КАДРИРОВАНИЯ')
if (spec.get('nohook') and spec.get('zag',1)) and 'заголовок в начале' not in L: bad.append('нет ЗАГОЛОВКА в начале')
if 'плашка y' not in L: bad.append('нет рекламной ПЛАШКИ')
if 'концовка плашка' not in L: bad.append('нет КОНЦОВКИ с плашкой')
if not re.search(r'^ok ',L,re.M): bad.append('монтаж не дошёл до конца')
if not(os.path.exists(f'{v}/words_final.json') and len(json.load(open(f'{v}/words_final.json')))>20): bad.append('нет СУБТИТРОВ')
k=L[L.rfind('| конц'):].split('\n')[0] if '| конц' in L else ''   # что сказано в записи концовки
if 'профил' in k.lower():
    z=L[L.rfind('последнее:'):].split('\n')[0] if 'последнее:' in L else ''
    # маленькая распознавалка иногда слышит «прошли» вместо «профиля»
    if not re.search(r'профил|шапк\w* пр\w+',z.lower()): bad.append('концовка срезана: в записи «в шапке профиля» есть, в ролике нет')
if spec.get('end_raw') and spec.get('end_face',1) and 'концовка: лицо в кадре, плашка' not in L: bad.append('в концовке НЕТ ЛИЦА, а запись есть')
if not(spec.get('end_raw') and spec.get('end_face',1)) and 'концовка: крупная плашка' not in L: bad.append('голосовая концовка без КРУПНОЙ плашки')
if 'шум: тело почищено DeepFilterNet' not in L or 'ПОЧИСТИТЬ НЕ ВЫШЛО' in L: bad.append('звук НЕ ПОЧИЩЕН от шума')
if 'слова: вырезанных мест без причины' not in L: bad.append('не проверено, ЧТО ВЫРЕЗАНО ИЗ РЕЧИ (slova_syrye.py не отработал)')   # 23.12.2026 15:26: для склеек тоже
for z_ in re.findall(r'^ВЫРЕЗАНО (.+)$',L,re.M): bad.append('СРЕЗАНЫ СЛОВА '+z_+' (вернуть; в поле mozhno — только если Евгений сам согласился вырезать)')   # Евгений 23.12.2026
if 'НЕ УБРАНЫ' in L or 'вдохи: тело' not in L: bad.append('ВДОХИ не убраны (git pull, в /home/claude/p3 скопировать свежие shumodav.py и fromraw.py, рядом job.py, all.py, mk.sh)')   # Евгений 23.12.2026
if L.count('во весь кадр:')>1: bad.append('скринов во весь кадр больше одного, остальные ставить над головой')
# СМЫСЛ (Евгений 23.12.2026 03:48): текст прочитан целиком Claude и вторым читателем, отметка в scripts/smysl/otmetki
for p in('/home/claude/repo/scripts/smysl',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../smysl')):
    if os.path.exists(p+'/smysl.py'): sys.path.insert(0,p); import smysl; q=smysl.proverit(n,d=spec); bad+=[q] if q else []; break
else: bad.append('СМЫСЛ НЕ ПРОЧИТАН: нет scripts/smysl, сделать git pull')
f=f'{v}/final.mp4'
if os.path.exists(f):
    import cv2,numpy as np
    c=cv2.VideoCapture(f); fps=c.get(5) or 30; N=int(c.get(7)); w,h=int(c.get(3)),int(c.get(4))
    if (w,h)!=(1080,1920): bad.append(f'размер {w}x{h}')
    _,a=c.read(); c.set(1,int(fps*.6)); _,b=c.read()
    if a is None or b is None or np.abs(cv2.resize(a,(90,160)).astype(int)-cv2.resize(b,(90,160))).mean()<8: bad.append('нет ОБЛОЖКИ первыми кадрами')
    mb=os.path.getsize(f)*8/1e6/max(1,N/fps)
    if mb<3: vni.append(f'слабое качество {mb:.1f} Мбит/с')
    try:  # ЦВЕТ ЛИЦА (02.01.2027): у 13 роликов лицо вышло белым, у 6 красным, потому что поле cc стояло наоборот
        sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../p3') if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../p3/cvet.py')) else '/home/claude/repo/scripts/montazh97/p3'); import cvet
        k_=cvet.zamer(f); o_=cvet.otvet(k_); print('цвет лица готового:',o_,None if k_ is None else [round(float(x),1) for x in k_])
        if o_=='БЛЕДНОЕ' and spec.get('cc'): bad.append('лицо БЕЛОЕ: убрать поле cc')
        elif o_ in('БЛЕДНОЕ','КРАСНОЕ','ТЁМНОЕ'): (bad if spec.get('cvet') else vni).append(f'лицо {o_}: посмотреть кадры, красное лечит поле cvet, белое — убрать cc')
    except Exception as e_: vni.append(f'цвет лица не измерен: {e_}')
else: bad.append('нет final.mp4')
print('СОСТАВ',n,'ОК' if not bad else 'НЕ СДАВАТЬ: '+'; '.join(bad),'| внимание: '+'; '.join(vni) if vni else '')
sys.exit(1 if bad else 0)

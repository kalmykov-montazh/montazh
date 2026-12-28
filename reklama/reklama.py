#!/usr/bin/env python3
# ОДИН СПИСОК РЕКЛАМЫ НА ВСЁ (решение Евгения 22.12.2026: «чтобы в один щелчок добавилось во все круги, и так же снялось»)
#   python3 reklama/reklama.py spisok                     что работает, что на паузе, что снято
#   python3 reklama/reklama.py dobavit reklama/novye/<ключ>.json    новая услуга сразу во все круги (образец — reklama/obrazec.json)
#   python3 reklama/reklama.py snyat <ключ> "почему" [--na <ключ замены>]   убрать отовсюду; старые ссылки в постах ведут на замену или в каталог
#   python3 reklama/reklama.py pauza <ключ> "почему"      убрать из кругов, ссылка, бот и карточка на сайте остаются
#   python3 reklama/reklama.py tolko-sait <ключ> "почему" из всей рекламы убрать, на сайте и в статьях оставить (28.12.2026)
#   python3 reklama/reklama.py tolko-tema <ключи> "почему" из общих кругов убрать, под постами на свою тему оставить (28.12.2026)
#   python3 reklama/reklama.py mesta <круг> ключ=сколько,…  сколько раз услуга стоит в круге (tg, threads_obshiy, threads_dengi, fb_yt)
#   python3 reklama/reklama.py vernut <ключ>              вернуть после паузы или снятия на те же места
#   python3 reklama/reklama.py proverka                   всё ли сходится, доли кругов
#   python3 reklama/reklama.py fbyt                       карта тем и круг для файла проекта (Facebook и YouTube)
# Правит сами списки: sait/_kg/ads.js (каналы Telegram), robot/blotato.py (Threads), robot/textposts.py (посты Facebook),
# sait/functions/go/[key].js (ссылки), sait/_kg/botplus.js (бот), sait/_kg/specialisty.json (карточка), reklama/fb_yt.json (рилсы FB и шортсы YT),
# scripts/plashki_muse/snyato.json (плашки в роликах). После — reklama/README.md, раздел «Выложить»
import json, re, subprocess, sys, datetime
from pathlib import Path

K = Path(__file__).resolve().parent.parent
ADS, BLO, TXT = K/'sait/_kg/ads.js', K/'robot/blotato.py', K/'robot/textposts.py'
GO, BOT, SPEC = K/'sait/functions/go/[key].js', K/'sait/_kg/botplus.js', K/'sait/_kg/specialisty.json'
FBYT, REG, PLA = K/'reklama/fb_yt.json', K/'reklama/uslugi.json', K/'scripts/plashki_muse/snyato.json'
SPIS = K/'scripts/plashki_muse/spisok.json'
KRUGI = {'tg': (ADS, 'const ROTA_KEYS = ['), 'threads_obshiy': (BLO, '_TH_RING = ['), 'threads_dengi': (BLO, '_TH_MONEY = [')}
KARTA_ID = {'legalizaciya': 'perevod'}          # ключ рекламы → id карточки на сайте, если они разные
VID = {'poezdka': 'поездки и VPN', 'yurist': 'юристы', 'partner': 'партнёры', 'magazin': 'магазины', 'svoe': 'своё', 'kanal': 'каналы'}
RAZ = {'poezdka': 3, 'yurist': 2, 'partner': 3, 'magazin': 1, 'svoe': 1, 'kanal': 1}   # сколько раз в круге каналов (200 мест)

SAIT = 'только сайт'
GDE = {'sait': 'только каталог на сайте', 'statyi': 'сайт и статьи', 'reklama': 'сайт, статьи и круг рекламы: Telegram, Threads, посты, комментарии', 'roliki': 'всё это и ещё ролики: плашка, концовка'}
F = {}                                           # тексты файлов; пишем всё разом в конце, если проверка прошла
def rd(p):
    if p not in F: F[p] = p.read_text(encoding='utf-8')
    return F[p]
def js(p): return json.loads(rd(p))
def wj(p, d): F[p] = json.dumps(d, ensure_ascii=False, indent=1) + '\n'
def stop(t): sys.exit('СТОП: ' + t)
def segodnya(): return datetime.date.today().strftime('%d.%m.%Y')

# ——— круги ———
def krug(imya):
    p, nach = KRUGI[imya]; s = rd(p); a = s.index(nach) + len(nach); b = s.index(']', a)
    return re.findall(r'''['"]([\w-]+)['"]''', s[a:b])
def krug_pisat(imya, l):
    p, nach = KRUGI[imya]; s = rd(p); a = s.index(nach) + len(nach); b = s.index(']', a)
    if p == ADS: t = '\n' + ''.join('  ' + ', '.join(f"'{k}'" for k in l[i:i+10]) + ',\n' for i in range(0, len(l), 10))
    else: t = ', '.join(f'"{k}"' for k in l)
    F[p] = s[:a] + t + s[b:]
def vse_krugi():
    d = {i: krug(i) for i in KRUGI}; d['fb_yt'] = js(FBYT)['krug']; return d
def raznesti(l):
    """одна услуга не стоит дважды подряд: вторую меняем местами со следующей другой"""
    l = list(l)
    for n in range(len(l)):
        if len(set(l)) > 2 and l[n] == l[n-1]:
            for m in range(1, len(l)):
                j = (n + m) % len(l)
                if l[j] != l[n] and l[j-1] != l[n] and l[(j+1) % len(l)] != l[n] and l[j] != l[(n+1) % len(l)]:
                    l[n], l[j] = l[j], l[n]; break
    return l
def zapisat_krug(i, l):
    l = raznesti(l)
    if i == 'fb_yt': d = js(FBYT); d['krug'] = l; wj(FBYT, d)
    else: krug_pisat(i, l)
def vstavit(l, k, raz):
    """равномерно по кругу, не рядом с самим собой"""
    l = list(l); n = len(l)
    for j in range(raz):
        m = min(len(l), int((j + .5) * n / raz) + j)
        while m < len(l) and k in l[max(0, m-1):m+1]: m += 1
        l.insert(m, k)
    return l

# ——— строки с услугой: закрываем пометкой, чтобы вернуть как было ———
def stroki(p, k):
    """номера строк, где услуга стоит темой, кнопкой бота или надписью темы"""
    L = rd(p).split('\n'); out = []; q = re.escape(k)
    if p == ADS:
        out = [i for i, l in enumerate(L) if re.search(rf"/[a-z]*, '{q}'(,|\])", l) and l.strip().startswith('[/')]
    elif p == BLO:
        a = next(i for i, l in enumerate(L) if l.startswith('_TH_TOPIC')); b = next(i for i in range(a, len(L)) if L[i].startswith(']'))
        out = [i for i in range(a+1, b) if re.search(rf"', '{q}'\)", L[i]) and not L[i].strip().startswith('#')]
    elif p == TXT:
        a = next(i for i, l in enumerate(L) if l.startswith('TOPIC_SVC = [')); b = next(i for i in range(a, len(L)) if L[i].startswith(']'))
        for i in range(a+1, b):
            if re.search(rf"', '{q}',", L[i]) and not L[i].strip().startswith('#'): out += [i, i+1]
    elif p == BOT:
        out = [i for i, l in enumerate(L) if re.match(rf"  '?{q}'?:\s*\{{ text:", l)]
    return out
def zakryt(p, k):
    L = rd(p).split('\n'); zn = '//' if p.suffix == '.js' else '#'
    for i in stroki(p, k): L[i] = f'{zn} СНЯТО:{k} ' + L[i]
    F[p] = '\n'.join(L)
def otkryt(p, k): F[p] = re.sub(rf'^(//|#) СНЯТО:{re.escape(k)} ', '', rd(p), flags=re.M)

# ——— ссылки ———
def zamena(k, na=None, ubrat=False):
    s = rd(GO); s = re.sub(rf"^  '{re.escape(k)}': '[^']*', // снято.*\n", '', s, flags=re.M)
    if not ubrat: s = s.replace('const SNYATO = {\n', f"const SNYATO = {{\n  '{k}': '{na or ''}', // снято {segodnya()}\n", 1)
    F[GO] = s
def ssylka_est(k): return bool(re.search(rf"(^|[\s{{])'?{re.escape(k)}'?:", rd(GO), re.M)) or k in ('oteli', 'falyas', 'sroki', 'bilety')

def karta_sait(k, ubrat):
    d = js(SPEC); i = KARTA_ID.get(k, k); a, b = ('karty', '_snyatye') if ubrat else ('_snyatye', 'karty')
    l = [c for c in d.get(a, []) if c['id'] == i]
    if not l: return False
    c = l[0]
    if ubrat: c['_mesto'] = d[a].index(c)
    d[a].remove(c); d.setdefault(b, [])
    if ubrat: d[b].append(c)
    else: d[b].insert(c.pop('_mesto', len(d[b])), c)
    if not d['_snyatye']: del d['_snyatye']
    wj(SPEC, d); return True

def ubrat(k, pochemu, pauza, na, st='пауза'):
    R = js(REG); u = R['uslugi'].get(k) or stop(f'ключа «{k}» нет в списке, смотри spisok')
    if u['status'] == 'снято' or (pauza and u['status'] == st): stop(f'«{k}» уже: {u["status"]}')
    if na and (na not in R['uslugi'] or R['uslugi'][na]['status'] != 'работает'): stop(f'замены «{na}» нет среди работающих')
    if u['status'] == 'работает':
        u['mesta'] = {}
        for i, l in vse_krugi().items():
            m = [n for n, x in enumerate(l) if x == k]
            if m: u['mesta'][i] = m; zapisat_krug(i, [x for x in l if x != k])
        for p in (ADS, BLO, TXT): zakryt(p, k)
        d = js(FBYT)
        for r in d['karta']:
            if r['klyuch'] == k: r['snyato'] = True
        wj(FBYT, d); wj(PLA, sorted(set(js(PLA)) | set(u.get('plashki', []))))
    if not pauza: zakryt(BOT, k); zamena(k, na); u['kartochka_snyata'] = karta_sait(k, True)
    u.update(status=st if pauza else 'снято', data=segodnya(), pochemu=pochemu); wj(REG, R)

def tolko_tema(k, pochemu):
    R = js(REG); u = R['uslugi'].get(k) or stop(f'ключа «{k}» нет в списке')
    if u['status'] != 'работает': stop(f'«{k}»: {u["status"]}')
    for i, l in vse_krugi().items():
        if k in l: zapisat_krug(i, [x for x in l if x != k])
    u['tolko_po_teme'] = f'{segodnya()}: {pochemu}'; wj(REG, R)

def mesta(i, k, n):
    u = js(REG)['uslugi'].get(k) or stop(f'ключа «{k}» нет в списке')
    if u['status'] != 'работает' or u.get('tolko_po_teme'): stop(f'«{k}» в общий круг не ставим')
    zapisat_krug(i, vstavit([x for x in vse_krugi()[i] if x != k], k, int(n)))

def vernut(k):
    R = js(REG); u = R['uslugi'].get(k) or stop(f'ключа «{k}» нет в списке')
    if u['status'] == 'работает': stop(f'«{k}» и так работает')
    if u['status'] == 'снято':
        otkryt(BOT, k); zamena(k, ubrat=True)
        if u.pop('kartochka_snyata', None): karta_sait(k, False)
    for i, m in u.pop('mesta', {}).items():
        l = vse_krugi()[i]
        for n in m: l.insert(min(n, len(l)), k)
        zapisat_krug(i, l)
    for p in (ADS, BLO, TXT): otkryt(p, k)
    d = js(FBYT)
    for r in d['karta']:
        if r['klyuch'] == k: r.pop('snyato', None)
    wj(FBYT, d); wj(PLA, sorted(set(js(PLA)) - set(u.get('plashki', []))))
    u.update(status='работает', data=segodnya()); u.pop('pochemu', None); wj(REG, R)

def dobavit(f):
    n = json.loads(Path(f).read_text(encoding='utf-8')); k = n.get('klyuch', ''); R = js(REG)
    if not re.fullmatch(r'[a-z0-9-]{2,30}', k): stop('ключ — латиница, цифры, дефис')
    # 28.12.2026, правило Евгения: где ставим нового партнёра, решаем вместе ДО добавления
    if n.get('gde') not in GDE: stop('поле gde: где ставим — ' + '; '.join(f'{a} ({b})' for a, b in GDE.items()) + '. Решает Евгений: сначала предложить ему вариант со своим мнением')
    if not n.get('resheno'): stop('поле resheno: когда и какими словами Евгений решил, где ставить')
    if k in R['uslugi']: stop(f'«{k}» уже есть ({R["uslugi"][k]["status"]}); снятую услугу возвращает vernut')
    tolko = n['gde'] in ('sait', 'statyi')
    for p in ('nazvanie', 'ssylka', 'vid') if tolko else ('nazvanie', 'ssylka', 'vid', 'tg', 'threads', 'facebook', 'fbyt_temy', 'fbyt_nachalo'):
        if not n.get(p): stop(f'не заполнено поле «{p}»')
    if n['vid'] not in VID: stop('vid: ' + ', '.join(VID))
    if not tolko and '{u}' not in n['facebook']: stop('в поле facebook нужно место ссылки {u}')
    if not n['ssylka'].startswith('https://'): stop('ссылка должна начинаться с https://')
    kor = n.get('tg_korotko') or n.get('tg', '')
    if len(kor) > 46: stop(f'tg_korotko {len(kor)} знаков, нужно до 46')
    q = lambda t: "'" + t.replace('\\', '\\\\').replace("'", "\\'") + "'"
    c = f'// {segodnya()} reklama.py'
    if not ssylka_est(k):
        F[GO] = rd(GO).replace('const SERVICES = {\n', f"const SERVICES = {{\n  '{k}': {q(n['ssylka'])}, {c}\n", 1)
    if tolko:   # в рекламу не идёт: ни каналы, ни Threads, ни посты, ни комментарии, ни ролики
        R['uslugi'][k] = {'nazvanie': n['nazvanie'], 'vid': n['vid'], 'status': SAIT, 'data': segodnya(), 'plashki': [], 'pochemu': n['resheno'], 'gde': n['gde']}; wj(REG, R); return
    F[ADS] = rd(ADS).replace('const A = {\n', f"const A = {{\n  '{k}': {q(n['tg'])}, {c}\n", 1).replace('const SHORT = {\n', f"const SHORT = {{\n  '{k}': {q(kor)},\n", 1)
    F[BLO] = rd(BLO).replace('_TH_LBL = {\n', '_TH_LBL = {\n ' + json.dumps(k) + ': ' + json.dumps(n['threads'], ensure_ascii=False) + ',\n', 1)
    t = n.get('temy')
    if t:
        try: re.compile(t)
        except re.error as e: stop(f'temy: {e}')
        if '/' in t: stop('в temy нельзя «/»')
        for x in ('TOPIC_NEWS', 'TOPIC_ECON'): F[ADS] = rd(ADS).replace(f'export const {x} = [\n', f"export const {x} = [\n  [/{t}/, '{k}'], {c}\n", 1)
        F[BLO] = rd(BLO).replace('_TH_TOPIC = [\n', f"_TH_TOPIC = [\n    ({t!r}, '{k}'),\n", 1)
        F[TXT] = rd(TXT).replace('TOPIC_SVC = [\n', f"TOPIC_SVC = [\n    ({t!r}, '{k}',\n     {n['facebook']!r}),\n", 1)
    for i in KRUGI: zapisat_krug(i, vstavit(krug(i), k, n.get('raz', RAZ[n['vid']]) if i == 'tg' else 1))
    d = js(FBYT); d['krug'] = vstavit(d['krug'], k, 1) if not n.get('fbyt_tolko_po_teme') else d['krug']
    d['karta'].insert(0, {'temy': n['fbyt_temy'], 'klyuch': k, 'nachalo': n['fbyt_nachalo']}); wj(FBYT, d)
    R['uslugi'][k] = {'nazvanie': n['nazvanie'], 'vid': n['vid'], 'status': 'работает', 'data': segodnya(), 'plashki': n.get('plashki', []), 'gde': n['gde'], 'resheno': n['resheno']}
    if n['gde'] == 'roliki' and not n.get('plashki'): R['uslugi'][k]['zhdyot_plashku'] = True
    wj(REG, R)

# ——— проверка ———
def oshibki():
    R = js(REG)['uslugi']; kr = vse_krugi(); bad = []
    A = set(re.findall(r"^  '?([\w-]+)'?: ", rd(ADS).split('const A = {')[1].split('\n};')[0], re.M))
    LBL = set(re.findall(r'^\s*"([\w-]+)": ', rd(BLO).split('_TH_LBL = {')[1].split('\n}')[0], re.M))
    for i, l in kr.items():
        for k in sorted(set(l)):
            u = R.get(k)
            if not u: bad.append(f'{k}: стоит в круге «{i}», а в общем списке нет')
            elif u['status'] != 'работает': bad.append(f'{k}: {u["status"]}, а стоит в круге «{i}»')
            if i == 'tg' and k not in A: bad.append(f'{k}: нет надписи для каналов')
            if i.startswith('threads') and k not in LBL: bad.append(f'{k}: нет надписи для Threads')
            if u and u['vid'] != 'kanal' and k != 'poezdki' and not ssylka_est(k): bad.append(f'{k}: нет ссылки /go/')
        if any(a == b for a, b in zip(l, l[1:] + l[:1])): bad.append(f'круг «{i}»: одна услуга дважды подряд')
    for k, u in R.items():
        if u.get('tolko_po_teme') and any(k in l for l in kr.values()): bad.append(f'{k}: только по теме, а стоит в общем круге')
        if u['status'] != 'работает':
            for p in (ADS, BLO, TXT):
                if stroki(p, k): bad.append(f'{k}: {u["status"]}, а тема открыта в {p.name}')
            if any(r['klyuch'] == k and not r.get('snyato') for r in js(FBYT)['karta']): bad.append(f'{k}: {u["status"]}, а стоит в карте FB и YT')
        if u['status'] == 'снято' and stroki(BOT, k): bad.append(f'{k}: снято, а кнопка в боте есть')
    return bad
def doli():
    R = js(REG)['uslugi']
    for i, l in vse_krugi().items():
        c = {}
        for k in l: v = R.get(k, {}).get('vid', '?'); c[v] = c.get(v, 0) + 1
        print(f'  {i} ({len(l)} мест): ' + ', '.join(f'{VID.get(v, v)} {round(100*n/len(l))}%' for v, n in sorted(c.items(), key=lambda x: -x[1])))
        if c.get('yurist', 0) > .35*len(l): print('   ВНИМАНИЕ: юристов больше 35%')
        if c.get('poezdka', 0) < .38*len(l): print('   ВНИМАНИЕ: поездок меньше 38%, договорённость — около половины')
def fbyt():
    d = js(FBYT); R = js(REG)['uslugi']; l = d['krug']; c = {}
    for k in l: v = R[k]['vid']; c[v] = c.get(v, 0) + 1
    t = ['## Карта «тема → ключ»', 'Адрес: kalmykovgroup.com/go/<ключ>. Метка в конце: Facebook ?src=fb, YouTube ?src=yt', '',
         '| Тема | Ключ | С чего начать (каждый раз своими словами) |', '|---|---|---|']
    t += [f"| {r['temy']} | {r['klyuch']} | {r['nachalo']} |" for r in d['karta'] if not r.get('snyato')]
    im = {'ekonomika': 'канал экономики', 'novosti': 'канал новостей'}
    t += ['', f'## Полный круг, если темы нет ({len(l)} мест)', ' · '.join(f'{n} {im.get(k, k)}' for n, k in enumerate(l, 1)) + ' · снова 1', '',
          f"Мест в круге: " + ', '.join(f'{VID[v]} {n}' for v, n in sorted(c.items(), key=lambda x: -x[1]))]
    off = [f"{u['nazvanie']} ({k})" for k, u in R.items() if u['status'] in ('пауза', 'снято')]
    sa = [f"{u['nazvanie']} ({k})" for k, u in R.items() if u['status'] == SAIT]
    t += ['', '## Только сайт и статьи, в рекламу и ролики не ставить', '; '.join(sa) or 'нет']
    t += ['', '## Снято и на паузе, не ставить нигде', '; '.join(off) or 'нет']
    return '\n'.join(t)

def sohranit():
    bad = oshibki()
    if bad: stop('ничего не записал:\n  ' + '\n  '.join(bad))
    staroe = {p: p.read_text(encoding='utf-8') for p in F}
    izm = [p for p in F if staroe[p] != F[p]]
    for p in izm: p.write_text(F[p], encoding='utf-8')
    try:
        for p in izm:
            if p.suffix == '.py': compile(F[p], str(p), 'exec')
            if p.suffix == '.js':
                r = subprocess.run(['node', '--input-type=module', '--check'], input=F[p], text=True, capture_output=True)
                if r.returncode: raise SyntaxError(p.name + ': ' + r.stderr[:400])
    except SyntaxError as e:
        for p in izm: p.write_text(staroe[p], encoding='utf-8')
        stop(f'ошибка синтаксиса, всё вернул как было: {e}')
    print('изменено:', ', '.join(str(p.relative_to(K)) for p in izm)); doli()

def main():
    a = sys.argv[1:] or ['spisok']; c = a[0]
    na = a[a.index('--na')+1] if '--na' in a else None
    if c == 'spisok':
        for st in ('работает', SAIT, 'пауза', 'снято'):
            print('\n' + st.upper())
            for k, u in js(REG)['uslugi'].items():
                if u['status'] == st: print(f"  {k:18} {u['nazvanie']}" + (f" — {u['data']}: {u.get('pochemu', '')}" if st != 'работает' else ''))
    elif c == 'proverka':
        b = oshibki(); print('\n'.join(b) if b else 'всё сходится'); doli()
        z = [k for k, u in js(REG)['uslugi'].items() if u.get('zhdyot_plashku') and u['status'] == 'работает']
        if z: print('  ждут плашку Muse для роликов:', ', '.join(z))
        sys.exit(1 if b else 0)
    elif c == 'fbyt': print(fbyt())
    elif c == 'dobavit': dobavit(a[1]); sohranit()
    elif c in ('snyat', 'pauza'): ubrat(a[1], a[2] if len(a) > 2 and not a[2].startswith('--') else '', c == 'pauza', na); sohranit()
    elif c == 'tolko-sait':   # можно несколько ключей через запятую
        for k in a[1].split(','): ubrat(k, a[2], True, None, SAIT)
        sohranit()
    elif c == 'tolko-tema':   # из общих кругов убрать, под постами на свою тему оставить
        for k in a[1].split(','): tolko_tema(k, a[2])
        sohranit()
    elif c == 'mesta':        # mesta tg avto=12,bilety=11 — сколько раз услуга стоит в круге
        for x in a[2].split(','): mesta(a[1], *x.split('='))
        sohranit()
    elif c == 'vernut': vernut(a[1]); sohranit()
    else: stop('команды: spisok, dobavit, snyat, pauza, tolko-sait, tolko-tema, mesta, vernut, proverka, fbyt')
if __name__ == '__main__': main()

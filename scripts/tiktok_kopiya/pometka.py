# pometka.py папка код_sdelat — пишет тикток.json: какие пометки ставить и что отправлять. Код 3 — решает Евгений, 4 — замена легла неточно
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pravila as P
O, kod = sys.argv[1], int(sys.argv[2]); j = json.load(open(O + '/skan.json')); r = ' '.join(w[2] for w in j['rech'])
it = json.load(open(O + '/tt.mp4.json')) if os.path.exists(O + '/tt.mp4.json') else {'stalo': [s['imya'] for s in j['plashki'] if s['n'] >= 120], 'zamena': False}
import re; prizyv = bool(re.search(r'моем сайте|моём сайте|шапке профил|промокод', r, re.I))
z = {**P.pometki(it['stalo'], prizyv), 'video': bool(it['zamena'] and kod == 0), 'ne_stavit': kod != 0, 'pochemu': {0: '', 3: 'весь ролик про партнёра, которого нельзя в TikTok, решает Евгений'}.get(kod, 'копия не собралась'), 'plashki': it['stalo']}
json.dump(z, open(O + '/тикток.json', 'w'), ensure_ascii=False, indent=1); print('пометки', z)

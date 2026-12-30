# zam_tt.py 347 348 … — у роликов, которые УЖЕ стоят в Blotato: пост TikTok получает пометки из «тикток.json» и копию «тикток.mp4». Время, текст и другие сети не трогаем.
# Запуск: bash scripts/tiktok_kopiya/zam_tt.sh 347 348 …
import sys, os, re, copy
src = open('z0.py', encoding='utf-8').read(); exec(src[:src.index("def odin(n)")])
def odin(n):
    d = [x for x in D if x.startswith(n + ' ')]
    if len(d) != 1: return print(n, 'НЕ СДЕЛАНО: папка', d)
    d = d[0]; t = R('cat', Q + d + '/тикток.json').stdout
    if not t.strip(): return print(n, 'НЕ СДЕЛАНО: нет тикток.json')
    z = json.loads(t); ps = per(R('cat', Q + d + '/упаковка.txt').stdout); S = spisok()
    P = [(i, it) for i, it in S.items() if it['draft']['target']['targetType'] == 'tiktok' and per(it['draft']['content'].get('text')) == ps]
    if len(P) != 1: return print(n, 'НЕ СДЕЛАНО: постов TikTok', len(P), d)
    i, it = P[0]; q = copy.deepcopy(it['draft']); q['target'].update(isYourBrand=bool(z['brend']), isBrandedContent=bool(z['partner']), isAiGenerated=bool(z['ii']))
    if z.get('ne_stavit'): print(n, 'РЕШАЕТ ЕВГЕНИЙ, файл прежний:', z.get('pochemu'))
    if z.get('video'):
        f = f'/tmp/{n}t.mp4'; assert R('copyto', Q + d + '/тикток.mp4', f).returncode == 0; assert R('copyto', Q + d + '/обложка.jpg', f'/tmp/{n}t.jpg').returncode == 0; q['content']['mediaUrls'] = [up(pauza(f, f'/tmp/{n}t.jpg'))]; os.remove(f)
    api('PATCH', '/schedules/' + i, {'patch': {'draft': q}}); S2 = spisok(); y = S2.get(i); g = y and y['draft']['target']
    ok = y and y['scheduledAt'] == it['scheduledAt'] and y['draft']['content'] == q['content'] and all(g.get(k) == q['target'][k] for k in ('isYourBrand', 'isBrandedContent', 'isAiGenerated')) and len(S2) >= len(S)
    print(n, 'ГОТОВО' if ok else 'ПРОВЕРИТЬ', d, '| выход', it['scheduledAt'], '| бренд', g.get('isYourBrand'), 'партнёр', g.get('isBrandedContent'), 'ИИ', g.get('isAiGenerated'), '| копия' if z.get('video') else '| файл прежний')
for n in NN:
    try: odin(n)
    except urllib.error.HTTPError as e: print(n, 'НЕ СДЕЛАНО', e.code, e.read()[:300])
    except Exception as e: print(n, 'НЕ СДЕЛАНО:', type(e).__name__, str(e)[:200])
    sys.stdout.flush()

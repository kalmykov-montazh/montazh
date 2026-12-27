# cfg для compose.py из in.json + times.json + words_final.json. python3 stage2.py v97
import json, sys
import kartochki, rovno
d=sys.argv[1]; IN=json.load(open(f'{d}/in.json')); T=json.load(open(f'{d}/times.json')); W=json.load(open(f'{d}/words_final.json'))
if rovno.fix(W): json.dump(W,open(f'{d}/words_final.json','w'),ensure_ascii=False); print('время слов выровнено')
B=[w for w in W if not w.get('hook') and not w.get('konc')]
T0,TE=T['body_start'],T['end_start']
hd=T0; k=len(IN['hook_imgs']); step=hd/k
hook_imgs=[[round(i*step,2),round((i+1)*step if i<k-1 else hd,2),IN['hook_imgs'][i]] for i in range(k)]
# окошко сайта: около 40% тела
sa=T0+(TE-T0)*IN.get('sait_at',0.40)
DUR=IN.get('sait_dur',3.2 if TE-T0<14 else 4.5 if TE-T0<24 else 6.0)
bro=[]; j=0; last=T0+0.4; _prev=False; _pe=0
for _it in IN['broll']:
    anc,img=_it[0],_it[1]; SK=img.startswith('skr:')  # skr:<файл в bank/skr>|x0,y0,x1,y1 — скрин во весь кадр (22.12.2026), третьим числом длительность
    if SK and last>T0+0.4 and _prev: last=_pe+0.02  # скрины подряд встают встык
    for q in range(j,len(B)):
        if B[q]['w'].lower().startswith(anc.lower().rstrip('.,?')) and B[q]['s']>=last-2.6:  # слово сказано, пока стоит прошлая карточка, — ставим сразу после неё
            a=max(B[q]['s'],last); dd=max(3.0,_it[2] if len(_it)>2 else 3.0) if SK else _it[2] if len(_it)>2 else 3.0 if kartochki.is_card(img) else 2.0; w0=B[q]['s']
            if a+dd>sa-0.3 and a<sa+DUR+0.3:  # пересекается с плашкой — чуть раньше или сразу после неё (18.12.2026)
                if sa+DUR+0.35-a<=3.4: a=sa+DUR+0.35
                elif sa-0.35-dd>=max(last,a-1.8): a=sa-0.35-dd
                else: break
            if a+dd>TE-0.5: a=TE-0.5-dd
            if a<last or a<w0-2.6: break
            b=a+dd
            if img.startswith('vopros:'):  # вопрос открывается ответом на своём слове
                aw=img.split('=>')[2].lower(); tt=next((x['s'] for x in B[q:] if x['w'].lower().startswith(aw) and x['s']>=a+0.4),a+1.3); tt=min(tt,a+3.5); b=min(max(b,tt+1.7),TE-0.4); img=img+f'@@{tt-0.05:.2f}'
            bro.append([round(a,2),round(b,2),img]); last=b+(0.6 if SK else 1.2); _prev=SK; _pe=b; j=q+1; break
cfg={"words":f"{d}/words_final.json","body":f"{d}/body.mp4","audio":f"{d}/audio.wav","out":f"{d}/out.mp4","logo":"kg_big.png",
 "body_start":T0,"end_start":TE,"total":T['total'],"key":IN['key'],"hook_title":IN['hook_title'],"hook_sub":IN['hook_sub'],
 "images":{n:f"{d}/img/{n}.png" for n in IN['images']},"hook_imgs":hook_imgs,"broll":bro,
 "sait":{"t":round(sa,2),"dur":DUR,"lines":IN['sait'],"small":"kalmykovgroup.com · ссылка в шапке профиля"},"end":IN['end']}
if IN.get('sait_img'): cfg['sait']['img']=IN['sait_img']
if IN.get('end_pl'): cfg['end_pl']=IN['end_pl']
cfg['face_end']=T.get('face_end',0)
for q in ('kadr','zag','zag_t','bez_lica','obshiy_plan'):
    if q in IN: cfg[q]=IN[q]
json.dump(cfg,open(f'{d}/cfg.json','w'),ensure_ascii=False,indent=1)
print('вставки',bro,'сайт',round(sa,2))

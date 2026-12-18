import os,sys,json
from PIL import Image,ImageDraw
F='/home/claude/nz/foto/'; 
E={'23':((.2,4.46),('Нужна декларация?','Налоговые специалисты','на моём сайте')),'17':((.6,5.49),('Сдаёте квартиру?','Управление квартирой','на моём сайте')),'04':((1.25,4.74),('Переезжаете в Испанию?','Всё для переезда','на моём сайте')),'05':((1.2,5.29),('Переезд и документы','Всё в одном месте','на моём сайте')),'07':((.74,5.28),('Летите куда-то?','Отели, билеты, связь','на моём сайте')),'15':((1.84,5.8),('Дешёвые билеты и отели','Билеты и отели','на моём сайте')),'19':((.93,4.87),('Подписываете договор аренды?','Разбор договора','на моём сайте')),'20':((.2,4.84),('Хотите выучить испанский?','Языковые школы','на моём сайте')),'28':((.55,4.5),('Едете в Валенсию?','Гайд по Валенсии','на моём сайте')),'30':((0.0,5.3),('Снимаете квартиру в первый раз?','Гайд по аренде','на моём сайте')),'24':((.2,5.75),('С временной защиты на ВНЖ?','Юристы','на моём сайте')),'10':((.84,5.02),('Ищете юриста по ВНЖ?','Юристы','на моём сайте')),'21':((.2,4.35),('Нужна медстраховка?','Подобрать страховку','на моём сайте')),'27':((0.0,4.32),('Документы и жизнь в Испании','Бесплатные шпаргалки','на моём сайте'))}
def ph(n):
    for e in ('.png','.jpg'):
        if os.path.exists(F+n+e): return F+n+e
    i=Image.new('RGB',(768,512),(120,130,150)); ImageDraw.Draw(i).text((300,250),n); i.save(F+'zagl_'+n+'.png'); return F+'zagl_'+n+'.png'
def mk(out,id,cam,snd,sync,parts,title,te,cards,key,plate,end,bg,brk=(),**kw):
    d=f'/home/claude/{out}/{id}'; os.makedirs(d,exist_ok=True); P=[]
    for i,p in enumerate(parts): q=dict(a=p[0],b=p[1],t=p[2],z=1.07 if i%2 else 1.0); q.update(p[3] if len(p)>3 else {}); P.append(q)
    C=[tuple(ph(x[1:]) if isinstance(x,str) and x[0]=='@' else x for x in c) for c in cards]
    s,t=E[end]; cov=d+'/cover.png'
    if not os.path.exists(cov): Image.new('RGB',(1080,1920),(60,60,60)).save(cov)
    v=dict(cam=cam,snd=snd,sync=sync,parts=P,title=title,title_end=te,cards=C,nosub=(),key=set(key.split()),plate=plate,end_snd=f'/home/claude/w/e/{end}.mp4',end_seg=s,end_txt=t,end_bg=ph(bg),cover=cov,blur=5,brk=set(brk)); v.update(kw)
    open(d+'/cfg.py','w').write(''.join(f'{k}={x!r}\n' for k,x in v.items()))

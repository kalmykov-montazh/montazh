# all.py N N … — тело + монтаж + проверка; готовое (тот же spec и скрипты) пропускает. Обрыв не страшен: запустить снова.
import json,sys,os,subprocess,hashlib
R='/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/'; os.chdir('/home/claude/p3')
h=lambda x:hashlib.md5(x.encode()).hexdigest()
code=''.join(open(f).read() for f in('fromraw.py','shumodav.py')); code2=''.join(open(f).read() for f in('stage1.py','stage2.py','kartochki.py','compose4.py','fin5.py','end_vid.py','../job.py'))
for n in sys.argv[1:]:
    s=json.load(open('/home/claude/spec.json'))[n]; PS=s.get('parts') or [dict(raw=s['raw'],cuts=s['cuts'],cc=s.get('cc'))]; b=h(code+(json.dumps(PS) if s.get('parts') else json.dumps([s['raw'],s['cuts'],s.get('cc'),s.get('grom')]+([s.get('temp'),s.get('df_limit')] if s.get('temp') or s.get('df_limit') else [])))); t=h(b+code2+json.dumps(s,ensure_ascii=False)+str(os.path.getmtime(f'/home/claude/covers/cover_{n}.png')))
    rd=lambda f:open(f).read() if os.path.exists(f) else ''
    if rd(f'v{n}/gotovo.txt')==t: print(n,'уже готов',flush=True); continue
    e=dict(os.environ,PYTHONPATH='/home/claude/p2'); e.pop('CC',None)
    if s.get('cc'): e['CC']='1'
    for q_,z_ in(('temp','TEMP_R'),('df_limit','DF_LIMIT')):  # 27.12.2026: интервью — temp 1.0, двое в кадре — df_limit 6
        e.pop(z_,None)
        if s.get(q_): e[z_]=str(s[q_])
    if rd(f'o{n}.hash')!=b:
        ok=1; F=[]
        for i,q in enumerate(PS):  # тело из нескольких записей: parts=[{raw,cuts,cc},…]
            e.pop('CC',None)
            if q.get('cc'): e['CC']='1'
            e['GROM']=json.dumps(q.get('grom') or s.get('grom') or [])
            o=f'o{n}.mp4' if len(PS)==1 else f'o{n}_{i}.mp4'; F.append(o)
            r=subprocess.run(['python3','fromraw.py',R+q['raw']+'.mp4',json.dumps(q['cuts']),o],env=e,capture_output=True,text=True); print(r.stdout[-200:],r.stderr[-300:],flush=True)
            if r.returncode: ok=0; print('СБОЙ тела',n,flush=True); break
        if not ok: continue
        if len(PS)>1:
            a=[x for o in F for x in('-i',o)]
            subprocess.run(['ffmpeg','-v','error','-y',*a,'-filter_complex',''.join(f'[{i}:v][{i}:a]' for i in range(len(F)))+f'concat=n={len(F)}:v=1:a=1[v][a]','-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','14','-c:a','aac','-b:a','256k',f'o{n}.mp4'],check=True)
            open(f'o{n}.mp4.df','w').write('1' if all(open(o+'.df').read()=='1' for o in F) else '0')
            open(f'o{n}.mp4.vd','w').write(' | '.join(sorted({open(o+'.vd').read() for o in F if os.path.exists(o+'.vd')})) or 'НЕ УБРАНЫ')
        open(f'o{n}.hash','w').write(b)
    print('####',n,flush=True); r=subprocess.run(['bash','../mk.sh',n],env=e,capture_output=True,text=True); open(f'v{n}/log.txt','w').write(r.stdout+r.stderr)
    ok='громкость хук' in r.stdout and 'НЕ СОШ' not in r.stdout+r.stderr and f'готово {n}' in r.stdout
    print('\n'.join(l for l in r.stdout.split('\n') if l.startswith(('длина','конец тела','тело-конц','последнее','паузы','громкость хук','карточка'))),flush=True)
    if ok: open(f'v{n}/gotovo.txt','w').write(t)
    else: print('СБОЙ монтажа',n,(r.stdout+r.stderr)[-500:],flush=True)
print('ВСЁ',flush=True)

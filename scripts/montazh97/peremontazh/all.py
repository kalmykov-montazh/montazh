# all.py N N … — тело + монтаж + проверка; готовое (тот же spec и скрипты) пропускает. Обрыв не страшен: запустить снова.
import json,sys,os,subprocess,hashlib
R='/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/'; os.chdir('/home/claude/p3')
h=lambda x:hashlib.md5(x.encode()).hexdigest()
code=''.join(open(f).read() for f in('fromraw.py',)); code2=''.join(open(f).read() for f in('stage1.py','stage2.py','kartochki.py','compose4.py','fin5.py','../job.py'))
for n in sys.argv[1:]:
    s=json.load(open('/home/claude/spec.json'))[n]; b=h(code+json.dumps([s['raw'],s['cuts'],s.get('cc')])); t=h(b+code2+json.dumps(s,ensure_ascii=False)+str(os.path.getmtime(f'/home/claude/covers/cover_{n}.png')))
    rd=lambda f:open(f).read() if os.path.exists(f) else ''
    if rd(f'v{n}/gotovo.txt')==t: print(n,'уже готов',flush=True); continue
    e=dict(os.environ,PYTHONPATH='/home/claude/p2'); e.pop('CC',None)
    if s.get('cc'): e['CC']='1'
    if rd(f'o{n}.hash')!=b:
        r=subprocess.run(['python3','fromraw.py',R+s['raw']+'.mp4',json.dumps(s['cuts']),f'o{n}.mp4'],env=e,capture_output=True,text=True); print(r.stdout[-200:],r.stderr[-300:],flush=True)
        if r.returncode: print('СБОЙ тела',n,flush=True); continue
        open(f'o{n}.hash','w').write(b)
    print('####',n,flush=True); r=subprocess.run(['bash','../mk.sh',n],env=e,capture_output=True,text=True); open(f'v{n}/log.txt','w').write(r.stdout+r.stderr)
    ok='громкость хук' in r.stdout and 'НЕ СОШ' not in r.stdout+r.stderr and f'готово {n}' in r.stdout
    print('\n'.join(l for l in r.stdout.split('\n') if l.startswith(('длина','конец тела','тело-конц','последнее','паузы','громкость хук','карточка'))),flush=True)
    if ok: open(f'v{n}/gotovo.txt','w').write(t)
    else: print('СБОЙ монтажа',n,(r.stdout+r.stderr)[-500:],flush=True)
print('ВСЁ',flush=True)

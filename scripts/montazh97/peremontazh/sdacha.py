# sdacha.py <партия> <заметка> N … — готовит перенос старых версий (migrate.ps1) и новые файлы для «Готовые»; карта номер→(папка, старые mp4) в w/papki.json
import json,sys,os,shutil,subprocess
tag=sys.argv[1]; N=sys.argv[2:]; M=json.load(open('/home/claude/w/papki.json')); O='/mnt/user-data/outputs'; T=open(O+'/mig/shapka.ps1',encoding='utf-8-sig').read()
out=T+f'\nWrite-Log2 "старт: старые версии, {tag}"\n'; F=[]
q=lambda s:s.replace("'","''")
for n in N:
    d,old,new=M[n]; src=f'Брокер\\Готовые\\Шортсы\\{d}'; dst=f'Брокер\\Старые версии\\Шортсы\\{d}'
    for f in old+['обложка.jpg']: out+=f"Move-ToDir2 (Join-Path $root '{q(src)}\\{q(f)}') (Join-Path $root '{q(dst)}')\n"
    p=f'{O}/sd/{n}'; os.makedirs(p,exist_ok=True); shutil.copy(f'/home/claude/p3/v{n}/final.mp4',p+'/f.mp4')
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'/home/claude/covers/cover_{n}.png','-q:v','2',p+'/o.jpg'],check=True)
    g='G:\\Мой диск\\Монтаж!\\'+src; F+=[dict(stagedPath=p+'/f.mp4',devicePath=g+'\\'+new),dict(stagedPath=p+'/o.jpg',devicePath=g+'\\обложка.jpg')]
    if os.path.exists(f'/home/claude/w/upak/{n}.txt'): shutil.copy(f'/home/claude/w/upak/{n}.txt',p+'/u.txt'); F.append(dict(stagedPath=p+'/u.txt',devicePath=g+'\\упаковка.txt'))
out+=f'Write-Log2 "готово старые версии, {tag}"\n'
open(O+'/mig/migrate.ps1','w',encoding='utf-8-sig',newline='\r\n').write(out); print(json.dumps(F,ensure_ascii=False))

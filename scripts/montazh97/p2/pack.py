import json,sys,shutil,os
n=sys.argv[1]
O={x['n']:x for x in json.load(open('/home/claude/repo/hf/skleiki/obertka1612.json'))}
P={x['name'].split(' ')[0]:x for x in json.load(open('/home/claude/repo/hf/skleiki/pachka1612.json'))}
o=O[n]; out=f"/mnt/user-data/outputs/p2/{n}"; os.makedirs(out,exist_ok=True)
nm=f"{n} {o['name']}"
shutil.copy(f'v{n}/final.mp4',f"{out}/!!! {nm}.mp4"); shutil.copy(f'v{n}/oblozhka.jpg',f"{out}/обложка.jpg")
open(f"{out}/упаковка.txt",'w').write(o['upak']); open(f"{out}/плейлист.txt",'w').write(P[n].get('pl','')+'\n')
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../plejlist')); import plejlist; print('плейлист:',*plejlist.papka(out,nm))   # 29.12.2026: ключ, которого робот не знает, исправляется
print(nm); print('\n'.join(sorted(os.listdir(out))))

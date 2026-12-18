# ochered.py — берёт номера из w/queue.txt по одному и собирает all.py; дописывать строки можно на ходу
import time,subprocess
while subprocess.run(['pgrep','-f','python3 all.py'],capture_output=True).stdout: time.sleep(3)
done=set(); idle=0
while idle<5400:
    L=[x.strip() for x in open('/home/claude/w/queue.txt') if x.strip()]; n=next((x for i,x in enumerate(L) if (i,x) not in done),None)
    if n is None: time.sleep(5); idle+=5; continue
    done.add((next(i for i,x in enumerate(L) if (i,x) not in done),n)); idle=0
    with open('/home/claude/w/queue.log','a') as o: subprocess.run(['python3','all.py',n],cwd='/home/claude',stdout=o,stderr=o)

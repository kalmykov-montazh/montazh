import subprocess,json,threading,queue
N=int(json.load(open('tl.json'))['total']*30);M=16;q=queue.Queue();N0=int(json.load(open('tl_old.json'))['total']*30);b=[N0*i//M for i in range(M)]+[N]
for i in range(4,M):q.put(i)
def w():
    while not q.empty():
        i=q.get();r=subprocess.run(['python3','film.py','film',str(b[i]),str(b[i+1]),f'p{i:02d}.mp4'],capture_output=True,text=True);open('run.log','a').write(f'{i} {r.stdout.strip()} {r.stderr[-300:]}\n')
T=[threading.Thread(target=w) for _ in range(2)];[t.start() for t in T];[t.join() for t in T];open('run.log','a').write('ВСЁ\n')

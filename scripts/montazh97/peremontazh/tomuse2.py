# tomuse2.py out.mp3 N… — склеить muse.mp3 роликов с робота и напечатать таймкоды
import json,subprocess,sys
out=sys.argv[1]; t=0; L=[]; I=[]; f=lambda x:f'{int(x//60)}:{x%60:04.1f}'
for n in sys.argv[2:]:
    p=f'/home/claude/rob/{n}'; T=json.load(open(p+'/times.json')); I+=['-i',p+'/muse.mp3']
    D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p+'/muse.mp3']))
    L.append(f"«{n}» {f(t)}–{f(t+D-1.5)}"+(f", стык хука {f(t+T['body_start'])}" if T['body_start']>1 else ', без хука')+f", концовка {f(t+T['end_start'])}"); t+=D
k=len(sys.argv)-2
subprocess.run(['ffmpeg','-v','error','-y',*I,'-filter_complex',''.join(f'[{i}:a]' for i in range(k))+f'concat=n={k}:v=0:a=1[a]','-map','[a]','-c:a','libmp3lame','-b:a','72k',out],check=True); print('; '.join(L))

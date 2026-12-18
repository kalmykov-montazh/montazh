import json,subprocess,sys
out=sys.argv[1]; N=sys.argv[2:]; t=0; L=[]; l=[]
f=lambda x:f'{int(x//60)}:{x%60:04.1f}'
for n in N:
    p=f'/home/claude/p3/v{n}'; T=json.load(open(p+'/times.json')); D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p+'/final.mp4']))
    subprocess.run(['ffmpeg','-v','error','-y','-i',p+'/final.mp4','-af','apad=pad_dur=1.5','-ac','1','-ar','44100',f'/home/claude/muse/{n}.wav']); l.append(f"file '/home/claude/muse/{n}.wav'\n")
    L.append(f"{n}: {f(t)}, {f(t+T['body_start'])}, {f(t+T['end_start'])}, {f(t+D)}"); t+=D+1.5
open('/home/claude/muse/l.txt','w').writelines(l); subprocess.run(f'ffmpeg -v error -y -f concat -safe 0 -i /home/claude/muse/l.txt -c:a libmp3lame -b:a 128k {out}',shell=True); print('; '.join(L))

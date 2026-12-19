# zvuk_vse.py: собрать только звук тела всех роликов по новым резам и сложить f_<id>.opus для роботов
import runpy,subprocess,os,sys,glob
O='/mnt/user-data/outputs/syr/'
for i in sys.argv[1:] or [f.split('/')[-2] for f in sorted(glob.glob('/home/claude/kl/*/cfg.py'))]:
    C=runpy.run_path(f'/home/claude/kl/{i}/cfg.py'); fs=[]
    for k,p in enumerate(C['parts']):
        f=f'/tmp/zv_{i}_{k}.wav'; L=p['b']-p['a']; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(p['a']),'-to',str(p['b']),'-i',C['snd'],'-af',f"afade=t=in:d=0.012,afade=t=out:st={L-.03:.3f}:d=0.03,atempo=1.2,highpass=f=70,volume={p.get('v',0)}dB",'-ac','1','-ar','48000',f]); fs.append(f)
    open('/tmp/zl.txt','w').write(''.join(f"file '{f}'\n" for f in fs)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/zl.txt','-ar','16000','-c:a','libopus','-b:a','48k',O+f'f_{i}.opus'])

# nachalo.py N… — что слышно в первые 1,6 с тела (кашель, вздох, обрубок слова)
import sys,subprocess,json; sys.path.insert(0,'p2'); import rezy
S=json.load(open('spec.json'))
for n in sys.argv[1:]:
    T=json.load(open(f'rob/{n}/times.json')); b=T['body_start']; subprocess.run(['ffmpeg','-v','error','-y','-i',f'rob/{n}/muse.mp3','-ac','1','-ar','16000',f'w/na{n}.wav'])
    print(n,'|',rezy.tr(f'w/na{n}.wav',b,b+1.7)[:60],'| должно:',S[n]['text'][:38],flush=True)

# на роботе GitHub: распознать файлы ДВУМЯ сильными независимыми моделями (whisper large-v3 и GigaAM), слова с временем
import sys,json,subprocess,numpy as np,os
from faster_whisper import WhisperModel
import imageio_ffmpeg; FF=imageio_ffmpeg.get_ffmpeg_exe()
import onnx_asr
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=4)
g=None
for n in ('gigaam-v3-rnnt','gigaam-v2-rnnt'):
    try: g=onnx_asr.load_model(n).with_timestamps(); print('модель',n); break
    except Exception as e: print('нет',n,repr(e)[:200])
os.makedirs('res',exist_ok=True)
for f in sys.argv[1:]:
    x=np.frombuffer(subprocess.run([FF,'-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    for z in (0,0.7,1.6):   # сбой whisper на тишине в хвосте: добавить тишины и повторить (19.12.2026)
        try: s=list(m.transcribe(np.concatenate([x,np.zeros(int(z*16000),np.float32)]),language='ru',word_timestamps=True,condition_on_previous_text=False,beam_size=5 if z==0 else 4,vad_filter=False)[0]); break
        except IndexError as er: print('повтор',f,z,er); s=[]
    R={'w':[[w.word.strip(),round(w.start,2),round(w.end,2),round(w.probability,2)] for q in s for w in (q.words or [])],'g':[]}
    if g:
        h=800; e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1)); e=np.convolve(e,np.ones(4)/4,'same'); i=0
        while i<len(e)-8:
            j=len(e) if len(e)-i<=360 else i+200+int(np.argmin(e[i+200:i+360])); q=g.recognize(x[i*h:j*h],sample_rate=16000); t0=i*h/16000
            cur='';st=0
            for tk,ts in zip(q.tokens,q.timestamps):
                if tk.startswith((' ','▁')) or not cur:
                    if cur.strip(' ▁'): R['g'].append([cur.strip(' ▁'),round(st,2)])
                    cur=tk; st=t0+ts
                else: cur+=tk
            if cur.strip(' ▁'): R['g'].append([cur.strip(' ▁'),round(st,2)])
            i=j
    json.dump(R,open('res/'+os.path.basename(f).replace('.opus','.json'),'w'),ensure_ascii=False); print(f,len(R['w']),len(R['g']),flush=True)

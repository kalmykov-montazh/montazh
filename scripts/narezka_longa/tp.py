import subprocess,sys,json
from pywhispercpp.model import Model
m=Model("/mnt/user-data/uploads/Монтаж!/Общее/ggml-small-q8_0.bin",n_threads=2,language='ru',print_progress=False,print_realtime=False)
T=json.loads(sys.argv[1])
for f,a,b in T:
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',f+'_clean.wav','-af','adelay=400:all=1,apad=pad_dur=0.8','-ac','1','-ar','16000','p.wav'])
    print(f,a,b,' '.join(s.text for s in m.transcribe('p.wav')),flush=True)

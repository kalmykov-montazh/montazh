# python3 asr.py папка… — слова и паузы по audio.wav до сборки видео
import sys,subprocess,wave,numpy as np
from pywhispercpp.model import Model
m=Model("/mnt/user-data/uploads/Монтаж!/Общее/ggml-small-q8_0.bin",n_threads=2,language='ru',print_progress=False,print_realtime=False)
for d in sys.argv[1:]:
    subprocess.run(['ffmpeg','-v','error','-y','-i',d+'/audio.wav','-ac','1','-ar','16000',d+'/q.wav']); print('##',d)
    print(' '.join(s.text for s in m.transcribe(d+'/q.wav')))
    w=wave.open(d+'/q.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768;x=x[:len(x)//160*160].reshape(-1,160);q=20*np.log10(np.sqrt((x**2).mean(1))+1e-6)<-42;i=0;o=[]
    while i<len(q):
        j=i
        while j<len(q) and q[j]==q[i]: j+=1
        if q[i] and j-i>35: o.append((i/100,round((j-i)/100,2)))
        i=j
    print('паузы',o,flush=True); subprocess.run(['ffmpeg','-v','error','-y','-i',d+'/audio.wav','-b:a','96k',d+'/zvuk.mp3'])

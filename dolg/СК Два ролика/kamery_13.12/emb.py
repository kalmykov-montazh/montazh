import sys, numpy as np, subprocess
sys.path.insert(0,'/home/claude/work')
from wo import words
from resemblyzer import VoiceEncoder, preprocess_wav
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','mix16.wav','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
W=words()
# окна 1.5 с, шаг 0.25 с, только где есть слова
enc=VoiceEncoder('cpu')
T=[];E=[]
sp=np.zeros(int(len(x)/16000*4)+10,bool)
for a,b,*_ in W: sp[int(a*4):int(b*4)+1]=True
for i in range(len(sp)):
    if not sp[i]: continue
    c=i/4; a=c-0.75; b=c+0.75
    if a<0 or b*16000>len(x): continue
    seg=x[int(a*16000):int(b*16000)]
    T.append(c); E.append(enc.embed_utterance(seg))
np.savez('emb.npz',t=np.array(T),e=np.array(E))
print(len(T))

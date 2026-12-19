import wave,numpy as np,sys
def L(f):
    w=wave.open(f);r=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),'i2').reshape(-1,w.getnchannels()).mean(1)/32768;h=r//50
    return 20*np.log10(np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1))+1e-6)
C={'lt':[8.18,13.32,16.34,18.62,21.18,25.66,29.85,34.98,37.05,38.85,42.15,66.84,70.42,74.42],'nm':[9.1,12.98,13.4,17.08,21.97,25.36,37.82,44.45,47.7,51.0,53.32,55.9,81.36,87.52,92.12,97.14,99.74,100.4,101.9],'34':[18.48,23.32,23.82,26.02,28.22,32.68,33.98,38.86,43.34,48.12,48.5,54.54]}
for i,c in C.items():
    d=L(f'/home/claude/r/L_{i}.wav'); print(i,'фон',round(np.percentile(d,5)),'голос',round(np.percentile(d,90)))
    for t in c:
        k=int(t*50); print(f'{t:6.2f}',' '.join(f'{v:.0f}' for v in d[k-14:k]),'|',' '.join(f'{v:.0f}' for v in d[k:k+16]))

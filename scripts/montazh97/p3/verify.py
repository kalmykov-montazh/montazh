# Проверка: распознаю файл кусками по тишине (≤6 с), печатаю текст по кускам. python3 verify.py file.mp4
import sys,subprocess,numpy as np,rezy
f=sys.argv[1]; subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ac','1','-ar','16000','/tmp/vf'+str(__import__('os').getpid())+'.wav'],check=True)
_,db=rezy.load('/tmp/vf'+str(__import__('os').getpid())+'.wav'); n=len(db); t=0; out=[]
while t<n:
    e=min(n,t+600)
    if e<n:
        i0=t+350; e=i0+int(np.argmin(db[i0:e]))
    out.append(f"{t/100:.1f}: "+rezy.tr('/tmp/vf'+str(__import__('os').getpid())+'.wav',t/100,e/100)); t=e
print('\n'.join(out))

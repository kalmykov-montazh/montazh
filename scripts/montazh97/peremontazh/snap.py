import subprocess,numpy as np,glob
D="/mnt/user-data/uploads/Монтаж!/Брокер/работа/Срочно 22.12/слова/"
C={}
def en(k):
    if k not in C:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{D}20261222_{k}.opus','-af','highpass=f=90','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
        n=len(x)//160; d=20*np.log10(np.sqrt((x[:n*160].reshape(n,160)**2).mean(1))+1e-6); C[k]=(d,float(np.percentile(d,95)))
    return C[k]
def st(k,s):  # начало слова около s
    d,p=en(k); th=p-27; a,b=int((s-.55)*100),int((s+.22)*100); a=max(0,a)
    q=[i for i in range(a+3,b) if (d[i-3:i]<th).all() and (d[i:i+12]>th).mean()>.6]
    if q: i=q[-1]; return round(i/100-.05,2),'тихо'
    i=a+20+int(np.argmin(np.convolve(d[a+20:b],np.ones(3)/3,'same'))); return round(i/100,2),'МИНИМУМ %.0f'%(d[i]-p)
def en_(k,lw):  # конец последнего слова, которое началось в lw
    d,p=en(k); th=p-30; i=int((lw+.12)*100)
    while i<min(len(d)-8,int((lw+1.5)*100)):
        if (d[i:i+8]<th).all():
            j=i
            while j<len(d) and d[j]<th: j+=1
            return round(i/100+min(.12,(j-i)/200),2),'тихо %d мс'%((j-i)*10)
        i+=1
    a,b=int((lw+.2)*100),int((lw+.8)*100); i=a+int(np.argmin(np.convolve(d[a:b],np.ones(3)/3,'same'))); return round(i/100,2),'МИНИМУМ %.0f'%(d[i]-p)

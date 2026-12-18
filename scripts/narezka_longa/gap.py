# python3 gap.py LONG a b — паузы в отрезке
import sys,wave,numpy as np
w=wave.open(f'L_{sys.argv[1]}_clean.wav'); sr=w.getframerate(); a,b=map(float,sys.argv[2:4]); w.setpos(int(a*sr)); x=np.frombuffer(w.readframes(int((b-a)*sr)),np.int16).reshape(-1,w.getnchannels()).mean(1)/32768; n=sr//100; x=x[:len(x)//n*n].reshape(-1,n); q=20*np.log10(np.sqrt((x**2).mean(1))+1e-6)<-46; i=0; o=[]
while i<len(q):
    j=i
    while j<len(q) and q[j]==q[i]: j+=1
    if q[i] and j-i>=7: o.append(f'{a+i/100:.2f}-{a+j/100:.2f}')
    i=j
print(*o)

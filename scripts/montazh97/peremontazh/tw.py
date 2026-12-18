# tw.py "имя" сек… — слова рядом с секундой (±1,6 с) и самое тихое место (±0,5 с)
import sys,re,numpy as np; sys.path.insert(0,'/home/claude/p2'); import rezy
n=sys.argv[1]; L=open(f'/home/claude/w/raw/{n}.txt').read().split('\n'); T=re.findall(r'(\S+?)\[([\d.]+)\]',' '.join(L[-2:])); _,db=rezy.load(f'/home/claude/w/raw/{n}.wav'); m=np.convolve(db,np.ones(6)/6,'same')
for t in map(float,sys.argv[2:]):
    a,b=max(0,int((t-.5)*100)),int((t+.5)*100); i=a+int(np.argmin(m[a:b])); print(t,'тихо',i/100,round(m[i]),'|',' '.join(f'{w}[{s}]' for w,s in T if abs(float(s)-t)<1.7))

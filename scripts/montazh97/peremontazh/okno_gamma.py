# okno_gamma.py вход — яркость лица по времени -> выражение гаммы для okno_port.sh (тёмные места поднять мягко, 1.0…1.2)
import subprocess,sys,numpy as np
r=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf','fps=1,crop=110:120:810:360,scale=1:1,format=gray','-f','rawvideo','-'],capture_output=True).stdout
y=np.frombuffer(r,np.uint8).astype(float); y=np.convolve(np.pad(y,3,'edge'),np.ones(7)/7,'valid'); g=np.clip((y.max()*.92/y)**.45,1,1.2)
e=f'{g[-1]:.3f}'
for i in range(len(g)-2,-1,-1): e=f'if(lt(t,{i+1}),{g[i]:.3f}+({g[i+1]-g[i]:.3f})*(t-{i}),{e})'
print(e); print([int(x) for x in y],[round(x,2) for x in g],file=sys.stderr)

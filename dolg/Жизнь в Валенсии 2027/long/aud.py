import numpy as np,json,subprocess
SR=48000; SP=1.2
P=json.load(open('plan2.json')); BL=P['BL']
CH='highpass=f=70,equalizer=f=3000:width_type=o:width=1.5:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=10:release=150:makeup=2,atempo=1.2'
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','../w/body.f32','-af',CH+',loudnorm=I=-15:TP=-2:LRA=11','-ar','48000','-ac','2','-f','f32le','v.f32'],check=True)
v=np.fromfile('v.f32',np.float32).reshape(-1,2)
TOT=BL/SP+3.0; n=int(TOT*SR); out=np.zeros((n,2),np.float32); out[:len(v)]=v[:n]
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2)
wh=load('whoosh.wav'); wh=wh/np.abs(wh).max()
t=np.arange(int(0.03*SR))/SR; click=(np.random.randn(len(t))*np.exp(-t*180)*0.5)[:,None].repeat(2,1)
t=np.arange(int(1.4*SR))/SR; bell=sum(a*np.sin(2*np.pi*f*t) for f,a in [(1318,1),(2637,.5),(3951,.25),(1976,.3)])*np.exp(-t*3.2)*0.25
bell=bell[:,None].repeat(2,1).astype(np.float32)
def add(x,ts,g):
    i=int(ts*SR)
    if i<0 or i>=n: return
    m=min(len(x),n-i); out[i:i+m]+=x[:m]*g
for a,b,_ in P['F']:
    if a/SP>0.5: add(wh,a/SP-0.12,0.22)
    if b<BL-0.1: add(wh,b/SP-0.12,0.18)
for x in P['INS']: add(wh,x['t']/SP-0.1,0.28)
for c in P['CH']: add(wh,c[0]/SP,0.14)
for q in P['QR']: add(wh,q/SP,0.25)
for p in P['PUNCH']: add(wh[:int(0.35*SR)],p/SP-0.05,0.10)
for s in P['SUB']: add(click,s/SP+1.5,0.6); add(bell,s/SP+1.67,0.35)
np.clip(out,-1,1).astype(np.float32).tofile('mix.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','mix.f32','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary','-ar','48000','body_audio.wav'],check=True)
print('dur',TOT)

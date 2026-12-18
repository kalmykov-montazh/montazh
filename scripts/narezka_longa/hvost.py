# python3 hvost.py ролик концовка новый_конец … : вернуть срезанный хвост последнего слова концовки прямо в готовый ролик, видео не пересобирать
import sys,subprocess,wave,numpy as np,os
sys.path.insert(0,'/home/claude/nz'); from gen import E
SR=48000
def rd(cmd):
    r=subprocess.run(cmd+['-f','s16le','-'],capture_output=True).stdout; return np.frombuffer(r,'i2').astype(np.float32)/32768
def end(k,b):
    a=E[k][0][0]; L=b-a
    return rd(['ffmpeg','-v','error','-ss',str(a),'-to',str(b),'-i',f'/home/claude/w/e/{k}.mp4','-af',f'afade=t=in:d=0.02,afade=t=out:st={L-0.04:.3f}:d=0.04,atempo=1.2,highpass=f=70','-ac','1','-ar',str(SR)])
def fix(i,k,b2,old):
    f=f'/home/claude/kl/{i}/final.mp4'; x=rd(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR)]); n=end(k,b2); lo=int((old-E[k][0][0])/1.2*SR)
    q=n[int(.5*SR):lo-int(.2*SR)]; o=len(x)-int(7*SR); o=max(o,0); y=x[o:]; N=1<<int(np.ceil(np.log2(len(y)+len(q)))); c=np.fft.irfft(np.fft.rfft(y,N)*np.conj(np.fft.rfft(q,N)),N)[:len(y)-len(q)]; p=o+int(c.argmax())-int(.5*SR); z=x[p+int(.5*SR):][:len(q)]; g=float((z*q).sum()/(q*q).sum()); cor=float((z*q).sum()/np.sqrt((z*z).sum()*(q*q).sum()))
    s=p+lo-int(.12*SR); m=int(.02*SR); out=x.copy(); new=n[lo-int(.12*SR):]*g; e=min(len(out),s+len(new)); out[e:]*=0; new=new[:e-s]; w=np.ones(len(new),np.float32); w[:m]=np.linspace(0,1,m); out[s:e]=out[s:e]*(1-w)+new*w
    pk=np.abs(out[s:e]).max(); print(i,k,'совпадение',round(cor,3),'усиление',round(g,2),'хвост',round(len(new)/SR,2),'с, до конца файла',round((len(x)-e)/SR,2),'пик',round(float(pk),2))
    if cor<.9: print('НЕ ТРОНУТ'); return
    w2=wave.open('/tmp/h.wav','wb'); w2.setnchannels(1); w2.setsampwidth(2); w2.setframerate(SR); w2.writeframes((np.clip(out,-1,1)*32767).astype('i2').tobytes()); w2.close()
    st=subprocess.check_output(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=channels,bit_rate','-of','csv=p=0',f]).decode().strip().split(',')
    t=f[:-4]+'_h.mp4'; subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-i','/tmp/h.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-ac',st[0],'-movflags','+faststart',t],check=True); os.replace(t,f); subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vn','-b:a','96k',f'/home/claude/kl/{i}/zvuk.mp3'])
if __name__=='__main__':
    N={'17':5.49,'05':5.29,'07':5.28,'19':4.87,'20':4.84,'28':4.5,'10':5.02,'23':4.46}
    for i,k in (a.split(':') for a in sys.argv[1:]): fix(i,k,N[k],E[k][0][1])

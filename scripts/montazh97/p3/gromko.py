# gromko.py файл.mp4 — итоговая громкость −14 LUFS, пик не выше −1 (правило Евгения 24.12.2026, в сборщик попало 31.12.2026). Картинка копируется, повторный запуск ничего не портит
import subprocess,re,sys,os
def zamer(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-nostdin','-i',f,'-map','0:a','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
def gromko(f):
    I,P=zamer(f)
    if abs(I+14)<=.6 and P<=-1: return I,P,I,P
    g=min(6,max(-6,-14-I)); L0,P0=I,P; t=f+'.gr.mp4'
    for _ in range(3):
        subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-i',f,'-map','0:v?','-map','0:a','-c:v','copy','-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=4:release=60:level=0,aresample=48000','-c:a','aac','-b:a','192k','-movflags','+faststart',t],check=True)
        I,P=zamer(t)
        if abs(I+14)<=.5: break
        g=min(8,g+(-14-I))
    os.replace(t,f); return L0,P0,I,P
if __name__=='__main__':
    for f in sys.argv[1:]: a,b,c,d=gromko(f); print(f'громкость: было {a} LUFS, пик {b}; стало {c} LUFS, пик {d}')

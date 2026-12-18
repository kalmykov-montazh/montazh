import subprocess,sys,json,re,numpy as np,cv2
from pywhispercpp.model import Model
m=Model("/mnt/user-data/uploads/Монтаж!/Общее/ggml-small-q8_0.bin",n_threads=2,language='ru',print_progress=False,print_realtime=False)
for n in sys.argv[1:]:
    f=n+'/final.mp4'; subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ac','1','-ar','16000',n+'/q.wav'])
    print('##',n,subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,duration:format=size','-of','compact=nk=1',f]).decode())
    for s in m.transcribe(n+'/q.wav'): print(s.t0/100,s.text)
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
    db=20*np.log10(np.sqrt((a[:len(a)//160*160].reshape(-1,160)**2).mean(1))+1e-6); q=db<-42; i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if j-i>38: print('пауза',i/100,j/100)
            i=j
        i+=1
    T=json.load(open(n+'/times.json')); fl=lambda a,b: re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-nostats','-ss',str(a),'-to',str(b),'-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr)[-1]
    print('LUFS тело',fl(0,T['TE']-.35),'концовка',fl(T['TE'],T['TT']-.4))
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vf','fps=1,scale=216:-1,tile=12x4','-frames:v','1',n+'/sheet.jpg']); subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vn','-b:a','96k',n+'/zvuk.mp3'])

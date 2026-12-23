# mk.sh N — подготовка, звук, монтаж, лист кадров, проверка распознаванием
n=$1; export PYTHONPATH=/home/claude/p2; cd /home/claude; python3 job.py $n | grep -E "шум|вдохи|хук \[" | tail -14; python3 slova_syrye.py $n 2>&1 | grep -E "ВЫРЕЗАНО|вырезан дубль|вместо хука|вместо концовки|по его согласию|срезано до|ПРОВЕРЬ|слова:|Error"; cd p3
bash assemble.sh $n 2>&1 | grep -E "вставки|total|Error|assembled|громк" | tail -4; python3 fin5.py $n 2>&1 | grep -vE "WARN|^v[0-9]|^-rw"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 v$n/final.mp4)
ffmpeg -v error -y -i v$n/final.mp4 -vf "fps=1,scale=180:-2,tile=12x$(python3 -c "import math;print(math.ceil($D/12))")" -frames:v 1 v$n/list.jpg
ffmpeg -v error -y -i v$n/final.mp4 -ac 1 -ar 16000 v$n/fin.wav
python3 - <<P
import json,rezy,subprocess,re,numpy as np
t=json.load(open('v$n/times.json')); f='v$n/fin.wav'; a,b,z=t['body_start'],t['end_start'],t['total']
print('длина $D | стык хук-тело:',rezy.tr(f,max(0,a-2),a+3)); print('конец тела:',rezy.tr(f,b-3.2,b)); print('тело-концовка:',rezy.tr(f,b-1.5,b+2)); print('последнее:',rezy.tr(f,z-2,z))
_,d=rezy.load(f); m=np.convolve(d,np.ones(5)/5,'same'); r=None; P=[]
for i,x in enumerate(m):
    if x<-38:
        r=i if r is None else r
    else:
        if r is not None and i-r>=45: P.append((round(r/100,2),round((i-r)/100,2)))
        r=None
print('паузы >0.45:',P)
def L(x,y):
    s=subprocess.run(['ffmpeg','-hide_banner','-nostats','-ss',str(x),'-to',str(y),'-i','v$n/final.mp4','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',s)[-1])
print('громкость хук/тело/концовка',L(0,a) if a>1 else 'живой',L(a,b),L(b,z-.4))
P

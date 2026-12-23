import sdt,base64,subprocess,shlex
q=shlex.quote; A=open('vse.txt').read().split()
c=['set +e; B="montazh:Брокер"; command -v ffmpeg >/dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null 2>&1; }; mkdir -p k; pip -q install pillow 2>&1|tail -1','k(){ O=$(rclone lsf "$2" --files-only | grep "^!!! .*mp4$" | wc -l); F=$(rclone lsf "$2" --files-only | grep "^!!! .*mp4$" | head -1); rclone copyto "$2/$F" $1.mp4; for t in 0 0.4 0.9; do ffmpeg -nostdin -v error -y -ss $t -i $1.mp4 -frames:v 1 -vf scale=108:192 k/$1_$t.png; done; echo "ИТОГ $1 файлов $O $(ffprobe -v error -show_entries format=duration:stream=width,height -of csv=p=0 $1.mp4 | tr "\\n" " ")"; rm $1.mp4; }']
for n in A: c.append(f'k {n} '+(f'"$B/На проверке/Срочно 22.12/"{q(sdt.P[n])}' if n in sdt.P else f'"$B/Готовые/Шортсы/"{q(sdt.M[n])}'))
c.append('''python3 - <<'X'
from PIL import Image,ImageDraw
import os
A="'''+' '.join(A)+'''".split(); T=Image.new('RGB',(13*150+0,7*215*1),'red'); d=ImageDraw.Draw(T)
for i,n in enumerate(A):
    x,y=(i%13)*150,(i//13)*215
    T.paste(Image.open(f'k/{n}_0.png'),(x,y)); T.paste(Image.open(f'k/{n}_0.9.png').resize((40,71)),(x+108,y)); T.paste(Image.open(f'k/{n}_0.4.png').resize((40,71)),(x+108,y+75)); d.text((x+4,y+196),n,fill='white')
T.save('kadr0.jpg',quality=88)
X
rclone copyto kadr0.jpg "$B/работа/Срочно 22.12/kadr0.jpg"''')
print(subprocess.run(['gh','api','-X','POST','repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches','-f','ref=main','-f','inputs[code]='+base64.b64encode('\n'.join(c).encode()).decode()],capture_output=True,text=True).stderr or 'ушло')

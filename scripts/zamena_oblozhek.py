# zamena_oblozhek.py архив.tar — Евгений 23.12.2026: новая обложка в готовый ролик без пересборки (первые 4 кадра, звук копируется). Архив (<код>.jpg и spisok.tsv: код<TAB>папка внутри «Брокер») положить в «Брокер/работа/Обложки вместо смазанных 23.12». Создаёт zam.sh, запустить на роботе: bash vb.sh zam.sh
# делает скрипт робота: заменить обложку и первые 4 кадра, звук копируется как есть. Архив obl_smaz.tar: <код>.jpg + spisok.tsv (код, папка)
T=r'''B="montazh:Брокер"; (sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg) >/dev/null 2>&1; pip install -q --break-system-packages opencv-python-headless numpy >/dev/null 2>&1
rclone copyto "$B/работа/Обложки вместо смазанных 23.12/__ARH__" a.tar; mkdir -p ob; tar xf a.tar -C ob || exit 1
while IFS=$'\t' read -r n D; do ( S="$B/$D"
M=$(rclone lsf "$S" </dev/null | grep '^!!!.*mp4$' | head -1); [ -n "$M" ] || { echo "$n НЕТ РОЛИКА $D"; exit; }
mkdir -p r/$n; rclone copyto "$S/$M" r/$n/a.mp4 </dev/null
ffmpeg -v error -y -i r/$n/a.mp4 -i ob/$n.jpg -filter_complex "[1]scale=1080:1920,setsar=1[o];[0][o]overlay=enable='lt(n,4)',format=yuv420p" -map 0:a -c:a copy -c:v libx264 -preset medium -crf 17 -maxrate 12000k -bufsize 24000k -x264-params aq-mode=3 -movflags +faststart r/$n/b.mp4 </dev/null
python3 - $n <<'P' || { echo "$n НЕ ЗАМЕНЁН"; exit; }
import sys,cv2,numpy as np,subprocess
n=sys.argv[1]; p=f'r/{n}/'; md=lambda f:subprocess.run(['ffmpeg','-v','error','-i',f,'-map','0:a','-c','copy','-f','md5','-'],capture_output=True,text=True).stdout
def fr(f):
    c=cv2.VideoCapture(f); k=[cv2.resize(c.read()[1],(270,480)).astype(float) for i in range(9)]; return k,int(c.get(7)),c.get(3),c.get(4)
A,na,_,_=fr(p+'a.mp4'); X,nb,w,h=fr(p+'b.mp4'); o=cv2.resize(cv2.imread(f'ob/{n}.jpg'),(270,480)).astype(float); e=lambda a,b:round(float(np.abs(a-b).mean()),1)
r=[e(X[0],o),e(X[3],o),e(X[4],A[4]),e(X[8],A[8]),e(A[3],A[4])]; s=md(p+'a.mp4')==md(p+'b.mp4')!=''; ok=na==nb and (w,h)==(1080,1920) and s and max(r[:2])<7 and max(r[2:4])<5 and r[4]>8
print(n,na,nb,r,'звук тот же',s,'ОК' if ok else 'БРАК'); sys.exit(not ok)
P
V="$B/Старые версии/Смазанные обложки 23.12/$D"
rclone copyto "$S/$M" "$V/$M" </dev/null && rclone copyto "$S/обложка.jpg" "$V/обложка.jpg" </dev/null || { echo "$n КОПИЯ НЕ СДЕЛАНА"; exit; }
rclone moveto "$S/обложка инста.jpg" "$V/обложка инста.jpg" </dev/null
rclone copyto r/$n/b.mp4 "$S/$M" </dev/null && rclone copyto ob/$n.jpg "$S/обложка.jpg" </dev/null
Z=$(rclone lsf "$S" --format ps </dev/null | tr '\n' '|'); echo "$n ГОТОВО $(stat -c %s r/$n/b.mp4) :: $Z"; rm -rf r/$n ) & while [ $(jobs -r | wc -l) -ge 3 ]; do sleep 1; done
done < ob/spisok.tsv; wait
'''
import sys; open('zam.sh','w').write(T.replace('__ARH__',sys.argv[1]))

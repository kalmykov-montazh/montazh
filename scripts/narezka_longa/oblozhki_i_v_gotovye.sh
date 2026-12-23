#!/bin/bash
# oblozhki_i_v_gotovye.sh — 23.12.2026. Новая обложка первыми 4 кадрами готовой нарезки и перенос из «На проверке» в «Готовые». Звук копируется как есть.
# Запуск через ves-bash.yml: ROLIKI="k02 p05"; ARH=obl27.tar; export ROLIKI ARH; . scripts/narezka_longa/oblozhki_i_v_gotovye.sh
# Архив с обложками <код>.jpg (и inst_<код>.jpg, если нужна опущенная) — «работа/Нарезки новый формат 18.12/sborka2312/». Старая версия уходит в «Старые версии/Нарезки до 23.12.2026»
B="montazh:Брокер"; W="$B/работа/Нарезки новый формат 18.12/sborka2312"; PR="$B/На проверке/Нарезки из лонгов 23.12"
(sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg) >/dev/null 2>&1; pip install -q --break-system-packages opencv-python-headless numpy >/dev/null 2>&1
for i in $(seq 40); do rclone copy "$W/$ARH" . 2>/dev/null; [ -f "$ARH" ] && break; sleep 10; done; mkdir -p ob; tar xf "$ARH" -C ob || { echo "НЕТ АРХИВА"; exit 1; }
delat(){ n=$1
  case $n in p*) G="Перезапуск провалов";; l*) G="Шортс 17 ловушек аренды";; m*) G="Шортс Медицина в Испании";; k*) G="Шортс Одна страна, два климата";; esac
  N=$(rclone lsf "$B/Готовые/Шортсы/$G" --dirs-only | grep "^${n:1} " | head -1); N=${N%/}; S="$PR/$N"; D="$B/Готовые/Шортсы/$G/$N"; [ -n "$N" ] || { echo "$n НЕТ ПАПКИ"; return; }
  M=$(rclone lsf "$S" | grep '^!!!.*mp4$' | head -1); [ -n "$M" ] || { echo "$n НЕТ РОЛИКА в $S"; return; }
  mkdir -p r/$n; rclone copyto "$S/$M" r/$n/a.mp4
  ffmpeg -v error -y -i r/$n/a.mp4 -i ob/$n.jpg -filter_complex "[1]scale=1080:1920,setsar=1[o];[0][o]overlay=enable='lt(n,4)',format=yuv420p" -map 0:a -c:a copy -c:v libx264 -preset medium -crf 17 -maxrate 12000k -bufsize 24000k -x264-params aq-mode=3 -movflags +faststart r/$n/b.mp4 </dev/null
  python3 - $n <<'P' || { echo "$n НЕ СДАН, проверка не прошла"; return; }
import sys,cv2,numpy as np,subprocess
n=sys.argv[1]; p=f'r/{n}/'; md=lambda f:subprocess.run(['ffmpeg','-v','error','-i',f,'-map','0:a','-c','copy','-f','md5','-'],capture_output=True,text=True).stdout
def fr(f):
    c=cv2.VideoCapture(f); k=[]; 
    for i in range(9): k.append(cv2.resize(c.read()[1],(270,480)).astype(float))
    return k,int(c.get(7)),c.get(3),c.get(4)
A,na,_,_=fr(p+'a.mp4'); X,nb,w,h=fr(p+'b.mp4'); o=cv2.resize(cv2.imread(f'ob/{n}.jpg'),(270,480)).astype(float); e=lambda a,b:round(float(np.abs(a-b).mean()),1)
r=[e(X[0],o),e(X[3],o),e(X[4],A[4]),e(X[8],A[8])]; ok=na==nb and (w,h)==(1080,1920) and md(p+'a.mp4')==md(p+'b.mp4')!='' and r[0]<7 and r[1]<7 and r[2]<5 and r[3]<5
print(n,'кадров',na,nb,'обложка',r[:2],'дальше',r[2:],'звук тот же',md(p+'a.mp4')==md(p+'b.mp4'),'ОК' if ok else 'БРАК'); sys.exit(not ok)
P
  grep -a -c -E "AI_Generated|SEFH|SEFT|c2pa|jumb" r/$n/b.mp4 | sed "s/^/$n меток /"
  rclone copyto r/$n/b.mp4 "$S/$M" && rclone copyto ob/$n.jpg "$S/обложка.jpg" || return
  rclone deletefile "$S/обложка инста.jpg" 2>/dev/null; [ -f ob/inst_$n.jpg ] && rclone copyto ob/inst_$n.jpg "$S/обложка инста.jpg"
  rclone copyto r/$n/b.mp4 "$W/$n.mp4"
  rclone move "$D" "$B/Старые версии/Нарезки до 23.12.2026/$G/$N" && rclone move "$S" "$D" --delete-empty-src-dirs; rclone rmdir "$S" 2>/dev/null; rclone rmdir "$D" 2>/dev/null
  Z=$(rclone lsf "$D" --format sp | tr '\n' '|'); [ "$(rclone size "$D/$M" --json | python3 -c 'import json,sys;print(json.load(sys.stdin)["bytes"])')" = "$(stat -c %s r/$n/b.mp4)" ] && echo "$n В ГОТОВЫХ: $N :: $Z" || echo "$n РАЗМЕР НЕ СОШЁЛСЯ $Z"; rm -rf r/$n; }
export -f delat; export B W PR; echo $ROLIKI | tr ' ' '\n' | xargs -P 2 -I{} bash -c 'delat {}'

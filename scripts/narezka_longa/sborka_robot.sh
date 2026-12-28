#!/bin/bash
# Сборка нарезок целиком на роботе GitHub (ves-bash.yml), 22.12.2026. Перед запуском строка: ROLIKI="p01 p31 …". С 23.12.2026: проверка sostav_narezka.py, без неё ролик не сдавать; итог в sborka2312, брак — в sborka2312/не прошёл
# Конфиги — primery/konfigi_23.12, исходники — Диск «работа/Нарезки новый формат 18.12». Итог: Диск «работа/…/sborka2312/<ролик>.mp4», в pics/k лёгкая копия, лист кадров и звук.
S=$PWD/scripts; N=$S/narezka_longa; B="montazh:Брокер"; W="$B/работа/Нарезки новый формат 18.12"; H=/home/claude
(sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg) >/dev/null 2>&1
pip install -q --break-system-packages opencv-python-headless numpy pillow ai-edge-litert >/dev/null 2>&1
sudo mkdir -p $H /mnt/user-data/uploads; sudo chown $USER $H /mnt/user-data/uploads; mkdir -p pics/k $H/bank/skr $H/{repo,p3,p4/plashki,nz/karty,nz/foto,w/e,r,tools,kl,s} /tmp/mp/mediapipe/modules/selfie_segmentation
rclone copy "$B/скрипты/Нарезка из лонга — новый формат/resursy.zip" $H/; (cd $H && unzip -qo resursy.zip); X=$H/resursy
cp -r $X/fonts $H/repo/; cp $X/tools/yunet.onnx $H/tools/; cp $X/selfie_segmentation.tflite /tmp/mp/mediapipe/modules/selfie_segmentation/; cp $X/p3/* $H/p3/; cp -r $X/p4/* $H/p4/
cp $S/montazh97/p4/plashki/* $H/p4/plashki/; cp -r $S/montazh97/p4/plashki_ves $H/p4/; for f in $S/plashki_muse/png/*.png; do cp $f $H/p4/plashki/plashka_new_$(basename $f); done; cp $S/plashki_muse/spisok.json $H/p4/plashki/
cp $S/montazh97/bank_skr/*.png $H/bank/skr/; cp $N/foto/* $H/nz/foto/; for f in $H/nz/foto/*.jpg; do [ -f "${f%.jpg}.png" ] || cp "$f" "${f%.jpg}.png"; done; cp $N/koncovki/* $H/w/e/; python3 -c "
from PIL import Image;import glob,os
for f in glob.glob('$N/karty/*.webp'): Image.open(f).save('$H/nz/karty/'+os.path.basename(f)[:-4]+'png')"
curl -sSL -o $H/tools/df https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-x86_64-unknown-linux-musl; chmod +x $H/tools/df
K="/mnt/user-data/uploads/Монтаж!/Брокер/работа/Нарезки новый формат 18.12/kamera"; mkdir -p "$K"
G="$B/Готовые/Шортсы"
for n in $ROLIKI; do C=$N/primery/konfigi_23.12/$n.py; mkdir -p $H/s/$n $H/kl/$n; cp $C $H/s/$n/cfg.py; cp $N/primery/konfigi_23.12/$n.slova.json $H/s/$n/slova.json
  L=$(grep -o "L_[a-z0-9]*_mix" $C | head -1 | sed 's/_mix//')
  if [ $n = nm ]; then rclone copy "$W/shtraf_scr.mkv" $H/r/; ffmpeg -v error -y -i $H/r/shtraf_scr.mkv -ac 1 -ar 48000 $H/r/L_nm.wav; rclone copyto "$W/shtraf_cam30.mp4" $H/w/sh30.mp4; cp $H/w/e/16.mp4 $H/w/e16.mp4; fi   # «Украинские номера»: свой отрезок лонга
  if [ ! -f $H/r/${L}_mix.wav ]; then { [ -f $H/r/$L.wav ] || { rclone copy "$W/razbor/$L.m4a" $H/r/ && ffmpeg -v error -y -i $H/r/$L.m4a -ac 1 -ar 48000 $H/r/$L.wav; }; } && $H/tools/df -D -a 12 -o $H/r/out $H/r/$L.wav 2>/dev/null && mv $H/r/out/$L.wav $H/r/${L}_clean.wav && python3 $N/mix.py $L; fi
  [ $n = nm ] || rclone copy "$W/kamera/$(basename "$(grep '^cam=' $C | cut -d"'" -f2)")" "$K"
  case $n in nm) Q="$G/Шортс Штрафы 15 законов";; p*) Q="$G/Перезапуск провалов";; l*) Q="$G/Шортс 17 ловушек аренды";; m*) Q="$G/Шортс Медицина в Испании";; k*) Q="$G/Шортс Одна страна, два климата";; esac
  D="$Q/$(rclone lsf "$Q" --dirs-only | grep "^$([ $n = nm ] && echo 06 || echo ${n:1}) " | head -1)"; [ $n = p01 ] && D="$B/К публикации/306 01 Опоздали с продлением ВНЖ"
  echo "$D" > $H/s/$n/papka; rclone copy "$D" $H/kl/$n --include "обложка.jpg"; mv $H/kl/$n/обложка.jpg $H/kl/$n/cover.png; [ -f $H/kl/$n/cover.png ] || echo "НЕТ ОБЛОЖКИ $n $D"
done
sob(){ n=$1; cd $N; python3 narezka.py $H/s/$n/cfg.py > $H/s/$n/log 2>&1 || { echo "ОШИБКА $n"; tail -3 $H/s/$n/log; return; }; tail -1 $H/s/$n/log
  python3 sostav_narezka.py $H/s/$n > $H/s/$n/sostav.txt 2>&1; SK=$?; cat $H/s/$n/sostav.txt; cat $H/s/$n/log $H/s/$n/sostav.txt > $P/$n.log.txt
  if [ $SK -ne 0 ]; then rclone copyto $H/s/$n/final.mp4 "$W/sborka2312/не прошёл/$n.mp4"; rclone copyto $P/$n.log.txt "$W/sborka2312/не прошёл/$n.txt"; echo "НЕ СДАВАТЬ $n"; return; fi
  # готовый и проверенный — сразу папкой в «На проверке» с обложкой, описанием и плейлистом из старой папки (Евгений 23.12.2026 02:54)
  D=$(cat $H/s/$n/papka); Z="$B/На проверке/Нарезки из лонгов 23.12/$(basename "$D")"; M=$(rclone lsf "$D" | grep '^!!!.*mp4$' | head -1); [ -n "$M" ] || M="!!! $(basename "$D").mp4"
  rclone copyto $H/s/$n/final.mp4 "$Z/$M"; rclone copy "$D" "$Z" --include "обложка*.jpg" --include "упаковка.txt" --include "плейлист.txt"; bash $S/plejlist/na_disk.sh "${Z#montazh:}"
  F=$H/s/$n/final.mp4; rclone copyto $F "$W/sborka2312/$n.mp4"; cp $H/s/$n/times.json $P/$n.json; bash $S/legkaya_kopiya.sh $F $P/$n.mp4 >/dev/null; ffmpeg -v error -y -i $F -vn -ac 1 -c:a libopus -b:a 64k $P/$n.opus; ffmpeg -v error -y -i $F -vf "fps=1,scale=216:-2,tile=9x5" -frames:v 1 $P/$n.jpg; }
P=$PWD/pics/k; export -f sob; export N H S W P B
echo $ROLIKI | tr ' ' '\n' | xargs -P 2 -I{} bash -c 'sob {}'
# сверка: GigaAM по готовому звуку
cd $P/../..; pip install -q --break-system-packages "onnx-asr[cpu,hub]" >/dev/null 2>&1
cat > sv.py <<'Q'
import glob,subprocess,numpy as np,onnx_asr,json
g=onnx_asr.load_model('gigaam-v3-rnnt').with_timestamps()
for f in sorted(glob.glob('pics/k/*.opus')):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32); T=json.load(open(f[:-5]+'.json')); o=''
    for a,b,t in T['P']+[(T['TE'],T['TT'],'концовка')]:
        q=g.recognize(x[max(0,int((a-.05)*16000)):int((b+.08)*16000)],sample_rate=16000); o+=f"{a:.1f} {''.join(q.tokens).replace('▁',' ').strip()} || {t}\n"
    open(f[:-5]+'.txt','w').write(o)
Q
python3 sv.py 2>&1 | grep -v -i "warn\|fetch" | tail -3
rclone copy $P "$W/sborka2312/kopii"; rm -rf pics/k/*; ls $H/s

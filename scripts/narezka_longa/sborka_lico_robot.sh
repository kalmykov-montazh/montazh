#!/bin/bash
# Сборка нарезок в виде «лицо во весь экран» целиком на роботе GitHub (ves-bash.yml), 27.12.2026. Перед запуском строка: ROLIKI="k06 p31 …"; KUDA="имя папки в «На проверке»"
# Настройки — primery/konfigi_26.12/<код>.py и .slova.json (время в секундах лонга, crop=(x,y) — где вырезать 1388x778 из камеры, okno=… — лицо в рамке). Исходники — Диск «работа/Нарезки новый формат 18.12».
# Итог: Диск «На проверке/$KUDA/<папка из Готовых>» с обложкой, упаковкой и плейлистом; листы кадров и сверка звука — «работа/…/sborka2712». Ролик без «СОСТАВ … ОК» не сдаётся.
S=$PWD/scripts; N=$S/narezka_longa; B="montazh:Брокер"; W="$B/работа/Нарезки новый формат 18.12"; H=/home/claude; G="$B/Готовые/Шортсы"; KUDA=${KUDA:-Нарезки НОВЫЙ ВИД 27.12}
command -v ffmpeg >/dev/null || (sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg) >/dev/null 2>&1
pip install -q --break-system-packages opencv-python-headless numpy pillow ai-edge-litert "onnx-asr[cpu,hub]" faster-whisper >/dev/null 2>&1
sudo mkdir -p $H; sudo chown $USER $H; mkdir -p $H/{repo,p3,p4/plashki,nz/karty,nz/foto,w/e,r,tools,s} /tmp/mp/mediapipe/modules/selfie_segmentation k
rclone copy "$B/скрипты/Нарезка из лонга — новый формат/resursy.zip" $H/; (cd $H && unzip -qo resursy.zip); X=$H/resursy
cp -r $X/fonts $H/repo/; cp $X/tools/yunet.onnx $H/tools/; cp $X/selfie_segmentation.tflite /tmp/mp/mediapipe/modules/selfie_segmentation/; cp $X/p3/* $H/p3/; cp -r $X/p4/* $H/p4/
cp $S/montazh97/p4/plashki/* $H/p4/plashki/; cp -r $S/montazh97/p4/plashki_ves $H/p4/; for f in $S/plashki_muse/png/*.png; do cp $f $H/p4/plashki/plashka_new_$(basename $f); done; cp $S/plashki_muse/spisok.json $H/p4/plashki/; cp $N/foto/* $H/nz/foto/; cp $N/koncovki/* $H/w/e/; cp $H/w/e/16.mp4 $H/w/e16.mp4
curl -sSL -o $H/tools/df https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-x86_64-unknown-linux-musl; chmod +x $H/tools/df
for n in $ROLIKI; do C=$N/primery/konfigi_26.12/$n.py; Z=$H/s/$n; mkdir -p $Z; cp $C $Z/cfg.py; cp ${C%.py}.slova.json $Z/slova.json
  L=$(grep -o "L_[a-z0-9]*_mix" $C | head -1 | sed 's/_mix//')
  if [ ! -f $H/r/${L}_mix.wav ]; then
    if [ $n = nm ]; then rclone copy "$W/shtraf_scr.mkv" $H/r/; ffmpeg -v error -y -i $H/r/shtraf_scr.mkv -ac 1 -ar 48000 $H/r/L_nm.wav; else rclone copy "$W/razbor" $H/r/ --include "$L.*"; ffmpeg -v error -y -i "$(ls $H/r/$L.m4a $H/r/$L.flac 2>/dev/null | head -1)" -ac 1 -ar 48000 $H/r/$L.wav; fi
    $H/tools/df -D -a 12 -o $H/r/out $H/r/$L.wav 2>/dev/null; mv $H/r/out/$L.wav $H/r/${L}_clean.wav; python3 $N/mix.py $L; fi
  if grep -q '^okno' $C; then rclone copyto "$W/kamera/okno_$n.mp4" $Z/cam.mp4
  else V="$W/kamera/$n.mp4"; [ $n = nm ] && V="$W/shtraf_cam30.mp4"; rclone copyto "$V" k/$n.mp4; q=$(grep '^crop' $C | tr -dc '0-9,' | tr ',' ':'); ffmpeg -v error -y -i k/$n.mp4 -vf "crop=1388:778:$q" -an -c:v libx264 -preset veryfast -crf 10 $Z/crop.mp4; python3 $S/long/otd.py 0 $(ffprobe -v error -show_entries format=duration -of csv=p=0 $Z/crop.mp4) $Z/cam.mp4 $Z/crop.mp4; rm -f k/$n.mp4 $Z/crop.mp4; fi
  case $n in val) Q="$G/Шортс Валенсия для переезда";; nm) Q="$G/Шортс Штрафы 15 законов";; p*) Q="$G/Перезапуск провалов";; l*) Q="$G/Шортс 17 ловушек аренды";; m*) Q="$G/Шортс Медицина в Испании";; k*) Q="$G/Шортс Одна страна, два климата";; esac
  D="$Q/$(rclone lsf "$Q" --dirs-only | grep "^$([ $n = nm ] && echo 06 || { [ $n = val ] && echo 15 || echo ${n:1}; }) " | head -1)"; echo "${D%/}" > $Z/papka
  rclone copyto "${D%/}/обложка.jpg" $Z/cover.png; [ -f $Z/cover.png ] || echo "НЕТ ОБЛОЖКИ $n $D"
done
P=$PWD/itog; mkdir -p $P
sob(){ n=$1; cd $N; Z=$H/s/$n; python3 narezka.py $Z/cfg.py > $Z/log 2>&1 || { echo "ОШИБКА $n"; tail -4 $Z/log; return; }
  python3 sostav_narezka.py $Z > $Z/sostav.txt 2>&1; SK=$?; tail -1 $Z/sostav.txt; cat $Z/log $Z/sostav.txt > $P/$n.log.txt; F=$Z/final.mp4; ffmpeg -v error -y -i $F -vf "fps=1/2,scale=216:-2,tile=9x7" -frames:v 1 $P/$n.jpg; ffmpeg -v error -y -i $F -vn -ac 1 -ar 16000 $Z/a16.wav
  [ $SK -eq 0 ] || { echo "НЕ СДАВАТЬ $n"; return; }
  D=$(cat $Z/papka); O="$B/На проверке/$KUDA/$(basename "$D")"; M=$(rclone lsf "$D" | grep '^!!!.*mp4$' | head -1); [ -n "$M" ] || M="!!! $(basename "$D").mp4"
  rclone copyto $F "$O/$M" && rclone copyto $Z/cover.png "$O/обложка.jpg"; rclone copy "$D" "$O" --include "упаковка.txt" --include "плейлист.txt" --include "НЕ РАНЬШЕ*"; bash $S/plejlist/na_disk.sh "${O#montazh:}"; echo "$n $(stat -c %s $F) = $(rclone lsf --format s "$O/$M")"; }
export -f sob; export N H S W P B KUDA
echo $ROLIKI | tr ' ' '\n' | xargs -P 2 -I{} bash -c 'sob {}'
cat > sv.py <<'Q'
import glob,wave,numpy as np,onnx_asr,json,re,os
from faster_whisper import WhisperModel
g=onnx_asr.load_model('gigaam-v3-rnnt'); m=WhisperModel('large-v3',compute_type='int8'); n=lambda s:re.sub(r'[^а-яa-z0-9 ]','',s.lower().replace('ё','е'))
for f in sorted(glob.glob('/home/claude/s/*/a16.wav')):
    k=f.split('/')[-2]; w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; T=json.load(open(f.replace('a16.wav','times.json'))); E=T['TE']; z=np.zeros(4800,np.float32)
    G=lambda a,b:g.recognize(np.concatenate([z,x[int(max(0,a)*16000):int(b*16000)],z]),sample_rate=16000); H=lambda a,b:' '.join(s.text.strip() for s in m.transcribe(np.concatenate([z,x[int(max(0,a)*16000):int(b*16000)],z]),language='ru',condition_on_previous_text=False)[0])
    print(k,'НАЧАЛО',' '.join(G(0,5).split()[:7]),'||',' '.join(H(0,5).split()[:7])); print(k,'КОНЕЦ',' '.join(G(E-4,E+.1).split()[-6:]),'||',' '.join(H(E-4,E+.1).split()[-6:]),'| ДАЛЬШЕ',G(E-.05,T['TT']))
    open(f'itog/{k}.txt','w').write('\n'.join(G(a,a+20) for a in np.arange(0,E,20)))
Q
python3 sv.py 2>&1 | grep -E "НАЧАЛО|КОНЕЦ|Error"
rclone copy $P "$W/sborka2712"

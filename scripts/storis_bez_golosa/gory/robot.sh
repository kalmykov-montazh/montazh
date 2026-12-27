# Запуск: ves-bash.yml, код = bash scripts/storis_bez_golosa/gory/robot.sh [key для просмотра]
bash scripts/bez_apt.sh >/dev/null 2>&1; H=$PWD; B="montazh:Брокер"; S="$B/Сырые/00 СЮДА ВСЁ 27.12"; S2="$B/Сырые/Без голоса/Гарби 27.12"
pip install -q pillow; mkdir -p w/v; cd w
for n in $(python3 -c "import sys;sys.path.insert(0,'$H/scripts/storis_bez_golosa/gory');import gory;print(*gory.FILES)"); do rclone copyto "$S/$n.mp4" v/$n.mp4 -q || rclone copyto "$S2/$n.mp4" v/$n.mp4 -q; done
rclone copyto "$B/Посты/Фото/20261227_175935.jpg" v/nebo.jpg -q; ls v
python3 "$H/scripts/storis_bez_golosa/gory/gory.py" || exit 1
P1="$B/На проверке/ГОРЫ 1 Больше меня с собой не бери"; P2="$B/На проверке/ГОРЫ 2 Коты на краю обрыва"; ST="$B/Готовые/Сторис/Гарби 27.12"
rclone copyto rolik1.mp4 "$P1/БЕЗ МУЗЫКИ - Больше меня с собой не бери.mp4"; rclone copyto rolik1.jpg "$P1/обложка.jpg"; rclone copyto "$H/scripts/storis_bez_golosa/gory/upakovka1.txt" "$P1/упаковка.txt"
rclone copyto rolik2.mp4 "$P2/БЕЗ МУЗЫКИ - Коты на краю обрыва.mp4"; rclone copyto rolik2.jpg "$P2/обложка.jpg"; rclone copyto "$H/scripts/storis_bez_golosa/gory/upakovka2.txt" "$P2/упаковка.txt"
for f in Сторис*.mp4; do rclone copyto "$f" "$ST/$f"; done
mkdir -p "$H/pics"; for f in rolik1 rolik2 "Сторис 1 Едем в горы" "Сторис 2 Порт и море" "Сторис 3 Коты на скале" "Сторис 4 Скалолазы" "Сторис 5 Не бери меня" "Сторис 6 Закат"; do i=$((i+1)); echo "$f $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$f.mp4")"; ffmpeg -nostdin -v error -y -i "$f.mp4" -vf "fps=1,scale=216:-2,tile=9x2" -frames:v 1 "$H/pics/$i.jpg"; done
ffmpeg -nostdin -v error -y -i rolik1.mp4 -vf scale=540:-2 -crf 28 "$H/pics/r1.mp4"; ffmpeg -nostdin -v error -y -i rolik2.mp4 -vf scale=540:-2 -crf 28 "$H/pics/r2.mp4"; cp rolik1.jpg rolik2.jpg "$H/pics/"
rclone lsf "$ST"; rclone lsf "$P1"

# Запуск: ves-bash.yml, код = bash scripts/storis_bez_golosa/gory/robot.sh [key для просмотра]
bash scripts/bez_apt.sh >/dev/null 2>&1; H=$PWD; G="$H/scripts/storis_bez_golosa/gory"; B="montazh:Брокер"; S="$B/Сырые/Без голоса/Гарби 27.12"; U="$B/На удаление/Гарби, прежние версии 27.12"
pip install -q pillow; mkdir -p w/v; cd w
for n in $(python3 -c "import sys;sys.path.insert(0,'$G');import gory;print(*gory.FILES)"); do rclone copyto "$S/$n.mp4" v/$n.mp4 -q || exit 1; done
python3 "$G/gory.py" || exit 1
N="$B/На проверке"; ST="$B/Готовые/Сторис/Гарби 27.12"
rclone move "$N/ГОРЫ 1 Больше меня с собой не бери" "$U/ролик 1" -q; rclone rmdir "$N/ГОРЫ 1 Больше меня с собой не бери"
rclone moveto "$ST/Сторис 5 Не бери меня.mp4" "$U/Сторис 5 Не бери меня.mp4"; rclone moveto "$ST/Сторис 4 Скалолазы.mp4" "$U/Сторис 4 Скалолазы.mp4"
kladi(){ rclone copyto rolik$1.mp4 "$N/ГОРЫ $1 $2/БЕЗ МУЗЫКИ - $2.mp4"; rclone copyto rolik$1.jpg "$N/ГОРЫ $1 $2/обложка.jpg"; rclone copyto "$G/upakovka$1.txt" "$N/ГОРЫ $1 $2/упаковка.txt"; bash "$H/scripts/plejlist/na_disk.sh" "${N#montazh:}/ГОРЫ $1 $2"; }
kladi 1 "Скалы с очков"; kladi 3 "Скалолазы"; kladi 4 "Дорога в горы"; kladi 5 "Вид и закат"
for f in Сторис*.mp4; do rclone copyto "$f" "$ST/$f"; done
mkdir -p "$H/pics"; for i in 1 3 4 5; do echo "rolik$i $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 rolik$i.mp4)"; ffmpeg -nostdin -v error -y -i rolik$i.mp4 -vf "fps=1,scale=180:-2,tile=12x5" -frames:v 1 "$H/pics/$i.jpg"; ffmpeg -nostdin -v error -y -i rolik$i.mp4 -vf scale=540:-2 -crf 29 "$H/pics/r$i.mp4"; done
ffmpeg -nostdin -v error -y -i "Сторис 5 Скалы.mp4" -vf "fps=1,scale=180:-2,tile=12x1" -frames:v 1 "$H/pics/s5.jpg"
rclone lsf "$N" --include 'ГОРЫ*/**' -R; rclone lsf "$ST"

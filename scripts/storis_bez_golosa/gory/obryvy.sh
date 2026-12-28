# Запуск: ves-bash.yml, код = bash scripts/storis_bez_golosa/gory/obryvy.sh [key для просмотра]
bash scripts/bez_apt.sh >/dev/null 2>&1; H=$PWD; G="$H/scripts/storis_bez_golosa/gory"; B="montazh:Брокер"; S="$B/Сырые/Без голоса/Гарби 27.12"
pip install -q pillow; mkdir -p w/v pics; cd w
for n in $(python3 -c "import sys;sys.path.insert(0,'$G');import obryvy;print(*obryvy.FILES)"); do rclone copyto "$S/$n.mp4" v/$n.mp4 -q || exit 1; done
odin(){ mkdir -p r$1; cd r$1; ln -sfn ../v v; python3 "$G/obryvy.py" $1 || echo "СБОЙ $1"; }; export -f odin; export G
printf '%s\n' 6 7 8 9 10 | xargs -P2 -I{} bash -c 'odin {}'
N="$B/На проверке"
kladi(){ [ -s r$1/rolik$1.mp4 ] || return; rclone copyto r$1/rolik$1.mp4 "$N/ГОРЫ $1 $2/БЕЗ МУЗЫКИ - $2.mp4"; rclone copyto r$1/rolik$1.jpg "$N/ГОРЫ $1 $2/обложка.jpg"; rclone copyto "$G/upakovka$1.txt" "$N/ГОРЫ $1 $2/упаковка.txt"; bash "$H/scripts/plejlist/na_disk.sh" "${N#montazh:}/ГОРЫ $1 $2"
 echo "rolik$1 $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 r$1/rolik$1.mp4)"; ffmpeg -nostdin -v error -y -i r$1/rolik$1.mp4 -vf "fps=1,scale=180:-2,tile=12x8" -frames:v 1 "$H/pics/$1.jpg"; }
kladi 6 "Иди за мной"; kladi 7 "Край"; kladi 8 "По камням"; kladi 9 "Пошли со мной"; kladi 10 "Одним дублем"
ffmpeg -nostdin -v error -y -i r9/rolik9.mp4 -t 5.6 -vf "fps=5,crop=560:360:60:820,scale=280:-2,tile=6x5" -frames:v 1 "$H/pics/nomer.jpg"
rclone lsf "$N" --include 'ГОРЫ*/**' -R | sort

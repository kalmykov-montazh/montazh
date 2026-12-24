# Запуск на GitHub (ves-bash.yml): код = bash scripts/storis_bez_golosa/robot.sh
set -e
B="ves:Монтаж!/Брокер"; P="$B/На проверке/ЖИЗНЬ Статуя пожала руку"; S="$B/Готовые/Сторис/Статуя у мэрии 24.12"; O="$B/На удаление/Статуя, прежние версии 24.12"
H=$PWD; pip install -q opencv-python-headless pillow numpy 2>/dev/null || pip install -q --break-system-packages opencv-python-headless pillow numpy
command -v ffmpeg >/dev/null || { sudo apt-get update -qq >/dev/null 2>&1; sudo apt-get install -y -qq ffmpeg >/dev/null 2>&1; } || true
command -v ffmpeg >/dev/null || bash "$H/scripts/bez_apt.sh"
mkdir -p w; cd w
rclone copyto "$P/20261212_220256.mp4" syroy.mp4
rclone copyto "$B/Вставки/Музыка FreePD/upbeat - Be Chillin.mp3" muzyka.mp3
python3 "$H/scripts/storis_bez_golosa/storis_i_rolik.py"
for f in rolik*.mp4 Сторис*.mp4; do echo "$f $(stat -c %s "$f") $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f") меток: $(grep -c -a -E 'AI_Generated|SEFH|SEFT|c2pa|jumb' "$f" || true)"; done
for f in rolik*.mp4; do ffmpeg -nostdin -hide_banner -i "$f" -vn -af volumedetect -f null - 2>&1 | grep mean_v || true; done
# прежние версии убрать, новые положить
for f in "!!! ЖИЗНЬ Статуя пожала руку.mp4" "вариант 2, другая музыка/Статуя, вариант 2.mp4" "обложка.jpg" "_музыка.txt"; do rclone moveto "$P/$f" "$O/$f" || true; done
rclone rmdir "$P/вариант 2, другая музыка" || true
for f in Сторис*.mp4; do rclone moveto "$S/$f" "$O/$f" || true; rclone copyto "$f" "$S/$f"; done
rclone copyto rolik_bez_muzyki.mp4 "$P/1 БЕЗ МУЗЫКИ - Статуя пожала руку.mp4"
rclone copyto rolik_s_muzykoy.mp4 "$P/2 С МУЗЫКОЙ - для X и Bluesky.mp4"
rclone copyto обложка.jpg "$P/обложка.jpg"
echo ---; rclone lsf -R --format ps "$P"; echo ---; rclone lsf -R --format ps "$S"
cp обложка.jpg "$H/pics/"; ffmpeg -nostdin -v error -y -i rolik_bez_muzyki.mp4 -vf "fps=1,scale=300:-2,tile=7x3" -frames:v 1 "$H/pics/rolik.jpg"
ffmpeg -nostdin -v error -y -ss 10.5 -i rolik_bez_muzyki.mp4 -frames:v 1 -vf scale=720:-2 "$H/pics/plashka.jpg"

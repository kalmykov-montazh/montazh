set +e; R=$PWD; mkdir -p pics k bank covers; B="montazh:Брокер"; S="$B/работа/Перемонтаж исходники/сырые 27.12"
for q in 1 2 3; do sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null 2>&1 && break; done; pip install -q --break-system-packages "numpy<3" opencv-python-headless pillow 2>&1 | tail -1
rclone copyto "$B/Куски/СК2 02 Гибридная аренда.mp4" k/sk.mp4; rclone copyto "$B/работа/66 Эвакуатор (из TikTok 20.08)/66 из TikTok.mp4" k/tt.mp4
for n in 20250818_160751 20250818_161540 20250818_163542 20250818_164543 20250819_000747; do rclone copyto "$B/Архив Google Фото/2025/08/$n.mp4" k/$n.mp4; done
(for x in evak gib; do timeout 2400 python3 scripts/montazh97/peremontazh/syrye_27_12.py $x; ls -la $x.mp4; done) > pics/log.txt 2>&1
rclone copyto evak.mp4 "$S/evak.mp4"; rclone copyto gib.mp4 "$S/gib.mp4"
for n in 66 h1 k5; do ffmpeg -v error -y -f lavfi -i "color=0x1060ff:s=1080x1920" -frames:v 1 covers/cover_$n.png; done
tar cf dop_2712.tar bank covers; rclone copyto dop_2712.tar "$B/работа/Перемонтаж исходники/набор/dop_2712.tar"
for x in evak gib; do ffmpeg -v error -y -i $x.mp4 -vf "fps=1/3,scale=150:-2,tile=14x2" -frames:v 1 -q:v 4 pics/$x.jpg; done
rclone lsf "$B/Хуки/Концовки" > pics/konc.txt; rclone lsf "$B/работа/Перемонтаж исходники/набор" > pics/nab.txt; rclone lsl "$S" >> pics/log.txt

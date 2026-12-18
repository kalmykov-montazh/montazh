# raspo.sh N 'путь от папки Брокер' ... — распознать исходники подряд (ждёт конца сборки)
B='/mnt/user-data/uploads/Монтаж!/Брокер'; cd /home/claude; while pgrep -f all.py >/dev/null; do sleep 3; done
while [ $# -gt 1 ]; do ffmpeg -v error -y -i "$B/$2" -ac 1 -ar 16000 w/raw/$1.wav; python3 words.py w/raw/$1.wav > w/raw/$1.txt 2>&1; echo "$1 ok"; shift 2; done; echo ВСЁ

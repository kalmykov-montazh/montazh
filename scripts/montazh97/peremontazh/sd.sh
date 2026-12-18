# sd.sh N… — подготовить перенос и файлы (final.mp4 уже скачан в uploads)
cd /home/claude; U="/mnt/user-data/uploads/Монтаж!/Брокер/работа/Перемонтаж готовые"
for n in "$@"; do mkdir -p p3/v$n; cp "$U/$n/final.mp4" p3/v$n/; done
python3 sdacha.py "$*" "$@" > w/sd.json; date +%s > /mnt/user-data/outputs/mig/go.txt
python3 -c "
import json
for x in json.load(open('/home/claude/w/sd.json')): print(x['devicePath'].replace(chr(92),'/'))"

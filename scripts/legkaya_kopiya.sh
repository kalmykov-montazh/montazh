#!/bin/bash
# Лёгкая копия готового ролика для проверки в GPT-6.3 Astra (правило Евгения 22.12.2026). Предел загрузки 3,8 МБ.
# bash scripts/legkaya_kopiya.sh final.mp4 kopiya.mp4 [начало_с длина_с]   — последние два только для куска длинного ролика
set -e
IN="$1"; OUT="$2"; SS="${3:-0}"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
LEN="${4:-$(python3 -c "print($D-$SS)")}"
V=$(python3 -c "print(min(850,int(28000/$LEN-128)))")
if [ "$V" -lt 250 ]; then echo "СТОП: $LEN с, картинка будет мутной. Делите на куски до 70 с, нахлёст 2 с, резать в паузе"; exit 1; fi
ffmpeg -v error -y -ss "$SS" -t "$LEN" -i "$IN" -vf scale=720:-2 -c:v libx264 -b:v ${V}k -maxrate $((V*13/10))k -bufsize $((V*2))k -c:a aac -b:a 128k -movflags +faststart "$OUT"
S=$(stat -c %s "$OUT"); echo "$OUT: $((S/1024)) КБ, видео ${V}k"
[ "$S" -le 3900000 ] || { echo "СТОП: больше 3,8 МБ"; exit 1; }

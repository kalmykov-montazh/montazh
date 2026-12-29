#!/usr/bin/env bash
# skan_robot.sh <номер части> <всего частей> <файл со списком папок> — разбирает ролики на Диске, итог в «Брокер/работа/ТикТок копии/<папка>»
D="$(cd "$(dirname "$0")" && pwd)"; W="montazh:Брокер/работа/ТикТок копии"; i=0
while IFS= read -r P; do
  i=$((i+1)); [ $((i % $2)) = "$1" ] || continue
  P="${P%/}"; B="$(basename "$P")"
  rclone lsf "$W/$B/skan.json" 2>/dev/null | grep -q . && { echo "есть: $B"; continue; }
  rm -rf rolik itog; mkdir rolik; rclone copy "montazh:$P" rolik --include '!!!*.mp4' --include 'упаковка.txt'
  F="$(ls rolik/*.mp4 2>/dev/null | head -1)"; [ -n "$F" ] || { echo "НЕТ ВИДЕО: $B"; continue; }
  python3 "$D/skan.py" "$F" itog && cp rolik/упаковка.txt itog/ 2>/dev/null; rclone copy itog "$W/$B"
done < "$3"

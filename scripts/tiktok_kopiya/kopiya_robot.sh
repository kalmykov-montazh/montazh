#!/usr/bin/env bash
# kopiya_robot.sh <часть> <всего> <список папок> — по разбору skan.json делает «тикток.mp4» (если реклама запрещённая) и «тикток.json» с пометками и кладёт их в папку ролика
D="$(cd "$(dirname "$0")" && pwd)"; W="montazh:Брокер/работа/ТикТок копии"; i=0; KOD=0
rclone copy "$W/_концовки" konc
while IFS= read -r P; do
  i=$((i+1)); [ $((i % $2)) = "$1" ] || continue
  P="${P%/}"; B="$(basename "$P")"
  rclone lsf "montazh:$P/тикток.json" 2>/dev/null | grep -q . && [ -z "$ZANOVO" ] && { echo "есть: $B"; continue; }
  rm -rf rolik itog; mkdir rolik itog; rclone copy "$W/$B" itog --include skan.json --include resheno.txt; rclone copy "montazh:$P" rolik --include '!!!*.mp4' --include 'упаковка.txt'
  F="$(ls rolik/*.mp4 2>/dev/null | head -1)"; [ -n "$F" ] || { echo "НЕТ ВИДЕО: $B"; continue; }
  S="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F" | cut -d. -f1)"
  if [ "${S:-0}" -gt 240 ]; then   # лонг: в TikTok целиком не идёт, на нём разбор висел полчаса (30.12.2026)
    echo "ДЛИННЫЙ ${S} с, не разбираю: $B"; echo '{"brend": true, "partner": true, "ii": true, "video": false, "ne_stavit": true, "pochemu": "длиннее 4 минут", "plashki": []}' > itog/тикток.json
    rclone copyto itog/тикток.json "montazh:$P/тикток.json" || KOD=1; continue
  fi
  [ -s itog/skan.json ] || timeout 1200 python3 "$D/skan.py" "$F" itog || { echo "::error::не разобран: $B"; KOD=1; continue; }
  N="$(printf '%s' "$B" | cksum | cut -d' ' -f1)"; echo "=== $B"
  timeout 1200 python3 "$D/sdelat.py" "$F" itog/skan.json itog/tt.mp4 konc "$((N % 97))"; R=$?
  python3 "$D/pometka.py" itog $R || { echo "::error::пометки не вышли: $B"; KOD=1; continue; }
  if [ -s itog/tt.mp4 ] && [ $R = 0 ]; then python3 "$D/proverka_kopii.py" itog/tt.mp4 itog/skan.json itog/proverka.jpg; rclone copyto itog/tt.mp4 "montazh:$P/тикток.mp4" || { KOD=1; continue; }; fi
  rm -f itog/tt.mp4; rclone copy itog "$W/$B" --exclude 'тикток.json'; rclone copyto itog/тикток.json "montazh:$P/тикток.json" || KOD=1   # json последним: робот ждёт его
done < "$3"
exit $KOD

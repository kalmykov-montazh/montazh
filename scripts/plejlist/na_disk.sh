#!/bin/bash
# na_disk.sh "Брокер/На проверке/<папка>" — после выкладки ролика: есть ли на Диске «плейлист.txt» с верным ключом; нет — положить.
# Нужен rclone с «montazh:». Сборку никогда не роняет: не вышло — предупреждение
Z="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; D="$1"; T="$(mktemp -d)"
rclone copy "montazh:$D" "$T" --include "упаковка.txt" --include "плейлист.txt" 2>/dev/null
if [ ! -f "$T/упаковка.txt" ] && [ ! -f "$T/плейлист.txt" ]; then echo "::warning::плейлист: в «$D» нет упаковки, ключ подбирать не по чему"; exit 0; fi
O="$(python3 "$Z/plejlist.py" papka "$T" "$(basename "$D")")" || { echo "::warning::плейлист: проверка не сработала — $D"; exit 0; }
case "$O" in *"| верный |"*) echo "плейлист: $O";;
  *) rclone copyto "$T/плейлист.txt" "montazh:$D/плейлист.txt" && echo "::warning::плейлист: $O — проверить глазами: $(basename "$D")" || echo "::warning::плейлист НЕ ЛЁГ: $D";; esac
exit 0

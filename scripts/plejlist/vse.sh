#!/bin/bash
# vse.sh [pravit] — все ролики «Готовые», «На проверке», «К публикации»: у кого нет «плейлист.txt» или ключ, которого робот не знает.
# Без слова pravit только показывает. Зовёт scripts/ochered/sverka.sh перед раскладкой, запуск на GitHub (ves-bash.yml)
Z="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; T="$(mktemp -d)"
for r in "Готовые/Шортсы" "На проверке" "К публикации"; do
  mkdir -p "$T/$r"; rclone copy "montazh:Брокер/$r" "$T/$r" --include "упаковка.txt" --include "плейлист.txt" || { echo "ПЛЕЙЛИСТЫ НЕ ПРОВЕРЕНЫ: $r не читается"; exit 1; }
done
python3 - "$Z" "$T" "${1:-}" <<'P'
import sys, subprocess
from pathlib import Path
sys.path.insert(0, sys.argv[1]); import plejlist as p
T = Path(sys.argv[2]); n = b = 0
for u in sorted(T.rglob('упаковка.txt')):
    d = u.parent; n += 1; k, kak, bylo = p.papka(d)
    if kak == 'верный': continue
    b += 1; m = d.relative_to(T); s = ''
    if sys.argv[3] == 'pravit':
        s = ' → положил' if subprocess.run(['rclone', 'copyto', str(d / 'плейлист.txt'), f'montazh:Брокер/{m}/плейлист.txt']).returncode == 0 else ' → НЕ ЛЁГ'
    print(f"БЕЗ ВЕРНОГО ПЛЕЙЛИСТА: {m} | {bylo or 'файла нет'} | {k} ({kak}){s}")
print(f'ПЛЕЙЛИСТЫ: проверено {n}, без верного ключа {b}')
P

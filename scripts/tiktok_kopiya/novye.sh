#!/usr/bin/env bash
# novye.sh — папки роликов без «тикток.json»: сначала «К публикации», потом «Готовые» (до 30 за раз)
for K in "Брокер/К публикации" "Брокер/Готовые"; do
  rclone lsf "montazh:$K" -R --files-only --max-depth 4 --include '!!!*.mp4' --include 'тикток.json' | python3 -c "
import sys, os
v, g = [], set()
for l in sys.stdin.read().splitlines():
    d, f = os.path.split(l); (g.add(d) if f == 'тикток.json' else v.append(d))
k = sys.argv[1]; [print(k + '/' + d) for d in dict.fromkeys(v) if d and d not in g]" "$K"
done | head -30

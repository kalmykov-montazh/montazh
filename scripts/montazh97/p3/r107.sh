cd /home/claude/p3
python3 fromraw.py "/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/2026/06/20260628_120544_1.mp4" '[[23.6,52.88],[58.88,74.48],[117.84,141.76]]' o107.mp4 > as107.log 2>&1 && ./assemble.sh 107 >> as107.log 2>&1 && echo OK >> r107_done || echo FAIL >> r107_done

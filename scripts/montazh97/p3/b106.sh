cd /home/claude/p3
while [ ! -f rb97_done ]; do sleep 10; done
python3 fromraw.py "/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/2026/01/20260125_182436_1.mp4" '[[0.1,33.2],[39.6,71.4],[80.3,86.8]]' o106.mp4
echo ok > b106_done

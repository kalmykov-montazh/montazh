cd /home/claude/p3
while [ ! -f bases_done ]; do sleep 10; done
python3 fromraw.py "/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/2026/06/20260604_200154_1.mp4" '[[10.3,21.9],[28.2,80.0],[89.2,99.1]]' o105.mp4
while [ ! -f /home/claude/raw/tr_done ]; do sleep 10; done
echo ok > bases2_done

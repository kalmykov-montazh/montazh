cd /home/claude/p3
while [ ! -f fix100_done ]; do sleep 10; done
python3 fromraw.py "/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/2025/10/20251023_143733_1.mp4" '[[16.0,65.0],[98.75,102.6]]' o97.mp4
python3 verify.py o97.mp4 > verify97.txt
./assemble.sh 97
echo ok > fix97_done

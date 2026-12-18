cd /home/claude/p3
python3 fromraw.py "/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/2026/09/20260929_191224_1.mp4" '[[7.1,19.3],[24.6,38.4],[41.95,56.1]]' o101.mp4
./assemble.sh 101
python3 verify.py v101/out.mp4 > verify101.txt
echo ok > fix101_done

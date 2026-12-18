cd /home/claude/p3
python3 fromraw.py "/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/2026/01/20260125_182436_1.mp4" '[[0.1,33.2],[39.6,71.4],[80.3,86.8]]' o106.mp4 && ./assemble.sh 106 && echo "OK106raw" >> run3_done
for n in 100 102 104 106; do nice python3 fin3.py $n > fin3_$n.log 2>&1 && echo "OK2 $n" >> run3_done || echo "FAIL2 $n" >> run3_done; done

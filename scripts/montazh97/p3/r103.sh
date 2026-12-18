cd /home/claude/p3
python3 fromraw.py "/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/2026/07/20260707_115108_1.mp4" '[[12.0,15.7],[24.7,65.19,1]]' o103.mp4 > as103.log 2>&1 && ./assemble.sh 103 >> as103.log 2>&1 && python3 fin3.py 103 > fin3_103.log 2>&1 && echo OK103 >> run103_done || echo FAIL103 >> run103_done

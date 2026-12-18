cd /home/claude/p3
while [ ! -f asm_done ]; do sleep 10; done
python3 fromraw.py "/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/2025/12/20251214_222450_1.mp4" '[[15.0,48.1],[52.97,102.2]]' o100.mp4
for n in 97 100 101 102 103 104 105 106; do echo "== $n"; python3 verify.py o$n.mp4; done > verify_bases.txt
./assemble.sh 100
echo ok > fix100_done

cd /home/claude/p3
while [ ! -f fix97_done ]; do sleep 10; done
python3 fromraw.py "/mnt/user-data/uploads/Монтаж!/Брокер/Архив Google Фото/2026/01/20260103_184119_1.mp4" '[[18.78,84.0]]' o102.mp4
python3 verify.py o102.mp4 > verify102.txt
./assemble.sh 102
echo ok > fix102_done

cd /home/claude/p3
python3 fromraw.py /home/claude/b98/src.mp4 '[[5.75,48.45],[58.6,85.1]]' o98.mp4 > as98.log 2>&1 && ./assemble.sh 98 >> as98.log 2>&1 && echo "OK as98" >> run98_done || echo "FAIL as98" >> run98_done

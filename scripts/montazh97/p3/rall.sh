cd /home/claude/p3
while pgrep -f r103.sh >/dev/null; do sleep 5; done
for n in 98 97 99 100 101 102 104 105 106; do nice python3 fin3.py $n > fin3_$n.log 2>&1 && echo "OK $n" >> rall_done || echo "FAIL $n" >> rall_done; done

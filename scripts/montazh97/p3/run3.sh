cd /home/claude/p3
for n in 99 100 101 102 103 104 105 106; do nice python3 fin3.py $n > fin3_$n.log 2>&1 && echo "OK $n" >> run3_done || echo "FAIL $n" >> run3_done; done

cd /home/claude/p3
for n in 104 106; do ./assemble.sh $n > as$n.log 2>&1 && echo "OK as$n" >> run5_done || echo "FAIL as$n" >> run5_done; done
for n in 106 104 99 100 101 102 103 105; do nice python3 fin3.py $n > fin3_$n.log 2>&1 && echo "OK $n" >> run5_done || echo "FAIL $n" >> run5_done; done

cd /home/claude/p3
./assemble.sh 106 > as106.log 2>&1 && echo "OK as106" >> run4_done || echo "FAIL as106" >> run4_done
for n in 106 99 100 101 102 103 104 105; do nice python3 fin3.py $n > fin3_$n.log 2>&1 && echo "OK $n" >> run4_done || echo "FAIL $n" >> run4_done; done

cd /home/claude/p3
while ! grep -q "104" run3_done; do sleep 15; done
for n in 105 106; do nice python3 fin3.py $n > fin3_$n.log 2>&1 && echo "OK $n" >> run3_done || echo "FAIL $n" >> run3_done; done

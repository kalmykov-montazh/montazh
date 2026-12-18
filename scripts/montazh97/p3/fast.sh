n=$1; cd /home/claude/p3; python3 wcchunk.py v$n && WO=1 python3 stage1.py v$n && python3 stage2.py v$n && python3 compose.py v$n/cfg.json && echo "assembled $n"

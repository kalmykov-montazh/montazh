#!/bin/bash
# sob.sh id… — собрать ролики по два, лог km/log/<id>.txt
cd /home/claude; printf '%s\n' "$@" | xargs -P2 -I{} sh -c 'python3 nz/narezka.py kl/{}/cfg.py > km/log/{}.txt 2>&1'

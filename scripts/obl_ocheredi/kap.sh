# kap.sh <код> <4 метки снимков по порядку>
cd /home/claude/obl; c=$1; shift; F=(); for i in "$@"; do F+=("$(ls /tmp/claude-tool-results/*/mcp-claude-in-chrome-blob-*-$i-*.png)"); done; S=/home/claude/montazh/scripts/narezka_longa
k=0; for f in "${F[@]}"; do k=$((k+1)); convert "$f" -resize 960x540! /tmp/kq_$k.png; done; F=(/tmp/kq_1.png /tmp/kq_2.png /tmp/kq_3.png /tmp/kq_4.png)
python3 $S/obl_sobrat.py nov/$c.png "${F[@]}"; echo "$c $(python3 $S/../long/oblozhka/shirina.py nov/$c.png 2>&1|tail -1)"; python3 $(find $S/.. -name znak_shorts.py|head -1) nov/$c.png nov/${c}z.png

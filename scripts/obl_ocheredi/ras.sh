# ras.sh код сдвиг : картинка пришла 916×1717 — вернуть пропорции и обрезать сверху на <сдвиг>
Z=/home/claude/montazh/scripts; convert nov/$1.png -resize 1080x2024! -crop 1080x1920+0+$2 +repage nov/$1.png; echo "$1 $(python3 $Z/long/oblozhka/shirina.py nov/$1.png 2>&1|tail -1)"; python3 $(find $Z -name znak_shorts.py|head -1) nov/$1.png nov/$1z.png

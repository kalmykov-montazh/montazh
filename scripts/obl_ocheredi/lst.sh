# lst.sh коды… → /tmp/l.jpg
cd /home/claude/obl; A=(); for c in "$@"; do A+=(nov/${c}z.png); done; montage "${A[@]}" -tile ${#A[@]}x1 -resize 400x -geometry +3+0 -quality 88 /tmp/l.jpg

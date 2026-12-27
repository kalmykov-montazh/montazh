# sob.sh код высота(1717|1672) m1 m2 m3 m4 : сборка четвертей, пропорции, опустить надпись из-под знака KG, замер лица
Z=/home/claude/montazh/scripts/obl_ocheredi; cd /home/claude/obl; c=$1; h=$2; shift 2
bash $Z/kap.sh $c $1 $2 $3 $4 >/tmp/z_$c 2>/dev/null; [ $h = 1717 ] && bash $Z/ras.sh $c 0 >/tmp/z_$c 2>/dev/null
N=$(python3 - $c <<'P'
import cv2,sys
a=cv2.imread(f'nov/{sys.argv[1]}.png')[200:700,540:1050].astype(int); d=((a.max(2)<45).mean(1)>.12); i=[k for k in range(len(d)-12) if d[k:k+12].all()]
y=200+i[0] if i else 999; print(min(150,max(0,378-y)))
P
); [ $N -gt 6 ] && { python3 $Z/vniz.py $c $N; python3 $(find $Z/.. -name znak_shorts.py|head -1) nov/$c.png nov/${c}z.png; }
sed 's/  */ /g' /tmp/z_$c | tail -1; echo "$c опущено $N"

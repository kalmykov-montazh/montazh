# fin.sh коды: новая обложка первым кадром (если её ещё нет), проверка, сдача
cd /home/claude/sh
for n in "$@"; do while ! grep -q "^$n .*СОСТАВ" /tmp/kv.log || ! [ -e /home/claude/obl/nov/${n}z.png ]; do sleep 10; done
 cp /home/claude/obl/nov/${n}z.png /home/claude/obl/gpt/$n.png
 python3 -c "import cv2,sys;a,b=[cv2.imread(x) for x in sys.argv[1:]];sys.exit(0 if a is not None and a.shape==b.shape and cv2.absdiff(a,b).max()==0 else 1)" $n/cover.png /home/claude/obl/gpt/$n.png || { python3 obl.py $n >> $n/log 2>&1; bash prov.sh $n > $n/prov.log 2>&1; }
 if grep -q "СОСТАВ $n ОК" $n/prov.log; then bash sd.sh $n >> /tmp/sd.log 2>&1; echo "$n СДАЮ $(date +%H:%M)" >> /tmp/fin.log; else echo "$n СТОП $(grep СОСТАВ $n/prov.log|cut -c1-150)" >> /tmp/fin.log; fi; done

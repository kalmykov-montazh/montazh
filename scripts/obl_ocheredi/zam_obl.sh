# zam_obl.sh 328 329 … : новую обложку (nov/NNNz.png) в папку «К публикации» и в стоящие посты Blotato (YouTube, Instagram). Файл ролика, время и текст не трогает, старые обложки — в «Старые версии».
cd /home/claude/obl; P=/tmp/zo; rm -rf $P; mkdir -p $P; for n in "$@"; do convert nov/${n}z.png -resize 1080x1920! -quality 93 $P/$n.jpg; done
# обложки всё равно публичные, поэтому едут обычной временной веткой
B=tmp-obl-$(date +%H%M%S); (cd $P; git init -q; git checkout -q -b $B; git config user.name bot; git config user.email bot@x; git add -A; git commit -qm $B; git -c push.negotiate=false push -qf https://github.com/kalmykov-montazh/montazh $B) || exit 1
sed "s/@B@/$B/;s/@N@/$*/" zam_obl.py > /tmp/zam_run.py; bash /tmp/zapB.sh /tmp/zam_run.py

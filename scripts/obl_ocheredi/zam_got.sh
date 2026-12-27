# zam_got.sh g34 gwifi … : новая обложка (nov/<код>z.png) у ГОТОВЫХ роликов, ещё не стоящих в очереди: первые 4 кадра + обложка.jpg, звук копируется. Папки — spis.txt. Старое — «Старые версии/Обложки до формата 26.12»
Z0=$(cd "$(dirname "$0")" && pwd); cd /home/claude/obl; P=/tmp/zg_$1; rm -rf $P; mkdir -p $P
for n in "$@"; do convert nov/${n}z.png -resize 1080x1920! -quality 95 $P/$n.jpg; printf '%s\t%s\n' $n "Готовые/Шортсы/$(grep "^$n|" /tmp/spis.txt | cut -d'|' -f2)" >> $P/spisok.tsv; done
sed -i "s|Готовые/Шортсы/../../||" $P/spisok.tsv
B=tmp-obg-$(date +%H%M%S)-$1; (cd $P; git init -q; git checkout -q -b $B; git config user.name bot; git config user.email bot@x; git add -A; git commit -qm $B; git -c push.negotiate=false push -qf https://github.com/kalmykov-montazh/montazh $B 2>/dev/null) || exit 1
(mkdir -p $P.d; cd $P.d; python3 /home/claude/montazh/scripts/zamena_oblozhek.py x.tar)
python3 - $B $P <<'P'
import sys
s=open(sys.argv[2]+'.d/zam.sh').read(); L=s.split('\n'); i=[k for k,l in enumerate(L) if l.startswith('rclone copyto "$B/работа')][0]
L[i]='git clone -q --depth 1 -b %s https://github.com/$GITHUB_REPOSITORY ob || exit 1'%sys.argv[1]
s='\n'.join(L).replace('Смазанные обложки 23.12','Обложки до формата 26.12')
s=s.replace('spisok.tsv; wait','spisok.tsv; wait $(jobs -p)')
s=s.replace('while IFS=','exec > >(tee zg.log) 2>&1\nwhile IFS=',1)+'\nsleep 2; echo "::notice::$(grep -E "ГОТОВО|НЕ |НЕТ|БРАК" zg.log | cut -c1-120 | tr \'\\n\' \';\')"\n'
open(sys.argv[2]+'.sh','w').write('cd $GITHUB_WORKSPACE\n'+s)
P
sed -i 's/tee zg.log/tee zg.log pics\/zg.log/; s/^cd $GITHUB_WORKSPACE$/cd $GITHUB_WORKSPACE; mkdir -p pics/' $P.sh
O=/tmp/zgo_$(date +%H%M%S)_$1; bash $Z0/ves2.sh $P.sh $O 1500; grep -E "ГОТОВО|НЕ |НЕТ|БРАК" $O/pics/zg.log | cut -c1-110; echo "готово $(grep -c ГОТОВО $O/pics/zg.log) из $#"

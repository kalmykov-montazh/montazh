# zam_got.sh g34 gwifi … : новая обложка (nov/<код>z.png) у ГОТОВЫХ роликов, ещё не стоящих в очереди: первые 4 кадра + обложка.jpg, звук копируется. Папки — spis.txt. Старое — «Старые версии/Обложки до формата 26.12»
cd /home/claude/obl; P=/tmp/zg; rm -rf $P; mkdir -p $P
for n in "$@"; do convert nov/${n}z.png -resize 1080x1920! -quality 95 $P/$n.jpg; printf '%s\t%s\n' $n "Готовые/Шортсы/$(grep "^$n|" /tmp/spis.txt | cut -d'|' -f2)" >> $P/spisok.tsv; done
sed -i "s|Готовые/Шортсы/../../||" $P/spisok.tsv
B=tmp-obg-$(date +%H%M%S); (cd $P; git init -q; git checkout -q -b $B; git config user.name bot; git config user.email bot@x; git add -A; git commit -qm $B; git -c push.negotiate=false push -qf https://github.com/kalmykov-montazh/montazh $B 2>/dev/null) || exit 1
(cd /tmp; python3 /home/claude/montazh/scripts/zamena_oblozhek.py x.tar)
python3 - $B <<'P'
import sys
s=open('/tmp/zam.sh').read(); L=s.split('\n'); i=[k for k,l in enumerate(L) if l.startswith('rclone copyto "$B/работа')][0]
L[i]='git clone -q --depth 1 -b %s https://github.com/$GITHUB_REPOSITORY ob || exit 1'%sys.argv[1]
s='\n'.join(L).replace('Смазанные обложки 23.12','Обложки до формата 26.12')
s=s.replace('spisok.tsv; wait','spisok.tsv; wait $(jobs -p)')
s=s.replace('while IFS=','exec > >(tee zg.log) 2>&1\nwhile IFS=',1)+'\nsleep 2; echo "::notice::$(grep -E "ГОТОВО|НЕ |НЕТ|БРАК" zg.log | cut -c1-120 | tr \'\\n\' \';\')"\n'
open('/tmp/zam_g.sh','w').write('cd $GITHUB_WORKSPACE\n'+s)
P
cd /home/claude/montazh; gh api -X POST repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches -f ref=main -f "inputs[code]=$(base64 -w0 /tmp/zam_g.sh)" -f "inputs[key]=x"; sleep 8; r=$(gh run list -w ves-bash.yml -L 1 --json databaseId -q ".[0].databaseId"); echo $r >> /tmp/zg_runs; gh run watch $r --interval 10 >/dev/null 2>&1; j=$(gh api repos/kalmykov-montazh/montazh/actions/runs/$r/jobs -q '.jobs[0].id'); gh api repos/kalmykov-montazh/montazh/check-runs/$j/annotations -q '.[].message' | grep -v Node | tr ';' '\n'

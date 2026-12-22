# vb.sh скрипт.sh [папка_куда_распаковать] — выполнить на роботе, дождаться, показать вывод; pics/ приходит зашифрованным
R=kalmykov-montazh/montazh; K=$(openssl rand -hex 12); A=(-f "inputs[code]=$(base64 -w0 $1)"); [ -n "$2" ] && A+=(-f "inputs[key]=$K")
B=$(gh run list -R $R --workflow ves-bash.yml -L 1 --json databaseId -q '.[0].databaseId'); gh api -X POST repos/$R/actions/workflows/ves-bash.yml/dispatches -f ref=main "${A[@]}"
for i in $(seq 40); do sleep 3; N=$(gh run list -R $R --workflow ves-bash.yml -L 1 --json databaseId -q '.[0].databaseId'); [ "$N" != "$B" ] && break; done
while [ "$(gh run view $N -R $R --json status -q .status)" != completed ]; do sleep 5; done
J=$(gh api repos/$R/actions/runs/$N/jobs -q '.jobs[0].id'); gh api repos/$R/check-runs/$J/annotations -q '.[]|select(.title!="" and .title!=null)|.message'
if [ -n "$2" ]; then mkdir -p $2; cd /home/claude/montazh; git fetch -q -f origin tmp-ves:refs/remotes/origin/tmp-ves; git show origin/tmp-ves:p.enc > /tmp/p.enc; cd - >/dev/null; openssl enc -d -aes-256-cbc -pbkdf2 -in /tmp/p.enc -pass pass:$K | tar xz -C $2 && echo распаковано; fi

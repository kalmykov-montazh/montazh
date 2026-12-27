#!/bin/bash
# ves2.sh <script> <outdir> [сек]: ловит свою посылку по ключу, чужие запуски не мешают
unset GH_TOKEN; R=repos/kalmykov-montazh/montazh; K=$(openssl rand -hex 16); cd /home/claude/montazh
gh api -X POST $R/actions/workflows/ves-bash.yml/dispatches -f ref=main -f "inputs[code]=$(base64 -w0 $1)" -f "inputs[key]=$K" || exit 1
mkdir -p $2; cd $2; T=$(( $(date +%s) + ${3:-1200} )); L=
while [ $(date +%s) -lt $T ]; do sleep 5; H=$(git ls-remote https://github.com/kalmykov-montazh/montazh tmp-ves 2>/dev/null | cut -f1); [ -n "$H" ] && [ "$H" != "$L" ] || continue; L=$H
git -C /home/claude/montazh fetch -q origin $H 2>/dev/null || continue; git -C /home/claude/montazh show $H:p.enc > p.enc 2>/dev/null
openssl enc -d -aes-256-cbc -pbkdf2 -in p.enc -out p.tgz -pass pass:$K 2>/dev/null && tar xzf p.tgz 2>/dev/null && { rm -f p.enc p.tgz; echo ГОТОВО; ls pics; exit 0; }; done; rm -f p.enc p.tgz; echo НЕ ДОЖДАЛСЯ; exit 1

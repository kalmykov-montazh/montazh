# zapusk_ves.sh файл.sh — запустить скрипт на роботе с доступом к Диску, дождаться и показать СВОЙ вывод. Рядом запускают другие чаты, поэтому свой запуск ищется по личной метке, а не «последний в списке» (27.12.2026)
W=${W:-ves-bash.yml}; M="METKA-$(date +%s)-$RANDOM"; R=repos/kalmykov-montazh/montazh; T=/tmp/$M.sh; { [ $W = blotato-api.yml ] && echo "print('$M')" || echo "echo $M"; cat "$1"; } > $T
H=$(gh run list -w $W -L 1 --json databaseId -q '.[0].databaseId')
gh api -X POST $R/actions/workflows/$W/dispatches -f ref=main -f "inputs[code]=$(base64 -w0 $T)" || exit 1
for k in $(seq 1 200); do sleep 8
 for r in $(gh run list -w $W -L 20 --json databaseId,status -q '.[]|select(.status=="completed")|.databaseId' | awk -v h=$H '$1>h'); do
  grep -q " $r " <<< " $NE " && continue
  j=$(gh api $R/actions/runs/$r/jobs -q '.jobs[0].id'); O=$(gh api "$R/check-runs/$j/annotations?per_page=50" -q '[.[]|select(.title|tostring|test("\\["))]|sort_by(.title|capture("\\[(?<n>[0-9]+)").n|tonumber)|.[].message')
  if grep -q "^$M" <<< "$O"; then echo "RUN $r"; grep -v "^$M" <<< "$O"; exit 0; fi; NE="$NE $r"
 done; done; echo "СВОЙ ЗАПУСК НЕ НАЙДЕН $M"; exit 1

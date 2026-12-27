# zapusk_ves.sh файл.sh — запустить скрипт на роботе с доступом к Диску, дождаться и показать вывод
H=$(gh run list -w ves-bash.yml -L 1 --json databaseId -q '.[0].databaseId')
A=(-f ref=main -f "inputs[code]=$(base64 -w0 $1)");
gh api -X POST repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches "${A[@]}" ; sleep 7
r=$(gh run list -w ves-bash.yml -L 5 --json databaseId -q '.[].databaseId' | awk -v h=$H '$1>h' | sort -n | head -1); echo "RUN $r"
gh run watch $r --interval 8 >/dev/null 2>&1
j=$(gh api repos/kalmykov-montazh/montazh/actions/runs/$r/jobs -q '.jobs[0].id')
gh api "repos/kalmykov-montazh/montazh/check-runs/$j/annotations?per_page=50" -q '[.[]|select(.title|tostring|test("\\["))]|sort_by(.title|capture("\\[(?<n>[0-9]+)").n|tonumber)|.[].message'

#!/usr/bin/env bash
# Одна команда от начала до конца: bash reklama/sdelat.sh dobavit reklama/novye/<ключ>.json | snyat <ключ> "почему" [--na <ключ>] | pauza … | vernut <ключ>
# 1) код робота с компьютера → сюда (вдруг его правили там) 2) правка всех списков 3) проверки 4) сайт (push) 5) робот на компьютере 6) текст для файла проекта
set -euo pipefail
cd "$(dirname "$0")/.."; R=repos/kalmykov-montazh/montazh; unset GH_TOKEN
zhdat() { sleep 8; for _ in $(seq 40); do s=$(gh api "$R/actions/workflows/$1/runs?per_page=1" --jq '.workflow_runs[0]|.status+" "+(.conclusion//"")'); [[ $s == completed* ]] && break; sleep 6; done; [[ $s == "completed success" ]] || { echo "СТОП: $1 — $s"; exit 1; }; }
git push --dry-run origin HEAD:main >/dev/null 2>&1 || git pull -q --rebase --autostash origin main
echo "1. забираю код робота с Диска"; gh api -X POST "$R/actions/workflows/robot-pull.yml/dispatches" -f ref=main; zhdat robot-pull.yml; git pull -q --rebase --autostash origin main
echo "2. правлю списки"; python3 reklama/reklama.py "$@"
echo "3. проверяю"; python3 reklama/reklama.py proverka >/dev/null; [ -f sait/novosti/_data.json ] && T=$(node tools/test_reklama.mjs 1) && grep -q 'у каждой рекламы есть ссылка' <<<"$T" || { echo "СТОП: тест рекламы каналов не прошёл (нужна папка sait целиком: git sparse-checkout add sait)"; exit 1; }
if ! git diff --quiet -- sait/_kg/specialisty.json; then echo "   карточка на сайте: пересобираю"; python3 tools/specialisty_build.py >/dev/null; for t in ga beacon naverh partnery; do python3 tools/$t.py >/dev/null; done
  # оставляем только каталог специалистов, остальные страницы возвращаем как были
  git diff --name-only -z -- sait | grep -zvE 'specialisty|^sait/_kg/(ads|botplus)\.js$|^sait/functions/go/' | xargs -0 -r git checkout -q -- ; fi
echo "4. выкладываю"; git add reklama robot/blotato.py robot/textposts.py scripts/plashki_muse sait; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "Реклама: $1 $(basename "${2:-}" .json)"; git pull -q --rebase origin main; git push -q origin HEAD:main
echo "5. отдаю роботу на компьютер"; gh api -X POST "$R/actions/workflows/robot-push.yml/dispatches" -f ref=main -f "inputs[files]=blotato.py textposts.py" -f "inputs[bak]=$(date +%d%m%H%M)rekl"; zhdat robot-push.yml
echo "6. ГОТОВО. В файл проекта «Реклама в комментариях — карта тем и полный круг…» вставить вместо разделов «Карта», «Полный круг», «Снято»:"; echo; python3 reklama/reklama.py fbyt

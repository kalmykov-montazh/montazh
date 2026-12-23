#!/usr/bin/env bash
# 23.12.2026: ОДНА отправка в репозиторий для всех роботов GitHub (после git commit): bash tools/otpravit.sh
# Раньше у каждого робота был свой цикл pull --rebase: при споре за один файл слияние зависало, работа терялась, а запуск был «успешный».
# Теперь: ушло — код 0. Не ушло — слияние отменяется, папка возвращается к чистому main, код 1 и предупреждение (запуск видно красным).
# Рабочая копия роботов — всегда свежая: в checkout стоит ref: ${{ github.ref_name }}, иначе запуск из очереди берёт старую.
main() {
  local b i; b="${1:-$(git rev-parse --abbrev-ref HEAD)}"
  for i in 1 2 3 4 5; do
    if git pull -q --rebase --autostash origin "$b"; then
      git push -q origin "HEAD:$b" && return 0
    elif [ -d "$(git rev-parse --git-path rebase-merge)" ] || [ -d "$(git rev-parse --git-path rebase-apply)" ]; then
      echo "::warning::спор за файлы: $(git diff --name-only --diff-filter=U | head -5 | tr '\n' ' ')"
      git rebase --abort; break
    fi
    sleep "${PAUZA:-6}"
  done
  git fetch -q origin "$b" && git reset -q --hard "origin/$b"
  echo "::warning::изменения не отправились, следующий запуск соберёт заново"
  return 1
}
main "$@"; exit $?

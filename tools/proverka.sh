#!/usr/bin/env bash
# 23.12.2026: ОДНА КОМАНДА ПЕРЕД КАЖДЫМ git push, если менялись sait/functions, sait/_kg, tools, robot, ekonomika или .github.
# bash tools/proverka.sh   → «ВСЁ В ПОРЯДКЕ» — можно выкладывать. Иначе сначала починить, потом push.
# То же самое запускает .github/workflows/proverka-koda.yml после каждой выкладки и раз в день.
cd "$(dirname "$0")/.." || exit 1
rc=0; : > /tmp/proverka.txt
shag() { local n="$1"; shift; if "$@" > /tmp/shag.txt 2>&1; then echo "✅ $n"; else echo "❌ $n"; tail -15 /tmp/shag.txt; { echo "❌ $n"; tail -6 /tmp/shag.txt; } >> /tmp/proverka.txt; rc=1; fi; }
shag "Роботы, программы, ключи" python3 tools/test_roboty.py
shag "Живой список роликов: никто не теряется" python3 scripts/ochered/test_ochered.py
shag "Каналы Telegram, рассылки, ссылки" node tools/test_kanaly.mjs
shag "Бот: все кнопки, RU и UA" node tools/test_bot_ua.mjs
shag "Бот: сроки документов" node tools/test_sroki.mjs
shag "Бот: игра «Правда или миф»" node tools/test_mif.mjs
shag "Заявки партнёрам не теряются" node tools/test_zayavki.mjs
shag "Повторная заявка: одна строка в таблице" node tools/test_povtor_gs.mjs
shag "Письма партнёрам с hola@ и сторож" node tools/test_pochta_hola.mjs
shag "Защита от взлома: права, формы, спам, скрипт Google" node tools/test_zashchita.mjs
shag "Продажи гайдов: откуда покупатель и письмо ему" node tools/test_prodazhi.mjs
shag "Уведомления на телефон: только Евгений, без повторов" node --no-warnings tools/test_push.mjs
shag "Кармен: без кода денег не тратим, ключ не уходит" node tools/test_karmen.mjs
shag "Счётчики кликов в D1" node tools/test_schet.mjs
shag "Монтаж: фон чистый, без размытия" bash -c '! grep -nE "segment|mediapipe|cv2\.blur|GaussianBlur" scripts/long/otd.py && ! grep -nE "C\.get\(.blur.\)|def mask" scripts/narezka_longa/narezka.py && ! grep -rnE "(^|; *)blur *=" scripts/narezka_longa/primery scripts/narezka_longa/gen.py'
shag "Сайт: язык и подписи" python3 tools/ssylki_yazyk.py --check
shag "Адреса YouTube: только наши каналы" bash tools/test_socseti.sh
shag "Обменка: в подсказке графика продажа сверху, как на линиях" grep -qF "T('Продаж ','Продажа ')+c[1].toFixed(2)+'<br>'+T('Купівля '" obmen-site/v4/site.js
shag "Обменка: t.php, чужой erid и предел запросов" bash tools/test_obmen_t.sh
[ $rc = 0 ] && echo "ВСЁ В ПОРЯДКЕ" || echo "ЕСТЬ ОШИБКИ, НЕ ВЫКЛАДЫВАТЬ"
exit $rc

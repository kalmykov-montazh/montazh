#!/usr/bin/env bash
# Обменка, t.php: чужой erid не попадает ни в запрос, ни в кэш; на запросы к Travelpayouts и на размер кэша есть предел (28.12.2026).
# Travelpayouts подменён местной заглушкой, в сеть проверка не ходит.
cd "$(dirname "$0")/.." || exit 1
T=$(mktemp -d); mkdir -p "$T/s/_data" "$T/m"; A=$((20000 + RANDOM % 20000)); B=$((A + 1))
php -l obmen-site/t.php >/dev/null || exit 1
sed "s#^\$short = .*#\$short = 'http://127.0.0.1:$B/' . \$s . '/' . \$c . (\$e !== '' ? '?erid=' . \$e : '');#" obmen-site/t.php > "$T/s/t.php"
cat > "$T/m/r.php" <<'P'
<?php file_put_contents(__DIR__ . '/log', $_SERVER['REQUEST_URI'] . "\n", FILE_APPEND);
header('Location: ' . (is_file(__DIR__ . '/inshe') ? 'https://partner.example/x' : 'https://tp.media/r?u=' . urlencode($_SERVER['REQUEST_URI'])), true, 302);
P
php -S 127.0.0.1:$A -t "$T/s" >/dev/null 2>&1 & P1=$!
php -S 127.0.0.1:$B "$T/m/r.php" >/dev/null 2>&1 & P2=$!
trap 'kill $P1 $P2 2>/dev/null; rm -rf "$T"' EXIT
sleep 1; rc=0
get() { curl -s --noproxy 127.0.0.1 -o /dev/null -w '%{http_code} %{redirect_url}' "http://127.0.0.1:$A/t.php?$1"; }
zap() { wc -l < "$T/m/log" 2>/dev/null || echo 0; }
ok() { if [ "$2" = "$3" ]; then echo "ok: $1"; else echo "ОШИБКА: $1 (ждали «$3», вышло «$2»)"; rc=1; fi; }
get 's=autoeurope&c=xafmmmCE&erid=CHUZHOY1' >/dev/null
ok "в запросе наш erid, а не чужой" "$(cat "$T/m/log")" "/autoeurope/xafmmmCE?erid=2VtzqvskUKH"
for i in $(seq 40); do get "s=autoeurope&c=xafmmmCE&erid=x$i" >/dev/null; done
ok "40 разных erid: запрос один" "$(zap)" 1
ok "в кэше одна запись" "$(php -r 'echo count(json_decode(file_get_contents($argv[1]),true));' "$T/s/_data/tp-cache.json")" 1
for i in $(seq 40); do get "s=airalo&c=kod$i" >/dev/null; done
ok "40 чужих кодов с одного адреса: всего 15 запросов" "$(zap)" 15
ok "сверх предела известная ссылка работает" "$(get 's=autoeurope&c=xafmmmCE' | cut -c1-25)" "302 https://tp.media/r?u="
ok "сверх предела новая ведёт на короткую" "$(get 's=yesim&c=zUjs2mVk')" "302 http://127.0.0.1:$B/yesim/BI0dV1Hy"
php -r '$d=["g"=>intdiv(time(),3600),"n"=>60,"ip"=>[]];file_put_contents($argv[1],json_encode($d));' "$T/s/_data/tp-limit.json"
get 's=yesim&c=zUjs2mVk' >/dev/null; ok "общий предел 60 в час держит" "$(zap)" 15
php -r '$k=[];for($i=0;$i<94;$i++)$k["x/k$i"]=["u"=>"https://tp.media/x","t"=>time()];file_put_contents($argv[1],json_encode($k));' "$T/s/_data/tp-cache.json"
rm "$T/s/_data/tp-limit.json"; get 's=x&c=novyi' >/dev/null; get 's=yesim&c=zUjs2mVk' >/dev/null
ok "полный кэш: чужое не пишем, наше пишем" "$(php -r '$k=json_decode(file_get_contents($argv[1]),true);echo count($k),isset($k["x/novyi"])?"+":"-",isset($k["yesim/BI0dV1Hy"])?"+":"-";' "$T/s/_data/tp-cache.json")" "95-+"
rm -f "$T/s/_data/"*; touch "$T/m/inshe"; : > "$T/m/log"
for i in $(seq 40); do get 's=yesim&c=zUjs2mVk' >/dev/null; done
ok "ответ без tp.media (кэша нет): всё равно 15 запросов" "$(zap)" 15
rm -f "$T/s/_data/"*; : > "$T/m/log"; get 's=tiqets&c=a8zFSilw&l=ru' >/dev/null; get 's=tiqets&c=a8zFSilw' >/dev/null; get 's=airalo&c=hpwIoKAX' >/dev/null; get 's=airalo&c=hpwIoKAX&l=ru' >/dev/null
ok "язык страницы партнёра: tiqets всегда ru, airalo uk и ru" "$(tr '\n' ' ' < "$T/m/log")" "/tiqets/PzFHbXTy /tiqets/PzFHbXTy /airalo/NmyLtxze /airalo/PgwbtcYW "
ok "мусор в адресе: 404" "$(get 's=a.b/c&c=1' | cut -c1-3)$(get 's[]=a&c=1' | cut -c1-3)" "404404"
# 31.12.2026: DiscoverCars всегда на русском (украинского нет). Чуть не вышла ссылка /ruru на главной
ok "DiscoverCars на главной, поездках, авто: только /ru" "$(cat obmen-site/v4/main.php obmen-site/v4/poyizdky.php obmen-site/v4/orenda-avto.php | grep -oE "discovercars\.com/[^?]{0,6}" | grep -vcE "/ru($|/?')" )" 0
exit $rc

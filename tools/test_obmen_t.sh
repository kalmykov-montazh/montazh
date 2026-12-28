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
get 's=airalo&c=hpwIoKAX&erid=CHUZHOY1' >/dev/null
ok "в запросе наш erid, а не чужой" "$(cat "$T/m/log")" "/airalo/hpwIoKAX?erid=2VtzqveQanB"
for i in $(seq 40); do get "s=airalo&c=hpwIoKAX&erid=x$i" >/dev/null; done
ok "40 разных erid: запрос один" "$(zap)" 1
ok "в кэше одна запись" "$(php -r 'echo count(json_decode(file_get_contents($argv[1]),true));' "$T/s/_data/tp-cache.json")" 1
for i in $(seq 40); do get "s=airalo&c=kod$i" >/dev/null; done
ok "40 чужих кодов с одного адреса: всего 15 запросов" "$(zap)" 15
ok "сверх предела известная ссылка работает" "$(get 's=airalo&c=hpwIoKAX' | cut -c1-25)" "302 https://tp.media/r?u="
ok "сверх предела новая ведёт на короткую" "$(get 's=trip&c=1DeF1SSj')" "302 http://127.0.0.1:$B/trip/1DeF1SSj?erid=2Vtzqwjgr3R"
php -r '$d=["g"=>intdiv(time(),3600),"n"=>60,"ip"=>[]];file_put_contents($argv[1],json_encode($d));' "$T/s/_data/tp-limit.json"
get 's=trip&c=1DeF1SSj' >/dev/null; ok "общий предел 60 в час держит" "$(zap)" 15
php -r '$k=[];for($i=0;$i<90;$i++)$k["x/k$i"]=["u"=>"https://tp.media/x","t"=>time()];file_put_contents($argv[1],json_encode($k));' "$T/s/_data/tp-cache.json"
rm "$T/s/_data/tp-limit.json"; get 's=x&c=novyi' >/dev/null; get 's=trip&c=1DeF1SSj' >/dev/null
ok "полный кэш: чужое не пишем, наше пишем" "$(php -r '$k=json_decode(file_get_contents($argv[1]),true);echo count($k),isset($k["x/novyi"])?"+":"-",isset($k["trip/1DeF1SSj"])?"+":"-";' "$T/s/_data/tp-cache.json")" "91-+"
rm -f "$T/s/_data/"*; touch "$T/m/inshe"; : > "$T/m/log"
for i in $(seq 40); do get 's=trip&c=1DeF1SSj' >/dev/null; done
ok "ответ без tp.media (кэша нет): всё равно 15 запросов" "$(zap)" 15
ok "мусор в адресе: 404" "$(get 's=a.b/c&c=1' | cut -c1-3)$(get 's[]=a&c=1' | cut -c1-3)" "404404"
exit $rc

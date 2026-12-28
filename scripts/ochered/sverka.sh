# sverka.sh — сверить живой список с папкой «Готовые» на Диске. Нужен gh с доступом к репозиторию
Z=$(cd $(dirname $0); pwd); O=/tmp/sverka_$(date +%H%M%S)
printf '%s\n' 'mkdir -p pics; rclone lsf -R --dirs-only --max-depth 2 "montazh:Брокер/Готовые/Шортсы" | grep "/.*/$" > pics/g.txt; rclone lsf -R --files-only --include "НЕ РАНЬШЕ*" "montazh:Брокер/Готовые/Шортсы" > pics/nr.txt; rclone lsf --dirs-only "montazh:Брокер/К публикации" > pics/kp.txt' 'bash scripts/plejlist/vse.sh pravit > pics/pl.txt 2>&1' > $O.sh
bash $Z/../obl_ocheredi/ves2.sh $O.sh $O 600 >/dev/null || { echo "СВЕРКА НЕ УДАЛАСЬ: список с Диска не пришёл"; exit 1; }
sed 's|/$||' $O/pics/g.txt > $O/g
[ $(wc -l < $O/g) -gt 20 ] || { echo "СВЕРКА НЕ УДАЛАСЬ: в списке с Диска $(wc -l < $O/g) папок"; exit 1; }
python3 $Z/ochered.py sverka $O/g $O/pics/nr.txt $O/pics/kp.txt
cat $O/pics/pl.txt   # 29.12.2026: у кого не было «плейлист.txt» или робот не знал ключ — подобранный по словам проверить глазами

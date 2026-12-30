# provereno.sh список.txt — поставить отметку «проверено» (строка = путь папки «Брокер/…»). Только после того, как Claude прочитал текст и посмотрел кадры na_proverku.sh. Строка с «!» впереди — забраковано, в TikTok не идёт
F=/tmp/prov_$$.sh; { echo 'mkdir -p pics; cat > s.txt <<"ZZZ"'; cat "$1"; echo; echo ZZZ; cat <<'Q'
while IFS= read -r p; do [ -n "$p" ] || continue; bad=; case "$p" in '!'*) bad=1; p="${p#!}";; esac
rclone cat "montazh:$p/тикток.json" </dev/null > j.json && BAD=$bad python3 - <<'PY' && rclone copyto j.json "montazh:$p/тикток.json" </dev/null && echo "ок: $p" >> pics/i.txt || echo "НЕ ВЫШЛО: $p" >> pics/i.txt
import json,os,datetime
z=json.load(open('j.json'))
if os.environ.get('BAD'): z.update(ne_stavit=True,pochemu='копия забракована при проверке')
else: z['provereno']=datetime.date.today().isoformat()
json.dump(z,open('j.json','w'),ensure_ascii=False,indent=1)
PY
done < s.txt
Q
} > $F; bash "$(dirname "$0")/../obl_ocheredi/ves2.sh" $F /tmp/prov_$$ 500; cat /tmp/prov_$$/pics/i.txt

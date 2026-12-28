# sdrob.py N… — СДАЧА РОБОТОМ: старые «!!! ….mp4» и обложку — в «Старые версии» (перенос, не удаление), новые final.mp4, обложка, упаковка — в «Готовые». Карта — w/papki.json, упаковка — w/upak/N.txt, обложки — набор/oblozhki.tar
import sys,json,base64,subprocess,os,shlex
M=json.load(open('/home/claude/w/papki.json')); q=shlex.quote
c=['set +e; B="montazh:Брокер"; G="$B/Готовые/Шортсы"; S="$B/Старые версии/Шортсы"; rclone copy "$B/работа/Перемонтаж исходники/набор/oblozhki.tar" .; tar xf oblozhki.tar; rclone copy "$B/работа/Перемонтаж исходники/набор/oblozhki2.tar" .; tar xf oblozhki2.tar; rclone copy "$B/работа/Перемонтаж исходники/набор/oblozhki3.tar" .; tar xf oblozhki3.tar']
for n in sys.argv[1:]:
    d,old,new=M[n]; d=d.replace('\\','/')
    c.append(f'D={q(d)}; N={q(new)}; echo "== {n} $D"; rclone lsf "$B/работа/Перемонтаж готовые/{n}/final.mp4" | grep -q final && [ -f cj/{n}.jpg ] || {{ echo "НЕТ НОВОГО {n}"; exit 1; }}')
    for f in old+['обложка.jpg']:
        # старая версия уже убрана раньше (повторная сдача) — нынешнюю кладём рядом с пометкой
        c.append(f'F={q(f)}; if rclone lsf "$G/$D" | grep -qxF -- "$F"; then T="$S/$D/$F"; rclone lsf "$S/$D" 2>/dev/null | grep -qxF -- "$F" && T="$S/$D/правка $(date +%d.%m_%H%M) $F"; rclone moveto "$G/$D/$F" "$T" && echo "перенёс $F"; fi')
    c.append(f'rclone copyto "$B/работа/Перемонтаж готовые/{n}/final.mp4" "$G/$D/$N" && rclone copyto cj/{n}.jpg "$G/$D/обложка.jpg"')
    u=f'/home/claude/w/upak/{n}.txt'
    if os.path.exists(u): c.append(f'rclone lsf "$G/$D/упаковка.txt" | grep -q упаковка || {{ echo {base64.b64encode(open(u,"rb").read()).decode()} | base64 -d > u.txt; rclone copyto u.txt "$G/$D/упаковка.txt"; }}')
    c.append('bash scripts/plejlist/na_disk.sh "Брокер/Готовые/Шортсы/$D"')   # 29.12.2026: плейлист.txt с верным ключом
    c.append('rclone lsl "$G/$D"')
r=subprocess.run(['gh','api','-X','POST','repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches','-f','ref=main','-f','inputs[code]='+base64.b64encode('\n'.join(c).encode()).decode()],capture_output=True,text=True); print(r.stderr or 'сдача ушла',len('\n'.join(c)))

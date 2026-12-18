# upvz.py N… — показать нынешние текстовые файлы упаковки из «Готовых»
import sys,json,subprocess,base64,shlex
M=json.load(open('w/papki.json')); q=shlex.quote
c=['set +e; G="montazh:Брокер/Готовые/Шортсы"; mkdir u']
for n in sys.argv[1:]:
    d=M[n][0].replace('\\','/'); c.append(f'rclone lsf "$G/"{q(d)}; rclone cat "$G/"{q(d)} --include "*.txt" > u/{n}.txt; echo "## {n}"; cat u/{n}.txt')
print(subprocess.run(['gh','api','-X','POST','repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches','-f','ref=main','-f','inputs[code]='+base64.b64encode('\n'.join(c).encode()).decode()],capture_output=True,text=True).stderr or 'ушло')

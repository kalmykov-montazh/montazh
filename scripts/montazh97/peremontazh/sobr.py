# собрать речь и tgz по списку номеров в один архив: Срочно 22.12/sobr.tar
import sys,base64,subprocess
N=' '.join(sys.argv[1:])
t=f'''set +e; B="montazh:Брокер"; mkdir -p s; rclone copy "$B/работа/Срочно 22.12/proverka" s --include "f_*.wav"
for n in {N}; do rclone copyto "$B/работа/Перемонтаж готовые/$n.tgz" s/$n.tgz; done; tar cf sobr.tar -C s .; rclone copyto sobr.tar "$B/работа/Срочно 22.12/sobr.tar"; ls s | wc -l'''
print(subprocess.run(['gh','api','-X','POST','repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches','-f','ref=main','-f','inputs[code]='+base64.b64encode(t.encode()).decode()],capture_output=True,text=True).stderr or 'ушло')

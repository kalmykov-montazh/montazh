# svod.py ИМЯ N… — робот собирает мелкие файлы проверки (лист кадров, звук, слова, лог) роликов N… в один «Перемонтаж готовые/ИМЯ.tgz»; --mp4 — вместе с final.mp4
import sys,base64,subprocess
a=[x for x in sys.argv[1:] if x!='--mp4']; nm,N=a[0],a[1:]; f='list.jpg,log.txt,words_final.json,times.json,muse.mp3'+(',final.mp4' if '--mp4' in sys.argv else '')
c=f'''set +e; B="montazh:Брокер/работа/Перемонтаж готовые"; mkdir s; for n in {' '.join(N)}; do rclone copy "$B/$n" s/$n --include "{{{f}}}" & done; wait
for n in s/*; do convert $n/list.jpg -resize 72% -quality 82 $n/l.jpg 2>/dev/null; done; tar czf s.tgz -C s .; rclone copyto s.tgz "$B/{nm}.tgz"; ls -la s.tgz'''
print(subprocess.run(['gh','api','-X','POST','repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches','-f','ref=main','-f','inputs[code]='+base64.b64encode(c.encode()).decode()],capture_output=True,text=True).stderr or 'ушло')

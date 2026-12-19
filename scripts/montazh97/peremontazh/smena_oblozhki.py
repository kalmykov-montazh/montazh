# smena_oblozhki.py N… — роботом поменять обложку (первые 4 кадра) в «работа/Перемонтаж готовые/N/final.mp4» без пересборки. Новые обложки — набор/oblozhki*.tar
import sys,base64,subprocess
c=['set +e; B="montazh:Брокер/работа"; sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null; for q in oblozhki oblozhki2 oblozhki3; do rclone copy "$B/Перемонтаж исходники/набор/$q.tar" .; tar xf $q.tar; done']
for n in sys.argv[1:]:
    c.append(f'''rm -f a.mp4 b.mp4; rclone copyto "$B/Перемонтаж готовые/{n}/final.mp4" a.mp4; T=$(ffprobe -v error -show_entries format=duration -of csv=p=0 a.mp4)
for q in 17 20 23; do ffmpeg -v error -y -i a.mp4 -loop 1 -framerate 30 -t 0.1334 -i cj/{n}.jpg -filter_complex "[1:v]scale=1080:1920,format=yuv420p,setsar=1,fps=30[c];[0:v]trim=start_frame=4,setpts=PTS-STARTPTS,setsar=1[b];[c][b]concat=n=2:v=1:a=0[v]" -map "[v]" -map 0:a -c:v libx264 -preset medium -crf $q -maxrate 6000k -bufsize 9000k -pix_fmt yuv420p -c:a copy -movflags +faststart -t $T b.mp4 </dev/null; [ $(stat -c %s b.mp4) -lt 24500000 ] && break; done
ffmpeg -v error -y -i b.mp4 -vf "select=lt(n\\,8),scale=180:-2,tile=8x1" -frames:v 1 k_{n}.jpg </dev/null; echo "== {n} crf $q было $(stat -c %s a.mp4) стало $(stat -c %s b.mp4) $T $(ffprobe -v error -show_entries format=duration -of csv=p=0 b.mp4)"; rclone copyto b.mp4 "$B/Перемонтаж готовые/{n}/final.mp4"''')
c.append('tar czf k.tgz k_*.jpg; rclone copyto k.tgz "$B/Перемонтаж готовые/smena.tgz"; echo ГОТОВО')
print(subprocess.run(['gh','api','-X','POST','repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches','-f','ref=main','-f','inputs[code]='+base64.b64encode('\n'.join(c).encode()).decode()],capture_output=True,text=True).stderr or 'смена ушла',len('\n'.join(c)))

# okna_rob.py raw:BY:DAY … — робот готовит записи двух камер по okno_mal.sh -> «работа/Перемонтаж исходники/mal_<имя>.mp4» (в spec.json raw "../работа/Перемонтаж исходники/mal_<имя>", cc 0)
import base64,subprocess,sys
b=lambda p:base64.b64encode(open('/home/claude/'+p,'rb').read()).decode()
for a in sys.argv[1:]:
    r,by,day=a.split(':'); n=r.split('/')[-1]
    c='set +e; mkdir -p w; '+'; '.join(f'echo {b(f)}|base64 -d>{f}' for f in ['w/m29.png','w/r29.png','w/zap2.png','w/zap3.png','w/okno_mal.sh'])+f'''
sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null; rclone copyto "montazh:Брокер/Архив Google Фото/{r}.mp4" a.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 a.mp4); BY={by} DAY={'1' if day=='1' else ''} bash w/okno_mal.sh a.mp4 b.mp4 "-t $D"; ffprobe -v error -show_entries format=duration,size -of csv=p=0 a.mp4 b.mp4; ffprobe -v error -show_entries format=duration,size -of csv=p=0 b.mp4 && rclone copyto b.mp4 "montazh:Брокер/работа/Перемонтаж исходники/mal_{n}.mp4" && echo ГОТОВО {n}'''
    print(n,len(c),subprocess.run(['gh','api','-X','POST','repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches','-f','ref=main','-f','inputs[code]='+base64.b64encode(c.encode()).decode()],capture_output=True,text=True).stderr or 'ушло')

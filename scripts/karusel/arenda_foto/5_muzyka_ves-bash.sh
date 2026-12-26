set -e
command -v ffprobe >/dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null; }
F="ves:Монтаж!/Брокер/Посты/Карусели/Аренда BA090"
for i in $(seq 1 20); do rclone lsf "$F" | grep -q reel_bez_zvuka.mp4 && break; sleep 15; done
rclone lsf -R "$F"
rclone copyto "$F/reel_bez_zvuka.mp4" n.mp4
pip install -q pillow numpy
python3 - <<'P'
import sys,subprocess
sys.path.insert(0,'scripts/karusel')
import slajdshou as Z
T=float(subprocess.run('ffprobe -v error -show_entries format=duration -of csv=p=0 n.mp4'.split(),capture_output=True,text=True).stdout)
for k in (2,1,0,3):
    t=Z.freepd_audio(T,k,'m.wav')
    if t: break
assert t
open('_музыка.txt','w').write(f'FreePD {t} (CC0), длина {T:.1f} с\n');print(t,T)
P
ffmpeg -y -loglevel error -i n.mp4 -i m.wav -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart reel.mp4
ffmpeg -hide_banner -i reel.mp4 -af volumedetect -f null - 2>&1 | grep -E "Duration|_volume|Video:"
rclone copyto reel.mp4 "$F/reel.mp4"; rclone copyto reel.mp4 "$F/shorts.mp4"; rclone copyto _музыка.txt "$F/_музыка.txt"
rclone lsl "$F" | grep mp4

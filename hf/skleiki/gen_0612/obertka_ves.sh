mkdir -p pics
command -v ffmpeg >/dev/null || { timeout 300 sudo apt-get update -qq >/dev/null 2>&1; timeout 400 sudo apt-get install -y -qq ffmpeg >/dev/null 2>&1; }; ffmpeg -version | head -1
pip install -q pillow numpy > /dev/null 2>&1
mkdir -p ~/.fonts && cp fonts/* ~/.fonts/ 2>/dev/null; fc-cache -f > /dev/null 2>&1
for d in $(python3 -c "import json,sys;[print(x['body'].replace(' ','@')) for x in json.load(open(sys.argv[1])) if not sys.argv[2] or x['n'] in sys.argv[2].split(',')]" "$LIST" "$ONLY"); do
  rclone deletefile "montazh:${d//@/ }/СТЫКИ — проверить.txt" 2>/dev/null
done
python3 hf/obertka.py "$LIST" "$ONLY" 2>&1 | grep -v "^$" | tail -40
cp pr/*.jpg pics/ 2>/dev/null; rclone copy pr "montazh:Брокер/работа/_проверка 77-86 (06.12)" --include "*.jpg"
for f in ob/*/"!!! "*.mp4; do echo "$f: $(ffprobe -v error -select_streams a:0 -show_entries stream=channels,sample_rate -of csv=p=0 "$f") $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")"; done
rclone lsf -R "montazh:Брокер/На проверке/Склейки 77-86"

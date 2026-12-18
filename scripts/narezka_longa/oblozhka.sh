# bash oblozhka.sh готовый.mp4 обложка.png выход.mp4 — вставить обложку первыми 4 кадрами в уже собранный ролик, файл до 22 МБ
T=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"); M=$(python3 -c "print(int(min(4500,21*8192/$T-170)))")
ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[1]scale=1080:1920[o];[0][o]overlay=enable='lt(n,4)'" -c:v libx264 -preset medium -crf 19 -maxrate ${M}k -bufsize $((M*2))k -pix_fmt yuv420p -c:a copy -movflags +faststart "$3"

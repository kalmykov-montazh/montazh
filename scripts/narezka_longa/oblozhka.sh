# bash oblozhka.sh готовый.mp4 обложка.png выход.mp4 — вставить обложку первыми 4 кадрами в уже собранный ролик
ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[1]scale=1080:1920[o];[0][o]overlay=enable='lt(n,4)'" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$3"

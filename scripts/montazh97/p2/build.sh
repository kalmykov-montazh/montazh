# build.sh N фон_обложки
n=$1; bg=$2
python3 stage2.py v$n && python3 compose.py v$n/cfg.json && python3 cover.py v$n $bg && ./final.sh v$n; ffmpeg -v error -y -i v$n/out.mp4 -vn -ac 1 -b:a 96k v$n/${n}_zvuk.mp3; echo "built $n"

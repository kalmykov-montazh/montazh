# zam_fajl.sh 329 330 … : обложка из папки «К публикации» вшивается первым кадром в файл, файл меняется во всех соцсетях и в папке. Сначала zam_obl.sh (картинка в папку, YouTube, Instagram), сразу за ним этот
cd "$(dirname "$0")"; F=/tmp/zf_$1.sh
{ echo '(sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg; pip install -q --break-system-packages opencv-python-headless numpy) >/dev/null 2>&1'; echo "cat > z.py <<'ZZZ'"; sed "s/'@N@'/'$*'/" zam_fajl.py; echo ZZZ; echo 'python3 z.py'; } > $F
bash zapusk_ves.sh $F

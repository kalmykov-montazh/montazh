# proverka_ocheredi.sh — у каждого стоящего в Blotato ролика сверить первый кадр во всех сетях с обложкой из папки. В конце должно быть «старая обложка у 0»
cd "$(dirname "$0")"; F=/tmp/pro.sh
{ echo '(sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg; pip install -q --break-system-packages opencv-python-headless numpy) >/dev/null 2>&1'; echo "cat > z0.py <<'ZZZ'"; cat zam_fajl.py; echo ZZZ; echo "cat > p.py <<'ZZZ'"; cat proverka_ocheredi.py; echo ZZZ; echo 'python3 p.py'; } > $F; bash zapusk_ves.sh $F

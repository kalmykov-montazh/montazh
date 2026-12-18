# assemble.sh N — основа oN.mp4 → тело → звук/слова → кадры (без обложки)
n=$1; cd /home/claude/p3
cp o$n.mp4 v$n/osnova.mp4; ffmpeg -v error -y -i o$n.mp4 -ac 1 -ar 16000 v$n/osn.wav
python3 - <<P
import rezy,json
a,db=rezy.load('v$n/osn.wav'); L=len(db)/100
json.dump([[0.02,round(L-0.02,2)]],open('v$n/segs_body.json','w'))
P
echo "{\"transcription\":[]}" > v$n/osn_wc.json
python3 stage1.py v$n && python3 wcchunk.py v$n && WO=1 python3 stage1.py v$n && python3 stage2.py v$n && echo "assembled $n"

#!/bin/bash
# шортс NN: основа -> кадр обложки (глаза открыты) -> обложка -> сцены -> упаковка
set -e
ID="$1"; ST="$2"; [ "$ST" = ladder ] && ST=yellow; R=/home/claude/L/sh; M=/home/claude/montazh; W="$R/w$ID"; mkdir -p "$W"
[ -f "$W/base.mp4" ] && [ "$3" = "keep" ] || python3 "$R/sbase.py" "$ID" /home/claude/L/raw/scr.mp4 /home/claude/L/raw/cam.mp4 /home/claude/rvm/rvm.onnx "$W" > "$W/sbase.log" 2>&1
cd "$W"
python3 $M/scripts/kadr_glaza.py base.mp4 --top 20 > kadry.txt 2>kadry.err || true
python3 - <<'PY'
import json,subprocess,numpy as np,cv2
modes=json.load(open('modes.json')); best=None
for l in open('kadry.txt'):
    p=l.split()
    try: t=float(p[0])
    except: continue
    k=int(round(t*30))
    if 0<=k<len(modes) and modes[k]==1: best=t; break
if best is None:
    ks=[k for k,v in enumerate(modes) if v==1 and k>90] or [len(modes)//2]; best=ks[min(len(ks)-1,60)]/30
VW,VH=1080,1920
fr=subprocess.run(['ffmpeg','-v','error','-ss',f'{best:.3f}','-i','base.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(fr,np.uint8).reshape(VH,VW,3); cv=np.zeros_like(fr); cv[:]=(14,26,42)
cv[300:996]=fr[910:1606]; cv[1002:1606]=fr[300:904]
cv2.imwrite('cvframe.png',cv[...,::-1]); open('cover_t.txt','w').write(str(best))
PY
python3 $M/scripts/cover_new.py cvframe.png $ST "" "$(cat $R/cfg/$ID.cover.txt)" обложка.jpg
cp обложка.jpg cover.jpg; cp $R/cfg/$ID.config.json config.json
python3 $M/scripts/sceny/engine.py info > info.txt 2>&1 || true
python3 $M/scripts/sceny/engine.py audio > aud.log 2>&1
python3 $M/scripts/sceny/engine.py render out.mp4 2 > ren.log 2>&1
python3 - "$R/cfg/$ID.pack.txt" <<'PY'
import json, sys
c = json.load(open("config.json")); q = c.get("pack_q", "")
lines = open(sys.argv[1], encoding="utf-8").read().rstrip("\n").split("\n")
hi = next((i for i, l in enumerate(lines) if l.strip().startswith("#")), len(lines))
body = lines[:hi]
while body and body[-1].strip() in ("", "⠀"): body.pop()
txt = "\n".join(body + ["⠀", q, "⠀"] + lines[hi:]).rstrip()
while txt.endswith("."): txt = txt[:-1]
open("упаковка.txt", "w", encoding="utf-8").write(txt + "\n")
PY
echo "DONE $ID $(ffprobe -v error -show_entries format=duration -of csv=p=0 out.mp4)"

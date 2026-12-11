#!/usr/bin/env python3
"""СК два ролика (11.12.2026). Промежуточный файл из вертикального сырого 4K.
python int.py K v        → K.mov 1080×1920 (обход дома, вертикаль, без обрезки)
python int.py K h Y      → K.mov 2160×1216 (интервью: полоса на всю ширину с высоты Y, родное разрешение для «второй камеры»)
                           + K.faces.json — лица слева (Евгений) и справа (Сергей) 10 раз в секунду, открытость рта
Рядом: K.src.mp4. HDR → обычный цвет как в «СК Сагунто/crop.py»."""
import json, os, subprocess, sys
import numpy as np, cv2
K, KIND = sys.argv[1], sys.argv[2]
SRC = f'{K}.src.mp4'
H_ = os.path.dirname(os.path.abspath(__file__))
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                'stream=width,height,color_transfer:stream_side_data=rotation:format=duration', '-of', 'json', SRC],
                               capture_output=True, text=True).stdout)
st = pr['streams'][0]; trc = st.get('color_transfer', '')
rot = 0
for sd in st.get('side_data_list', []) or []:
    if 'rotation' in sd: rot = int(sd['rotation'])
w0, h0 = st['width'], st['height']
if abs(rot) in (90, 270): w0, h0 = h0, w0
HDR = trc in ('arib-std-b67', 'smpte2084')
TM = ('zscale=t=linear:npl=250,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=2,'
      'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.06:saturation=1.15') if HDR else 'format=yuv420p'
print(f'{K}: {w0}x{h0} rot {rot} trc {trc} HDR {HDR}', flush=True)
if KIND == 'v':
    vf = f'scale=1080:1920:flags=lanczos,{TM},fps=30'
else:
    Y = int(sys.argv[3]); CW = w0 - w0 % 2; CH = int(round(CW * 9 / 16 / 2) * 2); Y = min(max(0, Y), h0 - CH)
    vf = f'crop={CW}:{CH}:0:{Y},{TM},fps=30'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-vf', vf, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-g', '30',
                '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', f'{K}.mov'], check=True)
print('видео готово', flush=True)
if KIND != 'h': sys.exit(0)

# --- лица: 10 к/с на половинном кадре; слева Евгений (L), справа Сергей (R)
sys.path.insert(0, f'{H_}/../../scripts')
import lico106
pr2 = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', f'{K}.mov'],
                                capture_output=True, text=True).stdout)['streams'][0]
FW, FH = pr2['width'], pr2['height']; SW, SH = FW // 2, FH // 2
yn = cv2.FaceDetectorYN.create(f'{H_}/yunet.onnx', '', (SW, SH), 0.6, 0.3, 50)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{K}.mov', '-vf', f'fps=10,scale={SW}:{SH},format=bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
out = []; i = 0
while True:
    b = p.stdout.read(SW * SH * 3)
    if len(b) < SW * SH * 3: break
    f = np.frombuffer(b, np.uint8).reshape(SH, SW, 3); t = round(i / 10, 2); i += 1
    _, fs = yn.detect(f)
    side = {'L': None, 'R': None}
    if fs is not None:
        for x, y, w, h, *r in fs:
            if w < 20: continue
            s = 'L' if x + w / 2 < SW / 2 else 'R'
            if side[s] is None or w > side[s][2]:
                try: mi = lico106.metr(lico106.landmarks(f, (x, y, w, h)))[2]
                except Exception: mi = None
                side[s] = [float(x * 2), float(y * 2), float(w * 2), float(h * 2), None if mi is None else round(float(mi), 4)]
    out.append([t, side['L'], side['R']])
p.wait()
json.dump({'w': FW, 'h': FH, 'f': out}, open(f'{K}.faces.json', 'w'))
okL = np.mean([o[1] is not None for o in out]); okR = np.mean([o[2] is not None for o in out])
print(f'лица: слева {okL * 100:.0f} %, справа {okR * 100:.0f} % из {len(out)} кадров', flush=True)

# Листы с картинками по готовым кускам на Диске: python3 listy.py план.json → «_лист <имя плана>.jpg» в каждой теме. После правок отдельных кусков запускать на весь план.
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
P = json.load(open(sys.argv[1])); B = "montazh:Брокер/Вставки/Живые кадры/"; N = os.path.basename(sys.argv[1]).replace("plan_", "").replace(".json", "")
sh = lambda *a: subprocess.run(a, capture_output=True, text=True)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17); T = {}; net = 0
for x in P: T.setdefault(x["tema"], []).append(x)
os.makedirs("listy", exist_ok=True)
for t, L in T.items():
    S = Image.new("RGB", (6 * 170, len(L) * 326), "white"); dr = ImageDraw.Draw(S)
    for i, x in enumerate(L):
        sh("rclone", "copyto", f"{B}{t}/{x['name']}.mp4", "k.mp4")
        if not os.path.exists("k.mp4"): net += 1; continue
        dr.text((4, i * 326 + 3), f"{x['name']}  ·  {x['d']} с", fill="black", font=font)
        for k in range(6):
            sh("ffmpeg", "-nostdin", "-v", "error", "-ss", f"{x['d'] * (k + .5) / 6:.2f}", "-i", "k.mp4", "-frames:v", "1", "-vf", "scale=168:-2", "-y", "k.jpg")
            S.paste(Image.open("k.jpg"), (k * 170, i * 326 + 25))
        os.remove("k.mp4")
    S.save("k2.jpg", quality=84); S.save(f"listy/{t}.jpg", quality=84); sh("rclone", "copyto", "k2.jpg", f"{B}{t}/_лист {N}.jpg")
print("тем", len(T), "кусков", len(P), "нет на Диске", net)

# Банк живых кадров (28.12.2026): режет куски по плану, 1080x1920, 30 к/с, без звука, кладёт по темам и делает листы с картинками.
# python3 narezat.py план.json  → «Брокер/Вставки/Живые кадры/<тема>/<имя>.mp4». Печатает только числа.
import json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
P = json.load(open(sys.argv[1])); B = "montazh:Брокер/"; O = "bank"; os.makedirs("src", exist_ok=True)
sh = lambda *a: subprocess.run(a, capture_output=True, text=True)
FNT = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "fonts/Inter-Bold.ttf") if os.path.exists(f)), None)
font = ImageFont.truetype(FNT, 17) if FNT else ImageFont.load_default()
ok, listy = 0, {}
P.sort(key=lambda x: (x["src"], x["s"])); cur = None
# запись телефона в HDR (HLG) переводим в обычный цвет тем же способом, что scripts/montage.py, иначе в ролике кусок выходит блёклым (29.12.2026)
TM = "zscale=t=linear:npl=250,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=2,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.06:saturation=1.15"
CV = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
for x in P:
    loc = "src/f" + os.path.splitext(x["src"])[1]
    if x["src"] != cur: sh("rclone", "copyto", B + x["src"], loc); cur = x["src"]
    trc = sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", loc).stdout.strip().split(",")[0]
    hdr = f"setparams=colorspace=bt2020nc:color_primaries=bt2020:color_trc={trc}," + TM if trc in ("arib-std-b67", "smpte2084") else "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
    d = f"{O}/{x['tema']}"; os.makedirs(d, exist_ok=True); out = f"{d}/{x['name']}.mp4"
    vf = f"scale='if(gt(a,9/16),-2,1080)':'if(gt(a,9/16),1920,-2)':flags=lanczos,crop=1080:1920:(iw-1080)*{x.get('cx') or .5}:(ih-1920)/2,fps=30"
    if x.get("okno"):                                       # приблизить: [x, y угла в кадре 1080x1920, во сколько раз]
        X, Y, z = x["okno"]; w, h = round(540 * z) * 2, round(960 * z) * 2
        vf = f"scale='if(gt(a,9/16),-2,{w})':'if(gt(a,9/16),{h},-2)':flags=lanczos,crop=1080:1920:(iw-{w})/2+{int(X * z)}:{int(Y * z)},fps=30"
    vf += "," + hdr
    if x.get("blur"): vf += "," + x["blur"]
    r = sh("ffmpeg", "-nostdin", "-v", "error", "-ss", str(x["s"]), "-i", loc, "-t", str(x["d"]), "-an", "-vf", vf, "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", *CV, "-movflags", "+faststart", "-y", out)
    if r.returncode: print("сбой", ok, r.stderr[-200:]); continue
    if x.get("nomer"):                                      # замазать номер машины
        r = sh(sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "nomer.py"), out, "z.mp4", *x["nomer"].split())
        if r.returncode: os.path.exists(out) and os.remove(out); print("сбой номера", ok); continue
        shutil.move("z.mp4", out)
    if len(sys.argv) > 2: sh("ffmpeg", "-nostdin", "-v", "error", "-i", out, "-vf", "fps=3,scale=150:-2,tile=12x3", "-frames:v", "1", "-y", f"{sys.argv[2]}/{ok:02d}.jpg")   # густая проверка глазами
    ok += 1; fr = []
    for k in range(6):
        sh("ffmpeg", "-nostdin", "-v", "error", "-ss", f"{x['d'] * (k + .5) / 6:.2f}", "-i", out, "-frames:v", "1", "-vf", "scale=168:-2", "-y", "k.jpg")
        fr.append(Image.open("k.jpg").copy())
    listy.setdefault(x["tema"], []).append((x, fr))
for t, L in listy.items():
    S = Image.new("RGB", (6 * 170, len(L) * 326), "white"); dr = ImageDraw.Draw(S)
    for i, (x, fr) in enumerate(L):
        dr.text((4, i * 326 + 3), f"{x['name']}  ·  {x['d']} с", fill="black", font=font)
        for k, im in enumerate(fr): S.paste(im, (k * 170, i * 326 + 25))
    N = os.path.basename(sys.argv[1]).replace("plan_", "").replace(".json", ""); S.save(f"{O}/{t}/_лист {N}.jpg", quality=84)
sh("rclone", "copy", O, B + "Вставки/Живые кадры", "--transfers", "6"); print("нарезано", ok, "из", len(P))

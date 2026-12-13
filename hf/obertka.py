# Склейка нового вида (решение Евгения 02–03.12.2026): живой хук его голосом на карточке → склейка из архива
# (уже смонтированная skleiki.yml, без карточки-призыва) → концовка его голосом на сайт на такой же карточке.
# Карточки — те же, что у перезапусков (hf/perezapusk.py: надписи влетают, картинки со «вжиком», субтитры по словам).
# Запуск (ves-bash, rclone remote montazh:): python3 hf/obertka.py hf/skleiki/obertka_0412.json [номера через запятую]
import re
import json, os, subprocess, sys

_src = open(os.path.join(os.path.dirname(__file__), "perezapusk.py")).read().split('os.makedirs("pz"')[0]
exec(_src)   # card, hook_card, word_times, groups, sh, dur, W, H …

L = json.load(open(sys.argv[1])); ONLY = [x for x in (sys.argv[2].split(",") if len(sys.argv) > 2 else []) if x]
AF = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:"
      "start_threshold=-45dB:start_silence=0.15,areverse,atempo=1.2,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000")
VF = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p"

def golos(src, wav):
    sh("ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-af", AF, "-ac", "2", wav)

os.makedirs("ob", exist_ok=True); os.makedirs("pr", exist_ok=True)
for it in L:
    n = it["n"]
    if ONLY and n not in ONLY: continue
    w = f"ob/{n}"; os.makedirs(w, exist_ok=True); e = f"{w}/end"; os.makedirs(e, exist_ok=True)
    sh("rclone", "copyto", f"montazh:Брокер/Хуки/{it['hook']}", f"{w}/hook.mp4")
    sh("rclone", "copyto", f"montazh:Брокер/Хуки/Концовки/{it['end']}", f"{e}/end.mp4")
    sh("rclone", "copy", f"montazh:{it['body']}", f"{w}/body", "--include", "*.mp4", "--include", "обложка.jpg", "--include", "упаковка.txt")
    body = next(f"{w}/body/{x}" for x in os.listdir(f"{w}/body") if x.startswith("!!!") and x.endswith(".mp4"))
    # 13.12.2026: картинки из списка BAD (английские бланки, чужие документы) — сборку не пускаем
    _bad = re.search(r"BAD = (\{.*?\})", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "zamena_kartinok_perezapusk.py")).read(), re.S)
    _bad = eval(_bad.group(1)) if _bad else set()
    for _k in [it.get("img"), it.get("end_img")] + list(it.get("imgs") or []):
        if _k and os.path.basename(_k) in _bad: raise SystemExit(f"КАРТИНКА ИЗ СПИСКА BAD: {_k} в {it.get('n')} — заменить")
    sh("rclone", "copyto", f"montazh:Брокер/Вставки/Предметы_ov/{it['img']}", f"{w}/img.jpg")
    sh("rclone", "copyto", f"montazh:Брокер/Вставки/Предметы_ov/{it['end_img']}", f"{e}/img.jpg")
    # хук
    golos(f"{w}/hook.mp4", f"{w}/hook.wav"); D = dur(f"{w}/hook.wav") + 0.3
    hook_card(it, w, D)
    # концовка — та же карточка, свои надписи
    golos(f"{e}/end.mp4", f"{e}/hook.wav"); DE = dur(f"{e}/hook.wav") + 0.5
    hook_card({"l1": it.get("e1", "KALMYKOVGROUP.COM"), "l2": it.get("e2", "ССЫЛКА В ШАПКЕ"), "l3": it.get("e3", ""),
               "img": it["end_img"], "imgs": [], "text": it["end_text"]}, e, DE)
    # тело: без кадра-обложки в первые 0,12 с. 13.12.2026: раньше резали 0,15 с вместе со звуком — первое слово тела
    # съедалось («Как» → «Ох» в 92, «Хочешь» → «Чешь» в 87). Теперь звук целиком, а первые 0,15 с картинки —
    # стоп-кадр с 0,15 с (синхрон губ не сдвигается)
    sh("ffmpeg", "-v", "error", "-y", "-i", body, "-vf", "trim=start=0.15,setpts=PTS-STARTPTS,tpad=start_duration=0.15:start_mode=clone," + VF,
       "-af", "aresample=48000,afade=t=in:d=0.01",
       "-ac", "2", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", f"{w}/b.mp4")
    name = f"{n} {it['name']}"
    out = f"{w}/!!! {name}.mp4"
    sh("ffmpeg", "-v", "error", "-y", "-i", f"{w}/a.mp4", "-i", f"{w}/b.mp4", "-i", f"{e}/a.mp4", "-filter_complex",
       "[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "17",
       "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    dest = "montazh:" + it["dest"]
    sh("rclone", "copyto", out, f"{dest}/!!! {name}.mp4")
    cov = f"{w}/body/обложка.jpg"
    if not os.path.exists(cov):
        sh("ffmpeg", "-v", "error", "-y", "-ss", "0.2", "-i", out, "-frames:v", "1", "-q:v", "2", cov)
    sh("rclone", "copyto", cov, f"{dest}/обложка.jpg")
    if it.get("upak"):
        open(f"{w}/упаковка.txt", "w").write(it["upak"]); sh("rclone", "copyto", f"{w}/упаковка.txt", f"{dest}/упаковка.txt")
    # кадры для проверки: начало (хук → тело) и конец (тело → концовка)
    T = dur(out); DB = dur(f"{w}/b.mp4")
    sh("ffmpeg", "-v", "error", "-y", "-i", out, "-t", f"{D + 6:.1f}", "-vf", "fps=2,scale=180:-2,tile=8x2", "-frames:v", "1", f"pr/{n}_a.jpg")
    sh("ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, D + DB - 4):.2f}", "-i", out, "-vf", "fps=2,scale=180:-2,tile=8x2", "-frames:v", "1", f"pr/{n}_z.jpg")
    print(f"{name}: хук {D:.1f} с + тело {DB:.1f} с + концовка {DE:.1f} с = {T:.1f} с")
    if os.environ.get("NO_CHECK") != "1":
        subprocess.run(["bash", os.path.join(os.environ.get("GITHUB_WORKSPACE", "."), "scripts/proverka_stykov_shag.sh"),
                        out, it["dest"], f"obertka_{n}", ""])

# Опись 2: видео — что в кадре по секундам + речь дословно, фото — одна строка. Модели бесплатные, работают на самой машине,
# наружу кадры не уходят. Итог — results.jsonl и ленты кадров на Диске. В журнал только числа (репозиторий публичный).
import base64, glob, hashlib, io, json, os, re, subprocess, sys, time, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageOps
Image.MAX_IMAGE_PIXELS = None
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except Exception: pass
SHARD = int(os.environ["SHARD"]); RUN = os.environ["RUN"]; OUT = "out"; t0 = time.time(); BUDGET = float(os.environ.get("BUDGET", 19500))
for d in (OUT + "/lenty", "w"): os.makedirs(d, exist_ok=True)
man = [x for x in json.load(open("manifest.json")) if x["shard"] == SHARD]
sh = lambda *a: subprocess.run(a, capture_output=True, text=True)
ZAPRET = " Если это документ, переписка, экран телефона или компьютера, напиши только вид («документ», «скриншот», «чек») и общую тему, а имена, номера, коды, слова и пароли не переписывай."
Q_V = "Это кадр из видео. Опиши по-русски одной короткой фразой, что в кадре: кто (мужчина, женщина, ребёнок, подросток, толпа, никого), что делает, где это, заметные предметы, животные. Только то, что видно, без догадок и без вступления." + ZAPRET
Q_P = "Опиши фото по-русски одной-двумя короткими фразами: что на нём, где это, есть ли люди (мужчина, женщина, ребёнок, подросток, толпа, никого), заметные предметы, животные, вывески, день или ночь. Только то, что видно, без догадок и без вступления." + ZAPRET

def ask(im, q, n=110):
    im = im.convert("RGB"); im.thumbnail((512, 512)); b = io.BytesIO(); im.save(b, "JPEG", quality=88)
    body = {"messages": [{"role": "user", "content": [{"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()}}, {"type": "text", "text": q}]}],
            "max_tokens": n, "temperature": 0.1, "repeat_penalty": 1.1}
    r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions", json.dumps(body).encode(), {"content-type": "application/json"}), timeout=400))
    return re.sub(r"\s+", " ", r["choices"][0]["message"]["content"]).strip()

def small(im):   # отпечаток кадра: похожие кадры подряд второй раз не описываем
    a = np.asarray(im.convert("L").resize((24, 24)), np.float32); return (a - a.mean()) / (a.std() + 6)

wm = None
def rech(loc):
    global wm
    if wm is None:
        from faster_whisper import WhisperModel
        wm = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4, download_root="models")
    pcm = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", loc, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    if len(a) < 16000: return "", ""
    segs, info = wm.transcribe(a, beam_size=2, vad_filter=True, condition_on_previous_text=False)
    out = [f"[{int(s.start)}] {s.text.strip()}" for s in segs if s.no_speech_prob < 0.85 and not re.search(r"Субтитры|Редактор субтитров|DimaTorzok|Продолжение следует|Amara\.org", s.text)]
    return " ".join(out), info.language

def meta(loc, name):
    m = json.loads(sh("exiftool", "-j", "-n", "-api", "LargeFileSupport=1", loc).stdout or "[{}]")[0]
    w = None
    x = re.search(r"(20\d\d)(\d\d)(\d\d)[_-](\d\d)(\d\d)(\d\d)", name)
    if x: w = f"{x[1]}-{x[2]}-{x[3]} {x[4]}:{x[5]}:{x[6]}"
    for k in ("DateTimeOriginal", "CreateDate", "MediaCreateDate"):
        if not w and m.get(k) and not str(m[k]).startswith("0000"): w = str(m[k])[:19].replace(":", "-", 2)
    g = None
    try:
        la, lo = float(m["GPSLatitude"]), float(m["GPSLongitude"])
        if abs(la) + abs(lo) > .01:
            import reverse_geocoder as rg
            r = rg.search([(la, lo)], mode=1)[0]; g = [round(la, 4), round(lo, 4), r["name"], r["cc"]]
    except Exception: pass
    return w, g, " ".join(str(m.get(k, "")) for k in ("Make", "Model")).strip()

def video(loc, rec, key):
    p = json.loads(sh("ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", loc).stdout or "{}")
    v = next((s for s in p.get("streams", []) if s.get("codec_type") == "video"), None); au = any(s.get("codec_type") == "audio" for s in p.get("streams", []))
    d = float(p.get("format", {}).get("duration", 0) or 0); rec["dur"] = round(d, 1)
    if au and d > 1.5: rec["speech"], rec["lang"] = rech(loc)
    if not v: return
    step = 2 if d <= 60 else (3 if d <= 180 else (6 if d <= 600 else d / 100))
    fr, t = [], min(0.4, d / 4)
    while t < d and len(fr) < 110:
        f = "w/k.jpg"
        if os.path.exists(f): os.remove(f)
        sh("ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.2f}", "-i", loc, "-frames:v", "1", "-vf", "scale='if(gt(iw,ih),768,-2)':'if(gt(iw,ih),-2,768)'", "-q:v", "3", "-y", f)
        if os.path.exists(f): fr.append((t, Image.open(f).convert("RGB").copy()))
        t += step
    if not fr: return
    w, h = fr[0][1].size; rec["orient"] = "верт" if h > w else ("гор" if w > h else "квадрат")
    keep, last = [], None                       # берём кадр, когда картинка заметно сменилась
    for t, im in fr:
        s = small(im)
        if last is None or float((s * last).mean()) < 0.72: keep.append((t, im)); last = s
    cap = 6 if d <= 20 else (10 if d <= 60 else (14 if d <= 180 else 20))
    if len(rec.get("speech") or "") > 9 * d: cap = min(cap, 5)            # человек говорит в камеру: важны слова, хватит 5 кадров
    if re.match(r"(Опубликованные|Готовые|К публикации|На проверке|На потом|Архив для|Хуки|Архив Telegram)", rec["path"]): cap = 3
    if len(keep) > cap: keep = [keep[round(i * (len(keep) - 1) / (cap - 1))] for i in range(cap)]
    rec["kadry"] = [[round(t), ask(im, Q_V)] for t, im in keep]
    c = [fr[round(i * (len(fr) - 1) / 7)] for i in range(8)] if len(fr) > 8 else fr
    L = Image.new("RGB", (200 * len(c), 356), "white"); dr = ImageDraw.Draw(L)
    for i, (t, im) in enumerate(c):
        im = im.copy(); im.thumbnail((198, 354)); L.paste(im, (i * 200, 0)); dr.rectangle((i * 200, 0, i * 200 + 40, 12), fill="black"); dr.text((i * 200 + 2, 0), f"{t:.0f} c".replace("c", "s"), fill="yellow")
    L.save(f"{OUT}/lenty/{key}.jpg", quality=74)

fo = open(f"{OUT}/results_{RUN}_{SHARD:02d}.jsonl", "a", encoding="utf-8"); n = err = 0
def save(): sh("rclone", "copy", OUT, os.environ["D"], "--transfers", "8")
for it in man:
    if time.time() - t0 > BUDGET: break
    key = hashlib.md5(it["path"].encode()).hexdigest()[:16]; loc = "w/f" + os.path.splitext(it["path"])[1].lower()
    rec = {k: it[k] for k in ("path", "size", "fid", "kind", "mod")}; rec["key"] = key; t1 = time.time()
    try:
        r = sh("rclone", "copyto", "montazh:Брокер/" + it["path"], loc, "--retries", "3")
        if r.returncode or not os.path.exists(loc): raise RuntimeError("скачать " + r.stderr[-200:])
        rec["when"], rec["geo"], rec["camera"] = meta(loc, os.path.basename(it["path"]))
        if it["kind"] == "video": video(loc, rec, key)
        else:
            im = ImageOps.exif_transpose(Image.open(loc)).convert("RGB"); rec["orient"] = "верт" if im.height > im.width else "гор"
            im.thumbnail((768, 768)); rec["foto"] = ask(im, Q_P)
            im.thumbnail((300, 300)); im.save(f"{OUT}/lenty/{key}.jpg", quality=72)
    except Exception as e:
        rec["error"] = repr(e)[-300:]; err += 1
    for f in glob.glob("w/*"): os.remove(f)
    rec["sec"] = round(time.time() - t1, 1)
    fo.write(json.dumps(rec, ensure_ascii=False) + "\n"); fo.flush(); n += 1
    if n == 20 and err == 20: print('::error::первые 20 файлов подряд с ошибкой, машина неисправна'); save(); sys.exit(1)   # не жечь всю долю впустую
    if n % 25 == 0: save(); print(f"машина {SHARD}: {n} из {len(man)}, ошибок {err}, {int(time.time() - t0)} с", flush=True)
save(); print(f"::notice::машина {SHARD}: готово {n} из {len(man)}, ошибок {err}, {int(time.time() - t0)} с")

# Опись 2 (28.12.2026, просьба Евгения): каждое видео по секундам и дословно, каждое фото — своей строкой.
# Берёт все съёмки и ролики «Брокера», делит на шарды. Уже описанное (results.jsonl в папке итогов) пропускает.
# Репозиторий публичный: имён файлов и текстов в журнал не печатать, только числа.
import json, os, re
N = int(os.environ.get("SHARDS", 12)); WHAT = os.environ.get("WHAT", "video"); ONLY = os.environ.get("ONLY", ""); LIM = int(os.environ.get("LIMIT", "0"))
VID = (".mp4", ".mov", ".3gp", ".mkv", ".avi", ".webm", ".m4v", ".mts"); PH = (".jpg", ".jpeg", ".png", ".webp", ".heic")
# рабочие, старые и служебные копии не описываем
SKIP = re.compile(r"^(работа|На удаление|Старые версии|Резерв до HF|Бэкап|скрипты|Образцы|Вставки|Обложк|_оригиналы|Архив проекта|Посты/Карусел|Посты/_|Посты/Сторис|Посты/Чеки)")
PHOTO_OK = re.compile(r"^(Архив Google Фото/|Посты/Фото/|Посты/Цены/)")
def main():
    done = set(json.load(open("done.json"))) if os.path.exists("done.json") else set()
    items = []
    for x in json.load(open("all.json")):
        p, n = x["Path"], x["Name"].lower()
        if SKIP.match(p) or "_служебное" in p or not x["Size"]: continue
        k = "video" if n.endswith(VID) else ("photo" if n.endswith(PH) else "")
        if not k or (WHAT != "all" and k != WHAT) or (k == "photo" and not PHOTO_OK.match(p)): continue
        if ONLY and not re.search(ONLY, p): continue
        if f"{p}|{x['Size']}" in done or f"{x.get('ID', '')}|{x['Size']}" in done: continue   # перенесли в другую папку — id тот же
        items.append({"path": p, "size": x["Size"], "fid": x.get("ID", ""), "kind": k, "mod": x["ModTime"][:19]})
    PO = [r"^Сырые/", r"^Архив Google Фото/(2026/(11|12)|2025/12)", r"^(Хуки|Куски|Архив Telegram|Видеогайд)", r"^(Готовые|К публикации|На проверке|На потом|Архив для)", r"^Посты/Фото/",
          r"^Опубликованные", r"^Архив Google Фото/202[56].*", r"^Архив Google Фото/.*\.(mp4|mov|3gp|m4v|mkv|avi)$", r"^Архив Google Фото"]   # сначала то, что нужнее монтажу
    pri = lambda p: next((n for n, r in enumerate(PO) if re.search(r, p, re.I)), 9)
    items.sort(key=lambda i: (pri(i["path"]), i["kind"] != "video", i["path"]))
    if LIM: items = items[:: max(1, len(items) // LIM)][:LIM]
    m = max(1, min(N, len(items), 1 + len(items) // 8))   # мало нового — мало машин
    load = [0.0] * m
    w = lambda i: i["size"] / 25e6 + (60 if i["kind"] == "video" else 12)   # секунды: скачать + описать
    for i in items:                                         # по порядку важности, на самую свободную машину
        k = load.index(min(load)); i["shard"] = k; load[k] += w(i)
    json.dump(items, open("manifest.json", "w"), ensure_ascii=False)
    print(f"к описанию {len(items)}, уже было {len(done)}, машин {m}")
    print("matrix=" + json.dumps(list(range(m)) if items else []))


if __name__ == "__main__": main()

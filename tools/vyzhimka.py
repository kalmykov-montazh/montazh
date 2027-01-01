#!/usr/bin/env python3
"""Выжимки для Threads, X и Bluesky (решение Евгения 01.01.2027: «не просто сократить, а именно выжимку»).

Роликов в этих трёх сетях со 2.01.2027 нет, вместо каждого ролика выходит короткий текст. И каждая новость и сильный пост
из Facebook идёт туда же выжимкой: самая важная мысль целиком, с цифрой и с тем, кого это касается. Обрезать начало нельзя.

Что делает за один запуск:
  1. «Посты/Соцсети/_ждёт/*.json» — посты, которые уже вышли в Facebook (кладёт textposts.py). Пишет выжимку и кладёт
     готовое задание в «Посты/Соцсети», отправляет его blotato.py. Не успел за 3 часа — blotato.py сам отправит запасной текст.
  2. Ролики на сегодня и завтра из _план.json: слушает ролик, пишет выжимку в «Посты/Соцсети/_ролики/<папка>.json».
     Файл можно положить и руками заранее (поля threads и korotko), тогда робот его не переписывает.
     В день выхода ролика кладёт задание с временем (SLOTY).
Тексты проверяют скрипт анти-палево, длина и цифры: каждая цифра выжимки обязана быть в исходном тексте.
Запуск: python3 tools/vyzhimka.py [--proba]   (проба: пишет в «_проба», в сети ничего не уходит)
"""
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
TEKST_S = "2027-01-02"
SOC = "montazh:Брокер/Посты/Соцсети"
PUB = "montazh:Брокер/К публикации"
SLOTY = ["08:40", "13:20", "16:20", "20:20", "21:05", "23:25", "12:35", "15:10"]  # больше на вечер: после 21:00 тексты читают чаще
MAX_TH, MIN_TH, MAX_KOR, MIN_KOR = 450, 180, 260, 90
SETI = ("threads", "twitter", "bluesky")
PROBA = "--proba" in sys.argv

ZADANIE = """

# ЗАДАНИЕ: ВЫЖИМКА ДЛЯ THREADS, X И BLUESKY
Тебе дают исходный текст: пост из Facebook или распознанную речь ролика с его описанием. Сделай из него 2 текста.
Это выжимка по смыслу. Человек видит только её и должен понять всё без ролика и без полного поста.
1. Найди в исходнике самое больное место: где человек теряет деньги, время или право, либо что его удивит. Начни сразу с него, первой фразой.
2. Оставь одну мысль. Главная цифра, кого это касается и при каком условии обязаны остаться. Второстепенное выкинь целиком.
3. Цифры бери только из исходника, сам ничего не считай и не добавляй. Фактов, которых в исходнике нет, не пиши.
4. Закончи фактом или тем, что человеку проверить. Без призывов, рекламы, ссылок, «подпишитесь», «шапка профиля», «в видео», «в ролике», «подробности ниже».
5. Чётких советов по закону не давай: говорим, как по закону, а решает человек сам.
6. Речь распознана машиной, в ней бывают ошибки: «коммунидат» это комунидад. Испанские слова пиши правильно, а где можно, по-русски. Мат и «ты» к читателю не переноси, к читателю всегда на «вы».
7. «Я» ставь, только если в исходнике это рассказ самого Евгения о себе.
Текст ТРЕДС: от 250 до 430 знаков, 2–3 абзаца через пустую строку.
Текст КОРОТКО (X и Bluesky): от 120 до 215 знаков одним или двумя абзацами, та же мысль, написанная заново, целыми фразами. Последней отдельной строкой 2 хештега по теме, по-русски, строчными, например #испания #аренда
Тире не ставь, двоеточие не больше одного, точки в конце последней фразы текста нет.
Верни ровно так, без пояснений:
===ТРЕДС===
текст
===КОРОТКО===
текст

#испания #тема
===КОНЕЦ===

Образец. Исходник: «Купили квартиру в Испании, а вместе с ней долги прежнего хозяина за комунидад. По закону за текущий год и ещё 3 года назад. Запросите у продавца справку, её выдаёт управляющая компания дома».
===ТРЕДС===
Вы купили квартиру в Испании, а через месяц управляющая компания просит оплатить долг прежнего хозяина за общие расходы дома. И по закону она права.

На нового владельца переходят долги за текущий год и ещё за 3 года до него. До сделки у продавца просят справку, что долга перед домом нет. Её выдаёт администратор дома, и лучше увидеть её раньше, чем вы переведёте деньги
===КОРОТКО===
Вместе с квартирой в Испании к вам переходят долги прежнего хозяина перед домом, за текущий год и ещё за 3 года. До сделки попросите у продавца справку, что долга нет

#испания #недвижимость
===КОНЕЦ==="""


def dlina(t, seti=True):
    """Threads: эмодзи за 4. X: всё, кроме обычных букв и знаков, за 2 (€, эмодзи, …). Для короткого берём счёт X, он строже."""
    if seti:
        return sum(4 if ord(c) > 0xFFFF else 1 for c in t)
    return sum(1 if o <= 4351 or 8192 <= o <= 8205 or 8208 <= o <= 8223 or 8242 <= o <= 8247 else 2 for o in map(ord, t))


def cifry(t):
    t = re.sub(r"(?<=\d)[\s\u00a0\u202f.](?=\d{3}(?!\d))", "", t)
    return {x.replace(".", ",").lstrip("0") or "0" for x in re.findall(r"\d+(?:[.,]\d+)?", t)}


REKLAMA = re.compile(r"(?i)подпи[сш]|шапк|ссылк|в (этом )?(видео|ролик)|смотрите|https?:|www\.|kalmykovgroup|напишите в комм|в личк")


def oshibki(th, kor, ishodnik, skript=None):
    """Пустой список — можно отправлять."""
    o = []
    telo = re.sub(r"(?m)^\s*(#\S+\s*)+$", "", kor).strip()
    if not MIN_TH <= dlina(th) <= MAX_TH:
        o.append(f"ТРЕДС: {dlina(th)} знаков, нужно от {MIN_TH} до {MAX_TH}")
    if not MIN_KOR <= dlina(kor, False) <= MAX_KOR:
        o.append(f"КОРОТКО вместе с хештегами: {dlina(kor, False)} знаков, нужно от {MIN_KOR} до {MAX_KOR}")
    if "#" in th:
        o.append("ТРЕДС: хештегов быть не должно")
    est = cifry(ishodnik)
    for imya, t in (("ТРЕДС", th), ("КОРОТКО", telo)):
        chuzhie = [c for c in cifry(t) if c not in est and not (c.isdigit() and int(c) <= 12)]  # «три года» → 3
        if chuzhie:
            o.append(f"{imya}: этих цифр нет в исходнике: {', '.join(sorted(chuzhie))}")
        if REKLAMA.search(t):
            o.append(f"{imya}: убери призыв или отсылку «{REKLAMA.search(t).group(0)}»")
        if skript:
            ok, otchet = skript(t)
            if not ok:
                o.append(f"{imya}, скрипт проверки:\n" + otchet)
    return o




def napisat(N, ishodnik, chto):
    def razbor(otvet):
        b, _ = N.sekcii(otvet)
        return N.chistka((b.get("ТРЕДС") or [""])[0]), N.chistka((b.get("КОРОТКО") or [""])[0])

    def proverka(otvet):
        o = oshibki(*razbor(otvet), ishodnik, N.proverit)
        return not o, "\n".join(o)
    system = N.GOLOS + ZADANIE
    otvet, msgs = N.claude(system, [{"role": "user", "content": f"Исходник ({chto}):\n\n{ishodnik}"}], search=False, model=N.MODEL_DESHEVLE)
    for i in range(4):
        ok, otchet = proverka(otvet)
        if ok and not N.oborvan(otvet):
            return razbor(otvet)
        if i == 3:
            return None
        otvet, _ = N.claude(system, [{"role": "user", "content": f"Исходник ({chto}):\n\n{ishodnik}\n\nТвой ответ:\n\n{otvet}\n\n"
                                      f"Проверка нашла ошибки. Исправь их, смысл сохрани, пришли ответ целиком в том же виде.\n\n{otchet}"}],
                            search=False, model=N.MODEL_DESHEVLE)


def zadanie(imya, th, kor, **esche):
    return dict({"name": imya, "texts": {"threads": th, "twitter": kor, "bluesky": kor}}, **esche)


def den_rolikov(plan, den):
    """[(папка, время текста)] — ролики дня по порядку выхода."""
    r = sorted((v.get("time", ""), n) for n, v in plan.items() if v.get("platform", "fb") == "fb" and v.get("date") == den)
    vremya = sorted(SLOTY[:max(6, min(len(r), len(SLOTY)))]) if len(r) >= 6 else sorted(SLOTY[:6])[-len(r):] if r else []
    return [(n, vremya[i]) for i, (_, n) in enumerate(r[:len(vremya)])]


def rasslyshat(papki):
    """Речь роликов. Ставит распознавание, только если есть что слушать."""
    import numpy as np
    sh = lambda *c: subprocess.run(c, capture_output=True, text=True)
    if sh("which", "ffmpeg").returncode:
        sh("bash", "-c", "sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg")
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sh(sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "faster-whisper")
        from faster_whisper import WhisperModel
    m, out = WhisperModel("medium", device="cpu", compute_type="int8"), {}
    for n in papki:
        d = Path("/tmp/roliki") / re.sub(r"\W", "_", n)
        d.mkdir(parents=True, exist_ok=True)
        sh("rclone", "copy", f"{PUB}/{n}", str(d), "--include", "!!!*.mp4", "--include", "упаковка.txt")
        v = next(iter(d.glob("*.mp4")), None)
        if not v:
            print("::warning::ролик не скачался"); continue
        sh("ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(v), "-ac", "1", "-ar", "16000", "-f", "s16le", str(d / "a.raw"))
        a = np.fromfile(d / "a.raw", dtype=np.int16).astype(np.float32) / 32768
        rech = " ".join(x.text.strip() for x in m.transcribe(a, language="ru")[0])
        v.unlink()
        up = (d / "упаковка.txt").read_text(encoding="utf-8-sig") if (d / "упаковка.txt").exists() else ""
        if len(rech) > 80:
            out[n] = f"Речь ролика:\n{rech}\n\nОписание ролика:\n{re.sub(r'#\S+', '', up).strip()}"
    return out


def main():
    import novosti_robot as N
    N.METKA = "vyzhimka"
    kuda = SOC + ("/_проба" if PROBA else "")
    cat = lambda p: json.loads(N.sh("rclone", "cat", p) or "{}")
    put = lambda d, p: N.rclone_put(json.dumps(d, ensure_ascii=False, indent=1), p)
    plohie = 0
    # 1. посты, которые уже вышли в Facebook
    for f in N.rclone_ls(f"{SOC}/_ждёт"):
        if not f.endswith(".json"):
            continue
        j = cat(f"{SOC}/_ждёт/{f}")
        if not j.get("polnyy"):
            continue
        r = napisat(N, j["polnyy"], "пост из Facebook")
        if not r:
            plohie += 1
            continue                                # запасной текст через 3 часа поставит blotato.py
        if not PROBA and f not in N.rclone_ls(f"{SOC}/_ждёт"):
            continue                                # пока писали, blotato.py уже отправил запасной
        if not PROBA:
            N.sh("rclone", "moveto", f"{SOC}/_ждёт/{f}", f"{SOC}/_ждёт/готово/{f}", check=True)  # сначала убрать, потом отдать: дублей не будет
        put(zadanie(j["name"], *r), f"{kuda}/{f}")
    # 2. ролики
    plan = cat(f"{PUB}/_задания/_план.json")
    est = set(N.rclone_ls(f"{SOC}/_ролики"))
    dni = [d for d in (N.DAY, (N.NOW + datetime.timedelta(days=1)).strftime("%Y-%m-%d")) if d >= TEKST_S]
    nado = [n for d in dni for n, _ in den_rolikov(plan, d) if f"{n}.json" not in est]
    for n, ish in (rasslyshat(nado) if nado else {}).items():
        r = napisat(N, ish, "ролик")
        if not r:
            plohie += 1
            continue
        put({"threads": r[0], "korotko": r[1], "ot": "робот"}, f"{kuda}/_ролики/{n}.json")
    est = set(N.rclone_ls(f"{SOC}/_ролики"))
    if not PROBA and N.DAY >= TEKST_S:
        for n, chas in den_rolikov(plan, N.DAY):
            if f"{n}.json" not in est:
                continue
            j = cat(f"{SOC}/_ролики/{n}.json")
            if j.get("otdan") or not j.get("threads"):
                continue
            j["otdan"] = f"{N.DAY} {chas}"
            put(j, f"{SOC}/_ролики/{n}.json")       # отметка до отправки: второй раз не выйдет
            put(zadanie("ролик " + n, j["threads"], j["korotko"], rolik=True, at=f"{N.DAY} {chas}"), f"{SOC}/{N.DAY} ролик {n}.json")
    print(f"готово, не получилось выжимок: {plohie}")
    if plohie:
        print(f"::warning::не прошли проверку: {plohie}, повторю в следующий запуск")


if __name__ == "__main__":
    main()

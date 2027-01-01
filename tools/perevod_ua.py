#!/usr/bin/env python3
"""Украинская версия новостей через Claude API (решение Евгения 05.12.2026).

Робот берёт русские новости «000 ДД.ММ тема.txt» из папки in_dir и пишет украинский текст
с тем же именем в out_dir. Платится из бесплатных API-кредитов подписки Ultra (200 $ в месяц),
недельный лимит Claude не тратит.

Пока идёт проверка (с 05.12.2026), out_dir — «Новости UA робот (проверка)»: робот работает
параллельно с задачей «FB: новости дня», ничего не публикует, Claude сравнивает качество.

Запуск: python3 tools/perevod_ua.py <in_dir> <gotovo.txt> <out_dir>
  gotovo.txt — имена, у которых украинская версия уже есть (каждое с новой строки)
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rashod_ua

MODEL = os.environ.get("PEREVOD_MODEL", "claude-opus-5-6")
API = "https://api.anthropic.com/v1/messages"

PRAVILA = """Ты переводишь новостной пост Евгения Калмыкова (Валенсия, соцсети про жизнь в Испании) с русского на украинский. Пост уйдёт в украинские группы Facebook.

Как писать:
- Не машинный перевод, а нормальная жива українська мова тем же голосом: те же факты, цифры, даты, суммы, порядок абзацев, эмодзи, пустые строки между абзацами. Первая строка (шапка) — тоже первой
- Без суржика и без русизмов: «є» вместо «являється», «наступний» вместо «слідуючий», «протягом» вместо «на протязі», «брати участь» вместо «приймати участь», «зараз» вместо «щас», «вирішити» вместо «рішити», «відсоток» и т. п.
- Испанские названия, аббревиатуры (NIE, TIE, ВНЖ, BOE, DGT, Renfe) и имена оставлять как в русском тексте
- Числа и суммы не менять. Проценты всегда с периодом, как в оригинале
- Служебные строки в начале, которые начинаются с «@», убрать, КРОМЕ строки «@регион: …». Её оставить первой строкой как есть и дописать через запятую украинские варианты: аліканте, торрев'єх, барселон, малаг, валенсі, мурсі, канар, астурі, мадрид, тенериф — только те, что подходят к уже написанным словам
- Кодовое слово «ВНЖ» оставить: «Напишіть у коментарях «ВНЖ» — підкажу, до кого звернутися» (смысл как в оригинале). Слово «ипотека» → «іпотека» с тем же смыслом концовки. Слово «ДОГОВОР» не ставить
- Без пустых связок («дивіться», «а тепер чесно», «і ось головне», «тримайте»), без «дякую за питання», без ссылок, без точки в конце последней строки («?» и «!» можно)
- Кавычки ставить только там, где они есть в оригинале, своих не добавлять
- Длинное тире « — » не добавлять: если в оригинале его нет, в переводе тоже не должно быть (вместо него запятая или точка)
- Ничего не добавлять от себя и ничего не выкидывать по смыслу. Одно исключение — страна в шапке (правило ниже)
- СТРАНА В ШАПКЕ (10.12.2026, после ~100 злых комментариев под «З 1 січня вік виходу на пенсію доходить до 67 років»: украинцы решили, что это про Украину): в первой строке украинского текста (после «@регион», если она есть) ВСЕГДА должно стоять, что речь об Испании. Если в шапке оригинала страны нет — допиши естественно: «В Іспанії з 1 січня…» или «Іспанія: …» (эмодзи и дату в начале шапки оставь на месте, страну ставь сразу после них). Если «Іспанія/Іспанії/іспанськ…» в шапке уже есть — второй раз не добавлять

Перед ответом перечитай текст целиком как украинский: нет ли русских слов и кальки.
Ответ — ТОЛЬКО готовый украинский текст поста, без пояснений, без кавычек вокруг, без markdown."""


def perevesti(tekst: str, kluch: str) -> str:
    telo = json.dumps({
        "model": MODEL,
        "max_tokens": 16000,
        "system": PRAVILA,
        "messages": [{"role": "user", "content": tekst}],
    }).encode()
    for popytka in range(3):
        req = urllib.request.Request(API, data=telo, headers={
            "x-api-key": kluch,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        })
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                otvet = json.load(r)
            rashod_ua.zapisat("ua-posty", MODEL, otvet)
            chasti = [c.get("text", "") for c in otvet.get("content", []) if c.get("type") == "text"]
            isp = otvet.get("usage", {})
            print(f"  токены: вход {isp.get('input_tokens')}, выход {isp.get('output_tokens')}")
            return "".join(chasti).strip()
        except urllib.error.HTTPError as e:
            soob = e.read().decode(errors="replace")[:300]
            print(f"  ::warning::API {e.code}: {soob}")
            if e.code in (400, 401, 403, 404):
                raise
        except Exception as e:  # сеть
            print(f"  ::warning::сбой сети: {e}")
        time.sleep(20 * (popytka + 1))
    raise RuntimeError("API не ответил за 3 попытки")


def chistka(t: str) -> str:
    t = t.strip().strip("`").strip()
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    # без точки в конце последней строки (многоточие не трогаем)
    if t.endswith(".") and not t.endswith(".."):
        t = t[:-1]
    # «@регион»: убрать повторы слов
    stroki = t.split("\n")
    if stroki and stroki[0].startswith("@регион:"):
        slova = []
        for w in stroki[0][len("@регион:"):].split(","):
            w = w.strip()
            if w and w not in slova:
                slova.append(w)
        stroki[0] = "@регион: " + ", ".join(slova)
        t = "\n".join(stroki)
    return strana_v_shapke(t)


def strana_v_shapke(t: str) -> str:
    """10.12.2026: страховка к правилу «СТРАНА В ШАПКЕ» — если модель всё же не поставила Испанию в первую строку,
    дописываем «В Іспанії » после эмодзи и даты («💶 10 грудня: »). Копия до правки — tools/perevod_ua.py.bak-1012"""
    stroki = t.split("\n")
    i = 1 if stroki and stroki[0].startswith("@регион:") else 0
    while i < len(stroki) and not stroki[i].strip():
        i += 1
    if i >= len(stroki) or re.search(r"іспан|испан", stroki[i], re.I):
        return t
    m = re.match(r"^([^\wА-Яа-яЇїІіЄєҐґ]*(?:\d{1,2} [а-яіїєґ']+: )?)", stroki[i])
    pref = m.group(1) if m else ""
    ostatok = stroki[i][len(pref):]
    # «З 1 січня…» → «В Іспанії з 1 січня…». Латиницу (Renfe, DGT), аббревиатуры (ВНЖ) и города не трогаем
    slovo = ostatok.split(" ")[0]
    vlasnye = r"^(Валенс|Мадрид|Барселон|Андалус|Каталон|Канар|Мурс|Алікант|Малаг|Тенериф|Севіл|Сарагос|Галіс|Астур|Балеар|Майорк|Торрев|Бенідорм|Кастел|Ібіц|Наварр|Країн|Басконі|ЄС|Євро)"
    if (slovo and re.match(r"[А-ЯЇІЄҐ]", slovo) and (len(slovo) == 1 or slovo[1:].islower())
            and not re.match(vlasnye, slovo)):
        ostatok = ostatok[0].lower() + ostatok[1:]
    stroki[i] = pref + "В Іспанії " + ostatok
    print("  шапка без країни — дописав «В Іспанії»")
    return "\n".join(stroki)


def main():
    in_dir, gotovo_txt, out_dir = sys.argv[1:4]
    kluch = os.environ.get("ANTHROPIC_API_KEY", "")
    if not kluch:
        print("::error::нет секрета ANTHROPIC_API_KEY")
        sys.exit(1)
    gotovo = set()
    if os.path.exists(gotovo_txt):
        gotovo = {os.path.basename(s.strip()) for s in open(gotovo_txt, encoding="utf-8") if s.strip()}
    os.makedirs(out_dir, exist_ok=True)
    sdelano = 0
    for imya in sorted(os.listdir(in_dir)):
        # только новости «000 ДД.ММ тема.txt» (рекламные и служебные посты не трогаем)
        if not (re.match(r"^000 \d\d\.\d\d ", imya) and imya.endswith(".txt")):
            continue
        if imya in gotovo:
            continue
        tekst = open(os.path.join(in_dir, imya), encoding="utf-8-sig").read().strip()
        if not tekst:
            continue
        if re.search(r"сеут", imya + tekst[:300], re.I):
            print(f"пропуск (Сеута не переводим): {imya}")
            continue
        print(f"перевожу: {imya}")
        try:
            ua = chistka(perevesti(tekst, kluch))
        except Exception as e:
            print(f"::warning::не перевелось «{imya}»: {e}")
            continue
        if len(ua) < len(tekst) * 0.5:
            print(f"::warning::подозрительно короткий перевод «{imya}» — не записываю")
            continue
        with open(os.path.join(out_dir, imya), "w", encoding="utf-8") as f:
            f.write(ua + "\n")
        sdelano += 1
    print(f"::notice::переведено новостей: {sdelano}")


if __name__ == "__main__":
    main()

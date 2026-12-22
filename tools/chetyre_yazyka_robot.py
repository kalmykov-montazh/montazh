#!/usr/bin/env python3
"""Робот «Сайт: догоняем 4 языка» (эконом-режим, решение Евгения 10.12.2026).

Заменяет задачу Claude «Сайт: догоняем 4 языка (каждый день 03:17)». Каждую ночь доводит ОДНУ статью
kalmykovgroup.com/polezno до всех 4 языков (RU, UA, EN, ES): пишет недостающие версии через Claude API
(бонусные API-кредиты), правит alt-связи, собирает сайт. Больше одной статьи за заход не делает —
Google видит ровный рост («пусть 3 недели, но правильно»).
Индексацию Google делает раз в неделю задача Claude по robot/indeksaciya_ochered.md.

Запуск: python3 tools/chetyre_yazyka_robot.py [--dry]
"""
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("nr", ROOT / "tools" / "novosti_robot.py")
nr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nr)

S = ROOT / "sait"
ZHURNAL = ROOT / "robot" / "chetyre_yazyka_zhurnal.md"
OCHERED = ROOT / "robot" / "indeksaciya_ochered.md"
DRY = "--dry" in sys.argv
nr.METKA = "4yazyka" + ("-dry" if DRY else "")  # учёт расхода API
NOW = nr.NOW
# 22.12.2026: темы только для русскоязычных и украинцев на EN/ES не переводим (решение Евгения 16.12.2026)
NO_INTL = ("rastamozhka", "zashchit", "ukrain", "govoryat-po-russki", "s-chego-nachat-v-ispanii")

# порядок по пользе для Google и партнёрок (из задачи 10.12.2026), остальное — после
PORYADOK = [
    "arenda-avto-bez-depozita-i-kreditnoy-karty-discovercars", "arenda-kvartiry-v-ispanii-polnyy-gayd",
    "propiska-v-ispanii-empadronamiento-kak-sdelat", "nie-i-tie-v-chem-raznitsa-i-kak-prodlit",
    "vremennaya-zashchita-v-ispanii-gde-podat-2026", "arenda-avto-v-aeroportu-valensii",
    "strahovka-pri-arende-avto-v-ispanii", "arenda-avto-na-mesyats-v-ispanii", "kak-proverit-hozyaina-kvartiry-v-ispanii",
    "zalog-i-propiska-pri-vyezde", "mozhet-li-hozyain-voyti-v-kvartiru-bez-razresheniya", "bazovyy-schet-v-banke-ispanii-3-evro",
    "avariynyy-mayachok-v-16-v-ispanii", "prava-na-lodku-bez-ekzamena", "kak-dobratsya-iz-aeroporta-valensii-v-tsentr",
    "kakuyu-esim-vzyat-v-ispaniyu", "arenda-avto-v-ispanii-bez-kreditnoy-karty",
]

SYSTEM = """Ты адаптируешь статьи сайта kalmykovgroup.com (жизнь, переезд, поездки по Испании) на другой язык.
Это не дословный перевод: факты, цифры, суть и структура те же, что в русской статье, а формулировки живые и
естественные для носителя языка. Испанский — как пишут испанцы, к читателю на «tú». Английский — простой и ясный.
Украинский — жива українська, без русизмів. Без ИИ-штампов: без «не X, а Y», без пустых связок, без метафор вместо
прямых слов, без морали в конце, без точки в самом конце текста. Подзаголовки «## » сохраняй. Блок частых вопросов
в конце сохраняй с «### Вопрос?» (UA «## Часті питання», EN «## FAQ», ES «## Preguntas frecuentes»).
Факты о жизни автора не выдумывать."""

SSYLKI_INTL = """ССЫЛКИ В EN/ES-ВЕРСИИ (правило сайта): убрать все ссылки вида kalmykovgroup.com/go/tp/… и любые tpk.ro,
ссылки на Telegram-бот, на юристов, ипотеку, страховку, личных партнёров и русскоязычные сервисы — их нет на EN/ES.
Ссылки DiscoverCars оставить (в испанской версии путь с /es/). Ссылки amazon.es можно оставить.
Внутренние ссылки на русские статьи /polezno/… убрать (или заменить на /en/guides/… /es/guias/…, только если
такая статья точно есть в списке ниже). Кнопки сервисов внизу статьи ставит поле cta шапки — выбери 1–4 ключа
из: flights, hotels, car, car_vlc, transfer, esim, tours, citypass, claim, storage, trains, ferry.
Если статья про чисто российско-украинскую тему (растаможка и т. п.) — сделай общую версию для иностранца в Испании."""



def pochinit_ua(otvet):
    """16.12.2026: механически убираем то, на чём модель спотыкается раз за разом (тире, двоеточия, кавычки
    вокруг названий). Часть «Часті питання» не трогаем. Смысл не меняется, поэтому правим без нового запроса."""
    bl = re.search(r"(===\s*ФАЙЛ\s*===\s*\n)(.*?)(\n===\s*КОНЕЦ\s*===)", otvet, re.S)
    if not bl:
        return otvet
    h, sep, b = bl.group(2).replace("\r\n", "\n").partition("\n---\n")
    if not sep:
        return otvet
    tekst, faq_sep, faq = b.partition("## Часті питання")
    # тире: «X — це Y» → «X це Y», остальные → запятая; одно (первое) оставляем
    tekst = re.sub(r"\s+[—–]\s+(це|є|означає)\b", r" \1", tekst)
    n = [0]
    def tire(m):
        n[0] += 1
        return m.group(0) if n[0] == 1 else ", "
    tekst = re.sub(r"(?<=\S) [—–] (?=\S)", tire, tekst)
    tekst = re.sub(r",\s*,", ",", tekst)
    # двоеточие в конце строки (перед списком) → точка, одно оставляем
    n2 = [0]
    def dvoet(m):
        n2[0] += 1
        return m.group(0) if n2[0] == 1 else "."
    tekst = re.sub(r"(?<![0-9a-z]):(?=[ \t]*$)", dvoet, tekst, flags=re.M)
    # кавычки: первую пару оставляем, остальные «…» снимаем
    n3 = [0]
    def kav(m):
        n3[0] += 1
        return m.group(0) if n3[0] == 1 else m.group(1)
    tekst = re.sub(r"«([^«»\n]{1,80})»", kav, tekst)
    return otvet[:bl.start(2)] + h + sep + tekst + faq_sep + faq + otvet[bl.end(2):]


def s_proverkoi(system, user, proverka, tries=5, model=None, poiskov=6, max_tokens=20000, pochinka=None):
    """Как в novosti_robot, но с большим лимитом вывода (статья UA+RU не влезает в 8000 токенов)."""
    otvet, _ = nr.claude(system, [{"role": "user", "content": user}], model=model, poiskov=poiskov,
                         search=poiskov > 0, max_tokens=max_tokens)
    for i in range(tries):
        if pochinka:
            otvet = pochinka(otvet)
        ok, otchet = proverka(otvet)
        if ok:
            return otvet, True
        nr.log(f"  проверка {i + 1}: СТОП\n{otchet}")
        if i == tries - 1:
            break
        pravka = ("Вот твой готовый ответ:\n\n" + otvet + "\n\nПроверка нашла ошибки. Исправь их, сохрани смысл, факты, "
                  "ссылки и формат целиком (строки-ключи и блоки ===…=== как раньше). Пришли ответ целиком, от начала до ===КОНЕЦ===.\n\n"
                  + otchet + "\n\n" + PRAVILA_PRAVKI)
        otvet, _ = nr.claude(system, [{"role": "user", "content": pravka}], search=False, model=model, max_tokens=max_tokens)
    return otvet, False

PRAVILA_PRAVKI = """ВАЖНО при правке: исправляя одно, не добавляй другое. Во ВСЁМ тексте до «Часті питання» одновременно:
тире (— и –) максимум одно на весь текст, вместо тире пиши запятую, точку или «це»; двоеточие максимум одно, вместо
двоеточия перед списком или пояснением закончи фразу точкой; кавычки только для прямой речи, названия пиши без кавычек;
никаких «не X, а Y» и «…, а не …», говори прямо, что есть. Короткие обрывки вроде «Працює так.» допиши в целое предложение.
Перед ответом сам пересчитай тире и двоеточия."""


def log(s):
    nr.log(s)


def shapka(t):
    h, _, b = t.replace("\r\n", "\n").partition("\n---\n")
    m = {}
    for l in h.splitlines():
        if ":" in l:
            k, v = l.split(":", 1)
            m[k.strip()] = v.strip()
    return m, h, b


def chego_net(slug):
    t = (S / "polezno/_src" / f"{slug}.md").read_text(encoding="utf-8")
    m, _, _ = shapka(t)
    net = []
    if not (S / "polezno/_src_ua" / f"{slug}.md").exists():
        net.append("UA")
    if not any(x in slug for x in NO_INTL):
        if not m.get("alt_en"):
            net.append("EN")
        if not m.get("alt_es"):
            net.append("ES")
    return net


def vybrat():
    vse = sorted(p.stem for p in (S / "polezno/_src").glob("*.md"))
    po_poryadku = [s for s in PORYADOK if s in vse] + [s for s in vse if s not in PORYADOK]
    neudachi = ZHURNAL.read_text(encoding="utf-8") if ZHURNAL.exists() else ""
    for s in po_poryadku:
        if neudachi.count(f"НЕ ВЫШЛО: {s} ") >= 2:  # дважды не вышло — не застреваем, идём дальше
            continue
        n = chego_net(s)
        if n:
            return s, n
    return None, []


def ostalos():
    return sum(1 for p in (S / "polezno/_src").glob("*.md") if chego_net(p.stem))


def razobrat(otvet):
    bl = re.search(r"===\s*ФАЙЛ\s*===\s*\n(.*?)\n===\s*КОНЕЦ\s*===", otvet, re.S)
    return bl.group(1).strip() if bl else None


def proverka_lang(lang, ru_body):
    def f(otvet):
        fajl = razobrat(otvet)
        if not fajl:
            return False, "Нет блока ===ФАЙЛ=== … ===КОНЕЦ===. Пришли ответ строго в формате"
        m, h, b = shapka(fajl)
        osh = []
        if not m.get("title") or not m.get("description"):
            osh.append("в шапке нужны title и description")
        if lang in ("EN", "ES"):
            if not re.fullmatch(r"[a-z0-9-]{8,90}", m.get("slug", "")):
                osh.append("нужна строка slug: адрес латиницей через дефис на языке статьи")
            for k in ("date", "tema", "kind", "cta"):
                if not m.get(k):
                    osh.append(f"в шапке нет {k}")
            if re.search(r"[А-Яа-яЁёІіЇїЄє]", b):
                osh.append("в тексте осталась кириллица")
            if "/go/tp/" in b or "tpk.ro" in b:
                osh.append("остались ссылки /go/tp/ или tpk.ro — убрать")
        if len(b) < 0.6 * len(ru_body):
            osh.append(f"текст {len(b)} знаков, а в русской {len(ru_body)} — слишком коротко, не выкидывай разделы")
        if "tpk.ro" in b:
            osh.append("ссылка tpk.ro — убрать")
        if lang == "UA":
            ok, otchet = nr.proverit(b.split("## Часті питання", 1)[0], statya=True)
            if not ok:
                osh.append("скрипт проверки текста:\n" + otchet)
        return (not osh), "\n".join(osh)
    return f


FORMAT = {
    "UA": """ФОРМАТ ОТВЕТА — только файл, без пояснений:
===ФАЙЛ===
title: заголовок по-украински
description: описание по-украински до 160 знаков
---
<текст статьи по-украински, те же ссылки, что в русской>
===КОНЕЦ===""",
    "EN": """ФОРМАТ ОТВЕТА — только файл, без пояснений:
===ФАЙЛ===
slug: адрес латиницей по-английски под то, что ищут на английском, без года
title: заголовок под английский поисковый запрос (год только если тема меняется: «2026–2027» до 31.12.2026, «2027» после)
description: до 160 знаков
date: {day}
tema: одно слово по-английски (Housing, Documents, Money, Transport, Health, Life)
kind: guide
cta: ключи через запятую
---
<текст статьи по-английски>
===КОНЕЦ===""",
    "ES": """ФОРМАТ ОТВЕТА — только файл, без пояснений:
===ФАЙЛ===
slug: адрес латиницей по-испански под то, что ищут испанцы (empadronamiento, fianza…), без года
title: заголовок под испанский поисковый запрос (год только если тема меняется: «2026–2027» до 31.12.2026, «2027» после)
description: до 160 знаков
date: {day}
tema: одно слово по-испански (Vivienda, Documentos, Dinero, Transporte, Salud, Vida)
kind: guide
cta: ключи через запятую
---
<текст статьи по-испански, к читателю на «tú»>
===КОНЕЦ===""",
}


def napisat(lang, slug, ru_text, ru_body):
    day = NOW.strftime("%Y-%m-%d")
    spisok = ""
    if lang in ("EN", "ES"):
        papka = S / ("en/_src" if lang == "EN" else "es/_src")
        spisok = "Статьи, которые уже есть на этом языке (для внутренних ссылок):\n" + \
                 "\n".join(p.stem for p in sorted(papka.glob("*.md"))) + "\n\n" + SSYLKI_INTL + "\n\n"
    user = (f"Сделай {lang}-версию этой русской статьи сайта (адрес RU: {slug}).\n\n{spisok}"
            f"РУССКАЯ СТАТЬЯ (шапка и текст):\n\n{ru_text}\n\n" + FORMAT[lang].format(day=day))
    otvet, ok = s_proverkoi(SYSTEM, user, proverka_lang(lang, ru_body), tries=5,
                               model=nr.MODEL_DESHEVLE, poiskov=0,
                               pochinka=pochinit_ua if lang == "UA" else None)
    return (razobrat(otvet) if ok else None)


def vstavit_alt(put, kluchi):
    t = put.read_text(encoding="utf-8").replace("\r\n", "\n")
    h, _, b = t.partition("\n---\n")
    for k, v in kluchi.items():
        if re.search(rf"^{k}:", h, re.M):
            h = re.sub(rf"^{k}:.*$", f"{k}: {v}", h, flags=re.M)
        else:
            h = h.rstrip("\n") + f"\n{k}: {v}"
    put.write_text(h + "\n---\n" + b, encoding="utf-8")


def zhurnal(stroka):
    log("ЖУРНАЛ: " + stroka)
    if DRY:
        return
    if not ZHURNAL.exists():
        ZHURNAL.write_text("# Робот «4 языка» — журнал (с 10.12.2026)\n\n", encoding="utf-8")
    with ZHURNAL.open("a", encoding="utf-8") as f:
        f.write(f"- {NOW:%d.%m %H:%M} | {stroka}\n")


def v_ochered(adresa):
    if DRY or not adresa:
        return
    if not OCHERED.exists():
        OCHERED.write_text("# Очередь индексации Google (робот дописывает, задача Claude раз в неделю отправляет)\n"
                           "# строка: дата | адрес | отправлено (пусто = ждёт)\n\n", encoding="utf-8")
    with OCHERED.open("a", encoding="utf-8") as f:
        for a in adresa:
            f.write(f"{NOW:%Y-%m-%d} | {a} | \n")


def segodnya_uzhe():
    """Для запуска из «Будильника» (--avto): сегодня уже была удачная статья или 2 неудачных захода — выходим."""
    if not ZHURNAL.exists():
        return False
    dni = [l for l in ZHURNAL.read_text(encoding="utf-8").splitlines() if l.startswith(f"- {NOW:%d.%m} ")]
    udacha = [l for l in dni if "НЕ ВЫШЛО" not in l and "проба" not in l]
    return bool(udacha) or len(dni) >= 2


def main():
    if "--avto" in sys.argv:
        if NOW.hour < 3:
            print(f"автозапуск: {NOW:%H:%M} по Мадриду, раньше 03:00, пропуск")
            return 0
        if segodnya_uzhe():
            print("автозапуск: сегодня статья уже сделана, пропуск")
            return 0
    slug, net = vybrat()
    if not slug:
        zhurnal("ВСЁ НА 4 ЯЗЫКАХ — делать нечего")
        return 0
    ru_put = S / "polezno/_src" / f"{slug}.md"
    ru_text = ru_put.read_text(encoding="utf-8")
    _, _, ru_body = shapka(ru_text)
    log(f"статья {slug}, нет: {', '.join(net)}")
    gotovo, adresa, alt = {}, [], {}
    ne_vyshlo = []
    for lang in net:
        fajl = napisat(lang, slug, ru_text, ru_body)
        if not fajl:
            ne_vyshlo.append(lang)
            continue
        gotovo[lang] = fajl
    if ne_vyshlo:
        zhurnal(f"НЕ ВЫШЛО: {slug} — {', '.join(ne_vyshlo)} не прошёл проверку за 5 попыток")
    if not gotovo:
        return 1
    # адреса EN/ES
    slugs = {}
    for lang in ("EN", "ES"):
        if lang in gotovo:
            m, _, _ = shapka(gotovo[lang])
            s = m["slug"]
            papka = S / ("en/_src" if lang == "EN" else "es/_src")
            if (papka / f"{s}.md").exists():
                s = s + "-2"
            slugs[lang] = s
    # существующие EN/ES адреса (если одна из версий уже была)
    m_ru, _, _ = shapka(ru_text)
    en = slugs.get("EN") or m_ru.get("alt_en", "")
    es = slugs.get("ES") or m_ru.get("alt_es", "")
    if DRY:
        for lang, f in gotovo.items():
            print(f"===== {lang}\n{f[:2500]}\n")
        zhurnal(f"проба: {slug} — {', '.join(gotovo)}")
        return 0
    if "UA" in gotovo:
        (S / "polezno/_src_ua" / f"{slug}.md").write_text(nr.chistka(gotovo["UA"]) + "\n", encoding="utf-8")
        adresa.append(f"https://kalmykovgroup.com/polezno/ua/{slug}")
    for lang, papka, pref in (("EN", "en/_src", "en/guides"), ("ES", "es/_src", "es/guias")):
        if lang not in gotovo:
            continue
        m, h, b = shapka(gotovo[lang])
        h = "\n".join(l for l in h.splitlines() if not l.startswith("slug:"))
        h += f"\nalt_ru: {slug}"
        drug = es if lang == "EN" else en
        if drug:
            h += f"\nalt_{'es' if lang == 'EN' else 'en'}: {drug}"
        (S / papka / f"{slugs[lang]}.md").write_text(h + "\n---\n" + nr.chistka(b) + "\n", encoding="utf-8")
        adresa.append(f"https://kalmykovgroup.com/{pref}/{slugs[lang]}")
    if en:
        alt["alt_en"] = en
    if es:
        alt["alt_es"] = es
    if alt:
        vstavit_alt(ru_put, alt)
        # у второй (уже существовавшей) иностранной версии — ссылка на новую
        for lang, papka, drug_k, drug_v in (("EN", "en/_src", "alt_es", es), ("ES", "es/_src", "alt_en", en)):
            s = en if lang == "EN" else es
            p = S / papka / f"{s}.md" if s else None
            if p and p.exists() and drug_v:
                vstavit_alt(p, {drug_k: drug_v, "alt_ru": slug})
    r = subprocess.run([sys.executable, str(ROOT / "tools/polezno_build.py")], capture_output=True, text=True)
    log(r.stdout[-1500:] + r.stderr[-1500:])
    if r.returncode:
        zhurnal(f"НЕ ВЫШЛО: {slug} — сборка сайта упала")
        return 1
    if chego_net(slug):
        zhurnal(f"НЕ ВЫШЛО: {slug} — после сборки всё ещё нет {', '.join(chego_net(slug))}")
        return 1
    if subprocess.run(["grep", "-rl", "tpk.ro", "sait/polezno/_src_ua", "sait/en/_src", "sait/es/_src"],
                      capture_output=True, cwd=ROOT).stdout.strip():
        log("::warning::в исходниках есть tpk.ro")
    v_ochered(adresa)
    zhurnal(f"{slug} — добавлены {', '.join(gotovo)} | EN {en or '—'} | ES {es or '—'} | осталось статей {ostalos()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Робот статей «Корисне» для сайта обменника obmen-gagarina.site (эконом-режим, решение Евгения 10.12.2026).

Раньше статью писала задача Claude по расписанию (вт, чт, вс 14:43) и тратила недельный лимит.
Теперь пишет робот через Claude API (бонусные API-кредиты), правила те же, что были в задаче.
Индексацию в Google делает раз в неделю маленькая задача Claude по очереди robot/indeksaciya_ochered.md.

Запуск: python3 tools/korysne_robot.py [--dry]
Результат: obmen-korysne/_src/<адрес>.md, пересобранный obmen-korysne/articles.json, строка в robot/korysne_zhurnal.md,
адреса UA и RU — в robot/indeksaciya_ochered.md.
"""
import datetime
import importlib.util
import json
import os
import re
import subprocess
import sys
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("nr", ROOT / "tools" / "novosti_robot.py")
nr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nr)

SRC = ROOT / "obmen-korysne" / "_src"
ZHURNAL = ROOT / "robot" / "korysne_zhurnal.md"
PLAN = ROOT / "robot" / "korysne_plan.md"
OCHERED = ROOT / "robot" / "indeksaciya_ochered.md"
DRY = "--dry" in sys.argv
nr.METKA = "korysne" + ("-dry" if DRY else "")  # учёт расхода API
NOW = nr.NOW
# 22.12.2026, проба новой модели (решение Евгения): только этот робот, остальные на 5.5.
# Вернуть назад: поменять строку MODEL на "claude-opus-5-5". Сравнение расхода — robot/api_rashod.csv, метка korysne.
MODEL = os.environ.get("KORYSNE_MODEL", "claude-opus-5-6")
MODEL_ZAPAS = "claude-opus-5-5"  # если новая модель отклонит запрос, статья выйдет на прежней

SSYLKI = """Партнёрские ссылки (только эти, адреса копировать точно; короткие tpk.ro не ставить никогда):
- перелёты, наш сайт Kalmykov Group: https://obmen-gagarina.site/nash.php?k=avia (в русской части в конец добавить &l=ru); сразу нужный рейс: https://obmen-gagarina.site/nash.php?k=avia&z=KRK&d=ROM (коды только из списка KRK WAW RZE BER BUD PRG ROM VIE VLC BCN MAD AGP ALC). Писать «на нашому сайті [Kalmykov Group](…)»
- перелёты Trip.com, только как второй вариант для сравнения: https://obmen-gagarina.site/t.php?s=trip&c=Ja5tTGGB&erid=2Vtzqwjgr3R
- отели, наш сайт Kalmykov Group: https://obmen-gagarina.site/nash.php?k=hotel (в русской части &l=ru); сразу город: &m= и одно из krakow warsaw berlin budapest prague rome vienna valencia barcelona madrid
- отели Trip.com, второй вариант для сравнения: https://obmen-gagarina.site/t.php?s=trip&c=1DeF1SSj&erid=2Vtzqwjgr3R
- eSIM Airalo: https://obmen-gagarina.site/t.php?s=airalo&c=hpwIoKAX&erid=2VtzqveQanB
- eSIM Saily: https://kalmykovgroup.com/go/saily?src=obmen
- eSIM Yesim: https://obmen-gagarina.site/t.php?s=yesim&c=zUjs2mVk&erid=2VtzqvYUdeo
- аренда авто DiscoverCars: https://www.discovercars.com/?a_aid=kalmykovgroup (в русской части https://www.discovercars.com/ru?a_aid=kalmykovgroup)
- товары AliExpress (с 26.12.2026, решение Евгения; только в статьях, где товар помогает по теме): фонарь https://obmen-gagarina.site/krm.php?k=likhtar, лампа https://obmen-gagarina.site/krm.php?k=lampa, кабель для роутера https://obmen-gagarina.site/krm.php?k=kabel, дорожный адаптер https://obmen-gagarina.site/krm.php?k=adapter, сумка в самолёт https://obmen-gagarina.site/krm.php?k=valiza. Павербанки и аккумуляторы туда не предлагать, в Украину их часто не везут. Amazon и испанские магазины не ставить
- аренда авто, наша страница со странами: https://obmen-gagarina.site/orenda-avto (в русской части https://obmen-gagarina.site/ru/orenda-avto), ставить первой, DiscoverCars второй
- аренда авто AutoEurope: https://obmen-gagarina.site/t.php?s=autoeurope&c=xafmmmCE&erid=2VtzqvskUKH
- трансфер Welcome Pickups: https://obmen-gagarina.site/t.php?s=_&c=aOxEJWVl&erid=2VtzqvbScDV
- экскурсии GetYourGuide: https://obmen-gagarina.site/t.php?s=getyourguide&c=phs4u9iX&erid=2VtzqwNw26b
- билеты в музеи Tiqets: https://obmen-gagarina.site/t.php?s=tiqets&c=a8zFSilw&erid=2VtzqvcvbVq
- камеры хранения Radical Storage: https://obmen-gagarina.site/t.php?s=radicalstorage&c=GETely1E&erid=2VtzqvuETbd
Задержка рейса: сервис не называть, писать, что заявку на компенсацию подают на сайте авиакомпании бесплатно.
НЕЛЬЗЯ упоминать и ставить (российские корни, решение Евгения 26.12.2026): Aviasales, Kiwitaxi, GetTransfer, WeGoTrip, Drimsim, Compensair, Economybookings, GetRentacar, Tripster, Sputnik8, AirHelp.
Автобусов нет (партнёра нет) — автобусные ссылки и тему автобусов не ставить."""

# 26.12.2026 (Евгений: «всё, что с российскими корнями, снимай»). Тот же список проверяет tools/test_roboty.py
ROSSIYSKIE = r"aviasales|авіасейлс|авиасейлс|kiwitaxi|gettransfer|wegotrip|drimsim|compensair|economybookings|getrentacar|tripster|sputnik8|airhelp"

OBMENKA = """Порядки обменника — ТОЛЬКО эти факты, ничего не выдумывать: щодня 9:00–18:45 без вихідних, USD/EUR/PLN,
від $500 курс вигідніший (слова «опт», «оптовий» не писать), курс тримаємо 1 годину після дзвінка або повідомлення, зношені купюри беремо з мінімальною комісією (комісія індивідуально),
перевірка на справжність, безкоштовне паркування, вхід без сходинок, лише готівка.
Адреса: Аерокосмічний пр. (Гагаріна), 41/2, Харків. Телефони: 050 313-00-02, 068 458-00-02. На 050 313-00-02 можно написать в Telegram или WhatsApp.
Курс и сумму клиент обсуждает по телефону или в переписке, на сайте ничего не бронируют.
Курс цифрами не писать: «актуальний курс — на головній сторінці сайту, подзвоніть — зафіксуємо курс на 1 годину».
Не писать: «у нас свій детектор», какие серии берём, комиссии цифрами, касиров, QR, таблички."""

SYSTEM = f"""Ты пишешь статьи раздела «Корисне» сайта обменника валют «На Гагаріна» в Харькове (obmen-gagarina.site).
Читатель — житель Харькова, который едет за границу или меняет валюту. Пишешь живо и просто, как человек объясняет знакомому,
целыми фразами, без канцелярита и без ИИ-штампов.

{OBMENKA}

{SSYLKI}

ЖЁСТКИЕ ПРАВИЛА ТЕКСТА:
- без «не X, а Y» (и разрезанного, и спрятанного «, а не»), без «одни… другие…», без пустых связок («давайте честно»,
  «смотрите», «важно понимать», «стоит отметить», «и вот главное»), без кавычек вокруг обычных слов, тире максимум одно на абзац,
  без метафор вместо прямых слов, без выдуманных реакций людей («многие спрашивают»), без морали в конце, без точки в самом конце текста
- подзаголовки «## » можно и нужно, но абзац не начинать мини-заголовком с точкой («Що далі.»)
- цифры, цены, правила — только проверенные поиском по 2+ источникам; расходятся — «приблизно» или не писать
- ничего про крипту, Испанию, автобусы; магазины только AliExpress по ссылкам krm.php из списка и только когда товар прямо помогает по теме; обменку с испанскими делами не связывать

Голос и анти-штампы (общие правила проекта, для справки):
{nr.GOLOS}
"""

FORMAT = """ФОРМАТ ОТВЕТА — строго файл статьи целиком, без пояснений до и после:
SLUG: адрес латиницей через дефис, без года (например skilky-koshtuye-tyzhden-u-chekhii)
===ФАЙЛ===
title: заголовок UA до 65 знаков, главное слово запроса в начале (год в заголовке только если тема меняется со временем: до 31.12.2026 «2026–2027», с 01.01.2027 «2027»)
title_ru: тот же заголовок по-русски
description: описание UA до 160 знаков
description_ru: описание RU до 160 знаков
date: {day}
---
<украинская часть: первый абзац сразу отвечает на вопрос; 6–10 подзаголовков «## »; 7 000–15 000 знаков;
2–3 внутренние ссылки (https://obmen-gagarina.site/, /kurs-dolara-kharkiv, /kurs-yevro-kharkiv, /kurs-zlotoho-kharkiv, другие /korysne/…);
обменка упомянута 2 раза по тексту к месту (купити валюту заздалегідь у Харкові, курс тримаємо годину, ссылка на страницу курса)
и в конце абзац с адресом и телефонами; партнёрские ссылки к месту по тексту; потом строка
«Реклама. Посилання партнерські: для вас ціна така ж, як на сайті сервісу»; потом ПОСЛЕДНИМ блоком «## Часті питання»
и 4–6 вопросов строками «### Питання?» с ответом 1–3 речення; после последнего ответа ничего>
=== RU ===
<та же статья по-русски, живым русским, те же ссылки (внутренние — с /ru/ : /ru/kurs-dolara-kharkiv и т. п.),
строка «Реклама. Ссылки партнёрские: для вас цена такая же, как на сайте сервиса», последним блоком «## Частые вопросы» с «### »>
===КОНЕЦ==="""



def s_proverkoi(system, user, proverka, tries=3, model=None, poiskov=6, max_tokens=32000):
    """Как в novosti_robot, но с большим лимитом вывода (статья UA+RU не влезает в 8000 токенов)."""
    otvet, _ = nr.claude(system, [{"role": "user", "content": user}], model=model, poiskov=poiskov,
                         search=poiskov > 0, max_tokens=max_tokens)
    for i in range(tries):
        ok, otchet = proverka(otvet)
        if ok:
            return otvet, True
        nr.log(f"  проверка {i + 1}: СТОП\n{otchet}")
        if i == tries - 1:
            break
        pravka = ("Вот твой готовый ответ:\n\n" + otvet + "\n\nПроверка нашла ошибки. Исправь их, сохрани смысл, факты, "
                  "ссылки и формат целиком (строки-ключи и блоки ===…=== как раньше). Пришли ответ целиком, от начала до ===КОНЕЦ===.\n\n"
                  + otchet)
        otvet, _ = nr.claude(system, [{"role": "user", "content": pravka}], search=False, model=model, max_tokens=max_tokens)
    return otvet, False

def spisok_statej():
    out = []
    for f in sorted(SRC.glob("*.md")):
        t = f.read_text(encoding="utf-8")
        m = re.search(r"^title:\s*(.+)$", t, re.M)
        out.append(f"{f.stem} — {m.group(1) if m else ''}")
    return out


# 24.12.2026: правило Евгения «1 из 3 — чисто валютная». Раньше тему выбирала модель, и с 11.12 вышли шесть поездок подряд,
# Google такие похожие статьи почти не берёт в индекс. Теперь после двух поездок подряд тема обязательно валютная.
VALYUTNYE = [
    "різниця між курсом купівлі і продажу: як читати табло обмінника і порахувати суму",
    "як обміняти велику суму валюти в Харкові: підготовка, фіксація курсу телефоном, безпека, перерахунок",
    "долар старого зразка (білий і синій): чим відрізняються, чи приймають, курс",
    "від чого залежить курс долара в Харкові: міжбанк, НБУ, попит, чому в обмінниках різні ціни (без прогнозів)",
    "коли і як купувати євро перед відпусткою, щоб не переплатити (без прогнозів курсу)",
    "готівка чи картка за кордоном: комісії, конвертація, банкомати",
]
RE_POEZDKA = re.compile(r"poyizdka|tyzhden|yidete|podorozh|-z-kharkova")


def tema_plana():
    """26.12.2026: первая открытая строка плана продающих статей. Пусто или файла нет, тему выбирает старое правило."""
    if not PLAN.exists():
        return None
    m = re.search(r"^- \[ \] (.+)$", PLAN.read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else None


def otmetit_plan(tema, slug):
    if DRY or not tema:
        return
    t = PLAN.read_text(encoding="utf-8")
    PLAN.write_text(t.replace(f"- [ ] {tema}", f"- [x] {tema} | {NOW:%d.%m} {slug}", 1), encoding="utf-8")


def zadanie_plana(tema):
    chast = [x.strip() for x in tema.split("|")] + ["", ""]
    return (f"ТЕМА СЕГОДНЯ ИЗ ПЛАНА, писать именно её: {chast[1]}.\nПо тексту к месту предложить: {chast[2]}. "
            + ("Партнёрских ссылок 1–2 к месту, главное валюта и Харьков. В SLUG не ставь poyizdka и tyzhden.\n\n" if chast[0] == "валюта" else
               "Каждая услуга там, где читателю она нужна по ходу поездки, одной фразой с пользой, без рекламного тона. "
               "Обязательно 2 места про валюту для этой поездки со ссылкой на нужный курс и 2–3 ссылки на другие статьи из списка выше.\n\n"))


def nuzhna_valyutnaya():
    daty = []
    for f in SRC.glob("*.md"):
        m = re.search(r"^date:\s*(\S+)", f.read_text(encoding="utf-8"), re.M)
        daty.append((m.group(1) if m else "", f.stem))
    poslednie = [s for _, s in sorted(daty)[-2:]]
    return len(poslednie) == 2 and all(RE_POEZDKA.search(s) for s in poslednie)


def razobrat(otvet):
    m = re.search(r"SLUG:\s*([a-z0-9-]+)", otvet)
    bl = re.search(r"===\s*ФАЙЛ\s*===\s*\n(.*?)\n===\s*КОНЕЦ\s*===", otvet, re.S)
    if not m or not bl:
        return None, None
    return m.group(1).strip("-"), bl.group(1).strip()


def chasti(fajl):
    head, _, body = fajl.partition("\n---\n")
    ua, _, ru = body.partition("\n=== RU ===\n")
    return head, ua.strip(), ru.strip()


def faq_ok(tekst, zagolovok):
    if zagolovok not in tekst:
        return False, f"нет блока «{zagolovok}»"
    hvost = tekst.split(zagolovok, 1)[1]
    q = len(re.findall(r"^### ", hvost, re.M))
    if not 4 <= q <= 6:
        return False, f"в «{zagolovok}» {q} вопросов, нужно 4–6"
    if "Реклама" in hvost:
        return False, "строка «Реклама…» стоит после блока вопросов, её надо поставить перед ним"
    if re.search(r"^## ", hvost, re.M):
        return False, f"после «{zagolovok}» есть ещё раздел «## », блок вопросов должен быть последним"
    return True, ""


def proverka(otvet):
    slug, fajl = razobrat(otvet)
    if not fajl:
        return False, "Нет строки SLUG: или блока ===ФАЙЛ=== … ===КОНЕЦ===. Пришли ответ строго в формате"
    if (SRC / f"{slug}.md").exists():
        return False, f"Адрес {slug} уже занят другой статьёй, придумай другой"
    head, ua, ru = chasti(fajl)
    oshibki = []
    for k in ("title:", "title_ru:", "description:", "description_ru:", "date:"):
        if k not in head:
            oshibki.append(f"в шапке нет {k}")
    for k, lim in (("title", 65), ("title_ru", 65), ("description", 160), ("description_ru", 160)):
        mk = re.search(rf"^{k}:\s*(.+)$", head, re.M)
        if mk and len(mk.group(1).strip()) > lim:
            oshibki.append(f"{k} {len(mk.group(1).strip())} знаков, Google обрежет: сократить до {lim}")
    if not ua or not ru:
        oshibki.append("нужны украинская часть и после строки «=== RU ===» русская")
    if "tpk.ro" in fajl:
        oshibki.append("есть ссылка tpk.ro — только через obmen-gagarina.site/t.php")
    rf = sorted(set(re.findall(ROSSIYSKIE, fajl, re.I)))
    if rf:
        oshibki.append(f"сервисы с российскими корнями, убрать: {', '.join(rf)}")
    if re.search(r"nash\.php[^)\s]*[?&]l=ru", ua) or re.search(r"nash\.php(?![^)\s]*[?&]l=ru)", ru):
        oshibki.append("ссылки nash.php: в русской части нужен &l=ru, в украинской его быть не должно")
    if re.search(r"(?<![а-яіїєґ])опт(?![а-яіїєґ])|оптов", fajl, re.I):
        oshibki.append("слово «опт» или «оптовий» убрать, писать «від $500 курс вигідніший»")
    if re.search(r"автобус", fajl, re.I):
        oshibki.append("есть автобусы — убрать (партнёра нет)")
    for nazv, t, zag in (("UA", ua, "## Часті питання"), ("RU", ru, "## Частые вопросы")):
        dl = len(t)
        if dl < 6500:
            oshibki.append(f"{nazv}-часть {dl} знаков, нужно 7 000–15 000")
        ok, s = faq_ok(t, zag)
        if not ok:
            oshibki.append(f"{nazv}: {s}")
        if "050 313-00-02" not in t:
            oshibki.append(f"{nazv}: нет абзаца с адресом и телефонами обменки")
        # скрипт проверки — по телу без блока вопросов и строки «Реклама»
        telo = t.split("Реклама", 1)[0]
        ok, otchet = nr.proverit(telo, statya=True)
        if not ok:
            oshibki.append(f"{nazv}-часть, скрипт проверки текста:\n{otchet}")
    if oshibki:
        return False, "\n".join(oshibki)
    return True, ""


def zapisat_zhurnal(stroka):
    nr.log("ЖУРНАЛ: " + stroka)
    if DRY:
        return
    if not ZHURNAL.exists():
        ZHURNAL.write_text("# Робот «Корисне» — журнал (с 10.12.2026)\n\n", encoding="utf-8")
    with ZHURNAL.open("a", encoding="utf-8") as f:
        f.write(f"- {NOW:%d.%m %H:%M} | {stroka}\n")


def v_ochered(adresa):
    if DRY:
        return
    if not OCHERED.exists():
        OCHERED.write_text("# Очередь индексации Google (робот дописывает, задача Claude раз в неделю отправляет)\n"
                           "# строка: дата | адрес | отправлено (пусто = ждёт)\n\n", encoding="utf-8")
    with OCHERED.open("a", encoding="utf-8") as f:
        for a in adresa:
            f.write(f"{NOW:%Y-%m-%d} | {a} | \n")


def main():
    day = NOW.strftime("%Y-%m-%d")
    est = "\n".join(spisok_statej())
    tema = tema_plana()
    user = (f"Сегодня {day}. Напиши одну НОВУЮ статью для раздела «Корисне».\n\n"
            f"Уже есть статьи (темы не повторять):\n{est}\n\n"
            + ("ТЕМА СЕГОДНЯ ОБЯЗАТЕЛЬНО ВАЛЮТНАЯ, не поездка в город. Возьми первую из списка, которой ещё нет среди статей:\n- "
               + "\n- ".join(VALYUTNYE) + "\nСмысл привяжи к Харькову, партнёрских ссылок хватит 1–2 к месту. "
               "В SLUG не ставь слова poyizdka и tyzhden.\n\n" if not tema and nuzhna_valyutnaya() else "") +
            (zadanie_plana(tema) if tema else "") +
            "Если тема выше не задана, выбери её сам: примерно 2 из 3 — про поездку харьковчан за границу (страна или город, сколько стоит, "
            "какую валюту брать, как добраться, что посмотреть), 1 из 3 — чисто валютная (перевірка купюр, зношені купюри, "
            "злотий, як обміняти великі суми, долар старого зразка). В статье про поездку ОБЯЗАТЕЛЬНО перелёты и отели (наш сайт) "
            "+ аренда авто (DiscoverCars) + 1–3 сервиса по теме. Сначала найди свежие цифры поиском.\n\n"
            + FORMAT.format(day=day))
    model = MODEL
    try:
        otvet, ok = s_proverkoi(SYSTEM, user, proverka, tries=3, model=model, poiskov=6)
    except urllib.error.HTTPError as e:
        if model == MODEL_ZAPAS or e.code not in (400, 404):
            raise
        nr.log(f"::warning::{model} отклонила запрос ({e.code}), пишу на {MODEL_ZAPAS}")
        model = MODEL_ZAPAS
        otvet, ok = s_proverkoi(SYSTEM, user, proverka, tries=3, model=model, poiskov=6)
    slug, fajl = razobrat(otvet)
    if not ok or not fajl:
        zapisat_zhurnal(f"НЕ ВЫШЛА: проверка не пройдена за 3 попытки ({(slug or '?')})")
        print("::error::статья не прошла проверку")
        return 1
    fajl = nr.chistka(fajl) + "\n"
    head = fajl.split("\n---\n", 1)[0]
    title = re.search(r"^title:\s*(.+)$", head, re.M).group(1)
    if DRY:
        print(fajl)
        zapisat_zhurnal(f"проба: {slug}")
        return 0
    (SRC / f"{slug}.md").write_text(fajl, encoding="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "obmen_korysne_build.py")], capture_output=True, text=True)
    nr.log(r.stdout + r.stderr)
    if r.returncode:
        (SRC / f"{slug}.md").unlink()
        zapisat_zhurnal(f"НЕ ВЫШЛА: сборка упала ({slug})")
        return 1
    items = json.loads((ROOT / "obmen-korysne" / "articles.json").read_text(encoding="utf-8"))
    it = next(x for x in items if x["slug"] == slug)
    nu = len((it.get("faq") or {}).get("mainEntity", [])) if isinstance(it.get("faq"), dict) else len(it.get("faq") or [])
    nru = len((it.get("faq_ru") or {}).get("mainEntity", [])) if isinstance(it.get("faq_ru"), dict) else len(it.get("faq_ru") or [])
    _, ua, ru = chasti(fajl)
    zapisat_zhurnal(f"НОВАЯ | {title} | {slug} | UA {len(ua)} зн., RU {len(ru)} зн. | FAQ UA {nu}, RU {nru} | проверка скриптом чисто | {model}")
    otmetit_plan(tema, slug)
    v_ochered([f"https://obmen-gagarina.site/korysne/{slug}", f"https://obmen-gagarina.site/ru/korysne/{slug}"])
    return 0


if __name__ == "__main__":
    sys.exit(main())

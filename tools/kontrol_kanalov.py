# Контроль каналов без Claude (эконом-режим, решение Евгения 10.12.2026).
# Заменяет задачи Claude «Канал новостей: проверка, что новость дня вышла (15:37)»
# и ежедневный снимок числа подписчиков каналов (разбивка по пригласительным ссылкам
# остаётся задаче Claude по пн и чт — через открытый API её не получить).
#
# Что делает:
# 1) есть ли сегодня новость на сайте (kalmykovgroup.com/novosti/ssylki.txt, строка «ДД.ММ …»);
# 2) есть ли сегодня пост в канале @ispaniya_zakony (t.me/s/…, атрибуты datetime);
# 3) число подписчиков @ispaniya_zakony и @ispaniya_ekonomika (t.me/<канал>).
# Пишет строку в robot/kontrol_kanalov.md. Новости в канале нет — код выхода 1:
# GitHub присылает письмо о сбое, и это видно в списке запусков.
import datetime as dt
import re
import sys
import urllib.request
from zoneinfo import ZoneInfo

UA = {"User-Agent": "Mozilla/5.0 (kontrol-kanalov)"}
ZHURNAL = "robot/kontrol_kanalov.md"


def get(url):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except Exception as e:
        print(f"::warning::{url}: {e}")
        return None


def podpischiki(kanal):
    html = get(f"https://t.me/{kanal}")
    if not html:
        return "?"
    m = re.search(r'tgme_page_extra">\s*([\d\s ]+)\s*(subscribers|подписчик)', html)
    return re.sub(r"\D", "", m.group(1)) if m else "?"


def main():
    sejchas = dt.datetime.now(ZoneInfo("Europe/Madrid"))
    # 13.12.2026: GitHub запускает расписание с опозданием до 15 часов (запуск 15:37
    # уходил на 06:43–08:17 следующего утра), и робот проверял новый день, в котором
    # новость ещё не вышла. Запуск до 15:00 проверяет вчерашний день.
    den = sejchas - dt.timedelta(days=1) if sejchas.hour < 15 else sejchas
    ddmm = den.strftime("%d.%m")
    segodnya = den.date()

    ssylki = get("https://kalmykovgroup.com/novosti/ssylki.txt")
    if ssylki is None:
        sait = "не открылся"
    else:
        sait = "да" if any(s.strip().startswith(ddmm) for s in ssylki.splitlines()) else "нет"

    html = get("https://t.me/s/ispaniya_zakony")
    kanal = "не открылся"
    if html:
        daty = re.findall(r'<time[^>]*datetime="([^"]+)"', html)
        kanal = "нет"
        for d in daty:
            try:
                t = dt.datetime.fromisoformat(d.replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Madrid"))
            except ValueError:
                continue
            if t.date() == segodnya:
                kanal = "да"
                break

    zakony = podpischiki("ispaniya_zakony")
    ekonomika = podpischiki("ispaniya_ekonomika")

    stroka = (f"- {sejchas:%d.%m %H:%M} | новость за {ddmm}: сайт {sait}, канал {kanal} | "
              f"подписчики: новости {zakony}, экономика {ekonomika}")
    print(stroka)
    with open(ZHURNAL, "a", encoding="utf-8") as f:
        if f.tell() == 0:
            f.write("# Контроль каналов — журнал робота (с 10.12.2026)\n\n")
        f.write(stroka + "\n")

    if kanal == "нет":
        print("::error::Новость дня не вышла в Telegram-канал @ispaniya_zakony")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

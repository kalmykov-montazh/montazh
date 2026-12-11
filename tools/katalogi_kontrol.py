# Контроль карточек Kalmykov Group в бесплатных каталогах — без Claude
# (эконом-режим, решение Евгения 11.12.2026). Раз в неделю открывает публичные страницы карточек.
# Всё на месте — только строка в журнал robot/katalogi.md, Евгению ничего.
# Карточка пропала (404/410 или на странице больше нет «Kalmykov») — строка 🔴 в таблицу
# «Сводка дня — лента задач» и красный запуск (GitHub присылает письмо).
# Сайт не пустил робота (403, 429, 999, капча) — «не проверить», тревоги нет.
import datetime as dt
import os
import sys
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(__file__))

ZHURNAL = "robot/katalogi.md"
KARTOCHKI = [
    ("Cylex", "https://www.cylex.es/valencia/kalmykov-group-14672911.html"),
    ("QDQ", "https://www.qdq.com/kalmykov-group-1242955"),
    ("Brownbook", "https://www.brownbook.net/business/56192006/kalmykov-group"),
    ("Foursquare", "https://foursquare.com/v/kalmykov-group/6b1aada1b8d7212ce1a49497"),
    ("LinkedIn", "https://www.linkedin.com/company/kalmykovgroup"),
]
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept-Language": "es-ES,es;q=0.9,ru;q=0.8"}


def proverit(url):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=40) as r:
            html = r.read(800000).decode("utf-8", "replace")
            if "kalmykov" in html.lower():
                return "на месте"
            if any(w in html.lower() for w in ("captcha", "altcha", "cf-chl", "authwall")):
                return "не проверить"
            return "ПРОПАЛА"
    except urllib.error.HTTPError as e:
        return "ПРОПАЛА" if e.code in (404, 410) else "не проверить"
    except Exception:
        return "не проверить"


def main():
    sejchas = dt.datetime.now(ZoneInfo("Europe/Madrid"))
    itog = [(n, proverit(u)) for n, u in KARTOCHKI]
    stroka = " | ".join(f"{n}: {s}" for n, s in itog)
    os.makedirs("robot", exist_ok=True)
    new = not os.path.exists(ZHURNAL)
    with open(ZHURNAL, "a", encoding="utf-8") as f:
        if new:
            f.write("# Каталоги — контроль карточек, журнал робота (с 11.12.2026)\n\n")
        f.write(f"- {sejchas:%d.%m.%Y %H:%M} | {stroka}\n")
    print(stroka)
    propali = [n for n, s in itog if s == "ПРОПАЛА"]
    if propali:
        try:
            import google_lenta as gl
            gl.append_lenta([sejchas.strftime("%Y-%m-%d"), sejchas.strftime("%H:%M"), "Каталоги — контроль (робот)",
                             "🔴", "Пропала карточка Kalmykov Group: " + ", ".join(propali)
                             + " — скажите «каталоги» в чате проекта, разберусь", ""])
        except Exception as e:
            print(f"::warning::в ленту не записал: {e}")
        print("::error::Пропала карточка: " + ", ".join(propali))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

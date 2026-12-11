# Сводка дня без Claude (эконом-режим, решение Евгения 11.12.2026).
# Каждый вечер ~20:50 по Мадриду: берёт из таблицы «Сводка дня — лента задач» (лист «Лента»)
# все строки без отметки в колонке F, собирает ОДНО сообщение и шлёт его в Telegram,
# потом ставит в F дату сводки. Заменяет задачу Claude «Сводка дня (каждый день ~21:00)».
#
# Нужен секрет TG_BOT_TOKEN (токен бота, который пишет Евгению). TG_CHAT_ID — по желанию:
# нет его — берётся чат из последнего сообщения боту (Евгению достаточно написать боту /start).
# Нет токена — сообщение не отправляется, строки не отмечаются, в журнале «нет TG_BOT_TOKEN».
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request
from collections import OrderedDict
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(__file__))
import google_lenta as gl  # noqa: E402

ZHURNAL = "robot/svodka_dnya.md"
CHAT_FILE = "robot/svodka_chat.txt"
POSLED = "robot/svodka_posled.txt"  # номер последней строки ленты, ушедшей в сводку


def zhurnal(stroka):
    os.makedirs("robot", exist_ok=True)
    new = not os.path.exists(ZHURNAL)
    with open(ZHURNAL, "a", encoding="utf-8") as f:
        if new:
            f.write("# Сводка дня — журнал робота (с 11.12.2026)\n\n")
        f.write(stroka + "\n")


def tg(method, params):
    tok = os.environ["TG_BOT_TOKEN"].strip()
    data = urllib.parse.urlencode(params).encode()
    with urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/{method}", data, timeout=30) as r:
        return json.load(r)


def chat_id():
    cid = (os.environ.get("TG_CHAT_ID") or "").strip()
    if cid:
        return cid
    upd = tg("getUpdates", {"limit": 100}).get("result", [])
    for u in reversed(upd):
        m = u.get("message") or {}
        ch = m.get("chat") or {}
        if ch.get("type") == "private":
            return str(ch["id"])
    return ""


def sobrat(rows):
    zheltye, krasnye, sdelano = [], [], OrderedDict()
    for _, r in rows:
        r = (r + [""] * 6)[:6]
        zadacha, cvet, sut = r[2].strip(), r[3].strip(), r[4].strip()
        if not zadacha and not sut:
            continue
        if "🟡" in cvet:
            zheltye.append(f"{zadacha} — {sut}")
        elif "🔴" in cvet:
            krasnye.append(f"{zadacha}: {sut}")
        else:
            d = sdelano.setdefault(zadacha, [0, ""])
            d[0] += 1
            d[1] = sut
    # одинаковые вопросы склеить
    zheltye = list(OrderedDict.fromkeys(zheltye))
    chasti = []
    if zheltye:
        chasti.append(f"🟡 Сводка дня: нужно ваше решение — {len(zheltye)}")
        chasti.append("\n".join(f"{i}. {z}" for i, z in enumerate(zheltye, 1)))
    if krasnye:
        chasti.append(f"🔴 Срочное за день: {len(krasnye)}, приходило пушем: " + "; ".join(krasnye[:5]))
    if not zheltye and not krasnye:
        chasti.append("✅ Сводка дня: всё прошло, от вас ничего не нужно" if sdelano
                      else "✅ Сводка дня: записей в ленте нет")
    if sdelano:
        stroki = []
        for zadacha, (n, sut) in list(sdelano.items())[:12]:
            pref = f"{zadacha} — {n} заход{'а' if 2 <= n <= 4 else 'ов' if n > 4 else ''}"
            stroki.append(f"{pref}: {sut}" if sut else pref)
        chasti.append("✅ Сделано:\n" + "\n".join(stroki))
    tekst = "\n\n".join(chasti).rstrip(". ")
    return tekst


def proba():
    sejchas = dt.datetime.now(ZoneInfo("Europe/Madrid"))
    r = tg("sendMessage", {"chat_id": chat_id(), "text": "✅ Проверка: робот сводки дня подключён. "
                           "Каждый вечер в 20:50 сюда будет приходить одно сообщение со сводкой"})
    zhurnal(f"- {sejchas:%d.%m %H:%M} | ПРОБНАЯ ОТПРАВКА: {'ушло' if r.get('ok') else 'ошибка'}")
    return 0 if r.get("ok") else 1


def main():
    if os.environ.get("PROBA") == "1":
        return proba()
    sejchas = dt.datetime.now(ZoneInfo("Europe/Madrid"))
    data = sejchas.strftime("%Y-%m-%d")
    metka = sejchas.strftime("%d.%m %H:%M")
    tok = gl.access_token()
    vse = gl.read_lenta(tok)
    posled = 0
    if os.path.exists(POSLED):
        try:
            posled = int(open(POSLED).read().strip() or 0)
        except ValueError:
            posled = 0
    rows = []
    for i, r in enumerate(vse):
        if i + 1 <= posled:
            continue
        if i == 0 and not str((r or [""])[0]).strip()[:2].isdigit():
            continue  # шапка
        if len(r) >= 6 and str(r[5]).strip():
            continue  # уже в сводке (старая отметка Claude)
        if any(str(x).strip() for x in r[:5]):
            rows.append((i + 1, r))
    tekst = sobrat(rows)
    if os.environ.get("DRY") == "1":
        zhurnal(f"- {metka} | ПРОБА (без отправки): строк без отметки {len(rows)}, "
                f"TG_BOT_TOKEN {'есть' if os.environ.get('TG_BOT_TOKEN', '').strip() else 'нет'}")
        return 0
    if not os.environ.get("TG_BOT_TOKEN", "").strip():
        zhurnal(f"- {metka} | строк {len(rows)} | НЕ ОТПРАВЛЕНО: нет секрета TG_BOT_TOKEN, строки не отмечены")
        return 0
    cid = chat_id()
    if not cid:
        zhurnal(f"- {metka} | строк {len(rows)} | НЕ ОТПРАВЛЕНО: боту никто не писал /start (нет чата)")
        return 1
    for i in range(0, len(tekst), 3900):
        tg("sendMessage", {"chat_id": cid, "text": tekst[i:i + 3900], "disable_web_page_preview": "true"})
    with open(POSLED, "w") as f:
        f.write(str(len(vse)) + "\n")
    try:
        if rows:
            gl.mark_rows([n for n, _ in rows], data, tok)
        otm = f"отмечено {data}"
    except Exception:  # API таблиц выключен — хватает счётчика строк
        otm = "строки учтены счётчиком"
    zhurnal(f"- {metka} | строк {len(rows)} | отправлено в Telegram, {otm}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        det = ""
        if hasattr(e, "read"):
            try:
                det = e.read().decode("utf-8", "replace")[:300]
            except Exception:
                pass
        zhurnal(f"- {dt.datetime.now(ZoneInfo('Europe/Madrid')):%d.%m %H:%M} | ОШИБКА: {e} {det}".replace("\n", " "))
        sys.exit(1)

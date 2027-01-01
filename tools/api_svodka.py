"""Недельная сводка расхода API (решение Евгения 10.12.2026: «замеряй, сколько ушло за неделю в таком-то режиме»).
Читает robot/api_rashod.csv (его пишут роботы при каждом вызове API), пишет robot/api_rashod_nedelya.md.
Пробные запуски (-dry) считаются отдельно. Цены — в tools/novosti_robot.py, CENY."""
import csv, datetime, sys, zoneinfo
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TZ = zoneinfo.ZoneInfo("Europe/Madrid")
SEG = datetime.datetime.now(TZ)
OT = (SEG - datetime.timedelta(days=7)).strftime("%Y-%m-%d %H:%M")

po_metke, dni = defaultdict(lambda: [0, 0.0, 0, 0, 0, 0]), defaultdict(float)
vsego = 0.0
# 01.01.2027: кроме общего журнала — переводы (robot/api_rashod_ua_*.csv) и боты с Диска (папка в первом аргументе)
FAILY = sorted((ROOT / "robot").glob("api_rashod*.csv")) + (sorted(Path(sys.argv[1]).glob("api_rashod_*.csv")) if len(sys.argv) > 1 else [])
BOTOV = sum(1 for f in FAILY if f.parent != ROOT / "robot")
for r in (r for f in FAILY for r in csv.DictReader(f.open(encoding="utf-8"))):
    if r["vremya"] < OT:
        continue
    m = r["metka"]
    gruppa = "пробы" if m.endswith("-dry") else ("экономика" if m.startswith("novosti-ek") else
             "новость утро" if m == "novosti-utro" else "новость вечер" if m == "novosti-vecher" else
             "EN/ES" if m == "novosti-enes" else "крипто-бот" if m.startswith("crypto") else "Instagram-бот" if m == "instagram" else "бот обменки" if m.startswith("obmen") else
             "переводы UA" if m.startswith("ua-") else "Корисне" if m == "korysne" else "4 языка" if m == "4yazyka" else m)
    x = po_metke[gruppa]
    usd = float(r["usd"])
    x[0] += 1; x[1] += usd; x[2] += int(r["vhod"]); x[3] += int(r["kesh_chtenie"]); x[4] += int(r["vyhod"]); x[5] += int(r["poiskov"])
    dni[r["vremya"][:10]] += usd
    vsego += usd

stroki = [f"# Расход API за 7 дней (по {SEG:%d.%m.%Y %H:%M})", "",
          f"Всего: {vsego:.2f} $, в среднем {vsego / max(len(dni), 1):.2f} $ в день, на месяц примерно {vsego / max(len(dni), 1) * 30:.0f} $", "",
          "| что | вызовов | $ | вход, тыс | из кэша, тыс | выход, тыс | поисков |", "|---|---|---|---|---|---|---|"]
for g, x in sorted(po_metke.items(), key=lambda kv: -kv[1][1]):
    stroki.append(f"| {g} | {x[0]} | {x[1]:.2f} | {x[2] // 1000} | {x[3] // 1000} | {x[4] // 1000} | {x[5]} |")
stroki += [] if BOTOV else ["", "⚠ Расход ботов с Диска не прочитан, сумма занижена"]
stroki += ["", "По дням: " + ", ".join(f"{d[8:10]}.{d[5:7]} {u:.2f} $" for d, u in sorted(dni.items())), ""]
(ROOT / "robot/api_rashod_nedelya.md").write_text("\n".join(stroki), encoding="utf-8")
print("\n".join(stroki))

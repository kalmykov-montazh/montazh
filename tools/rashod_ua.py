"""Учёт расхода API у переводов на украинский (решение Евгения 01.01.2027). Колонки как в robot/api_rashod.csv.
Свой файл у каждого workflow (UA_RASHOD), чтобы роботы не спорили за один. Учёт никогда не мешает переводу."""
import datetime
import os
import zoneinfo
from pathlib import Path

CENY = {"opus": (4.0, 20.0), "sonnet": (2.0, 10.0), "haiku": (1.0, 5.0)}  # как в novosti_robot.py
SHAPKA = "vremya,metka,model,vhod,kesh_chtenie,kesh_zapis,vyhod,poiskov,usd\n"


def zapisat(metka, model, otvet):
    try:
        u = (otvet or {}).get("usage") or {}
        if not u:
            return
        vh, cr, cw, vy = (u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens"))
        c = next((v for k, v in CENY.items() if k in model), CENY["opus"])
        usd = (vh * c[0] + cr * c[0] * 0.1 + cw * c[0] * 1.25 + vy * c[1]) / 1e6
        put = Path(__file__).resolve().parent.parent / "robot" / os.environ.get("UA_RASHOD", "api_rashod_ua_sait.csv")
        novyi = not put.exists()
        with put.open("a", encoding="utf-8") as f:
            if novyi:
                f.write(SHAPKA)
            f.write(f"{datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Madrid')):%Y-%m-%d %H:%M},{metka},{model},{vh},{cr},{cw},{vy},0,{usd:.4f}\n")
    except Exception as e:
        print("::warning::учёт расхода:", e)

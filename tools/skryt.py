#!/usr/bin/env python3
"""28.12.2026: журналы GitHub в этом репозитории видят все. Роботы печатают туда файлы с Диска, поэтому перед печатью прячем
ключи, чужие почты и телефоны. python3 tools/skryt.py файл [файл…] — правит на месте. Свои открытые контакты остаются."""
import re, sys
SVOI = {"34624916605", "380503130002", "380684580002"}
KLYUCHI = re.compile(r"\b\d{8,10}:AA[\w-]{30,}|\bsk[-_](?:ant|live|test|proj)?[\w-]{20,}|\b(?:whsec|rk_live)_\w+|\bgh[pousr]_\w{30,}|github_pat_\w+|\bAIza[\w-]{35}|\b(?:EAA|IGA)\w{40,}|\bya29\.[\w-]+|\b1//0[\w-]{30,}|GOCSPX-[\w-]+|-----BEGIN[^-]+-----[\s\S]*?(?:-----END[^-]+-----|$)")
POCHTA = re.compile(r"[\w.+-]+@(?!kalmykovgroup\.com)[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}", re.I)
TEL = re.compile(r"\+\d[\d ()\-]{8,16}\d")
PAROL = re.compile(r"((?:парол|password|passwd|пін-код|пин-код|сид-фраз|seed)[\w-]*\s*[:=]\s*)\S.*", re.I)
def skryt(t):
    t = KLYUCHI.sub("[ключ скрыт]", t)
    t = PAROL.sub(r"\1[скрыто]", t)
    t = POCHTA.sub("[почта скрыта]", t)
    return TEL.sub(lambda m: m.group(0) if re.sub(r"\D", "", m.group(0)) in SVOI else "[телефон скрыт]", t)
if __name__ == "__main__":
    for f in sys.argv[1:]:
        try: t = open(f, encoding="utf-8", errors="replace").read()
        except FileNotFoundError: continue
        open(f, "w", encoding="utf-8").write(skryt(t))

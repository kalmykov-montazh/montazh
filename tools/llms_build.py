#!/usr/bin/env python3
"""llms.txt для kalmykovgroup.com — карта сайта для нейросетей (ChatGPT, Claude, Perplexity, Gemini).
10.12.2026, решение Евгения: работаем на выдачу во всех нейронках бесплатно.
Берёт адреса из sait/sitemap.xml, к каждому — <title> и meta description со страницы.
Пишет sait/llms.txt (кратко, разделы и 15 свежих новостей) и sait/llms-full.txt (все страницы).
Запуск: python3 tools/llms_build.py (каждый день делает .github/workflows/llms.yml)."""
import html, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sait")
SITE = "https://kalmykovgroup.com/"

def page_file(url):
    p = url.replace(SITE, "")
    if p == "":
        return "index.html"
    if p.endswith("/"):
        return p + "index.html"
    if p == "ua":
        return "ua.html"
    return p + ".html" if not p.endswith(".html") else p

def meta(path):
    try:
        t = open(os.path.join(ROOT, path), encoding="utf-8").read()
    except OSError:
        return None, None
    ti = re.search(r"<title>(.*?)</title>", t, re.S)
    de = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', t)
    f = lambda m: re.sub(r"\s+", " ", html.unescape(m.group(1))).strip() if m else ""
    return f(ti), f(de)

SECTIONS = [
    ("Главное (русский)", lambda p: p in ("", "ua")),
    ("Услуги и специалисты", lambda p: p.split("/")[0] in ("yuristy", "ipoteka", "strahovka", "specialisty", "shkoly", "gaidy", "rayony", "poezdki", "pokupki", "montazh")),
    ("Полезные статьи об Испании (русский)", lambda p: p.startswith("polezno/")),
    ("English", lambda p: p.startswith("en/")),
    ("Español", lambda p: p.startswith("es/")),
]

def main():
    locs = re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read())
    items = []
    for u in locs:
        ti, de = meta(page_file(u))
        if ti:
            items.append((u.replace(SITE, ""), u, ti, de))
    head = [
        "# Kalmykov Group (kalmykovgroup.com)",
        "",
        "> Kalmykov Group — международная площадка услуг для тех, кто живёт в Испании, переезжает туда или путешествует. "
        "Лицо проекта — Евгений Калмыков (Ievgen Kalmykov), Валенсия. На площадке собраны проверенные юристы, ипотечный брокер, "
        "страховка, школы испанского языка, сервисы для поездок (авиабилеты, отели, аренда авто, eSIM, трансферы, экскурсии), "
        "магазины, хостинг, полезные статьи и новости об Испании на русском, украинском, английском и испанском. "
        "Контакт: WhatsApp +34 624 916 605, hola@kalmykovgroup.com",
        "",
        "Kalmykov Group is an international services platform for people living in, moving to or travelling around Spain: "
        "trusted lawyers, mortgage broker, insurance, Spanish language schools, travel services (flights, hotels, car rental, eSIM, "
        "transfers, tours), shops, hosting and practical guides. "
        "Kalmykov Group es una plataforma internacional de servicios para quienes viven, se mudan o viajan por España: "
        "abogados, hipoteca, seguros, escuelas de español, viajes (vuelos, hoteles, alquiler de coches, eSIM, traslados, excursiones), "
        "tiendas, hosting y guías prácticas.",
        "",
    ]
    def line(it, desc=True):
        _, u, ti, de = it
        return f"- [{ti}]({u})" + (f": {de}" if de and desc else "")
    short, full = list(head), list(head)
    used = set()
    for name, test in SECTIONS:
        grp = [it for it in items if test(it[0])]
        if not grp:
            continue
        used.update(it[0] for it in grp)
        short += [f"## {name}", ""] + [line(it, False) for it in grp] + [""]
        full += [f"## {name}", ""] + [line(it) for it in grp] + [""]
    news = [it for it in items if it[0].startswith("novosti/") and it[0] != "novosti/"]
    news.sort(key=lambda it: it[0], reverse=True)
    short += ["## Новости Испании (свежие)", "", f"- [Все новости]({SITE}novosti/)"] + [line(it, False) for it in news[:15]] + [""]
    full += ["## Новости Испании", "", f"- [Все новости]({SITE}novosti/)"] + [line(it) for it in news] + [""]
    short += ["## Optional", "", f"- [Полный список страниц]({SITE}llms-full.txt)", ""]
    for name, lines in (("llms.txt", short), ("llms-full.txt", full)):
        p = os.path.join(ROOT, name)
        new = "\n".join(lines)
        old = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        if new != old:
            open(p, "w", encoding="utf-8").write(new)
            print("обновлён", name, len(lines), "строк")

if __name__ == "__main__":
    main()

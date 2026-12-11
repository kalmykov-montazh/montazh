# Радар срочных новостей — бесплатный робот (решение Евгения 09.12.2026).
# Раз в 30 минут читает RSS испанских лент, берёт заголовки за последние 2 часа,
# оставляет темы по нашим словам, склеивает одну новость из разных изданий
# и пишет radar/kandidaty.json (ветка radar-data). Сам ничего не публикует.
# Решает, срочно или нет, задача Claude «Срочные новости: радар» по этому файлу.
# Файл: https://raw.githubusercontent.com/kalmykov-montazh/montazh/radar-data/radar/kandidaty.json
import json, os, re, sys, time, unicodedata, urllib.request
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET

LENTY = {
    # EFE свой RSS не отдаёт роботу (ошибка 11.12.2026) — берём через Google Новости
    "EFE": ["https://news.google.com/rss/search?q=site:efe.com+when:2h&hl=es&gl=ES&ceid=ES:es"],
    "RTVE": ["https://api2.rtve.es/rss/temas_noticias.xml", "https://news.google.com/rss/search?q=site:rtve.es+when:2h&hl=es&gl=ES&ceid=ES:es"],
    "El País": ["https://feeds.elpais.com/mrss-s/pages/ep/site/elpais.com/portada",
                "https://feeds.elpais.com/mrss-s/pages/ep/site/elpais.com/section/espana/portada"],
    "El Mundo": ["https://e00-elmundo.uecdn.es/elmundo/rss/portada.xml", "https://e00-elmundo.uecdn.es/elmundo/rss/espana.xml"],
    "20minutos": ["https://www.20minutos.es/rss/", "https://www.20minutos.es/rss/nacional/"],
    "Europa Press": ["https://www.europapress.es/rss/rss.aspx", "https://www.europapress.es/rss/rss.aspx?ch=00066"],
    "Expansión": ["https://e00-expansion.uecdn.es/rss/portada.xml", "https://e00-expansion.uecdn.es/rss/economia.xml"],
}

SLOVA = ["impuesto", "irpf", "hacienda", "pension", "alquiler", "vivienda", "hipoteca", "euribor", "huelga",
         "nie", "residencia", "extranjeria", "regularizacion", "ucranian", "seguridad social", "salario minimo",
         "smi", "ipc", "inflacion", "gasolina", "carburante", "factura de la luz", "precio de la luz", "gobierno",
         "congreso", "investidura", "elecciones", "dana", "alerta", "aemet", "consejo de ministros", "boe",
         "paro", "desempleo", "renfe", "apagon", "permiso", "dgt", "multa", "subsidio", "ayuda", "bono"]

STOP = set("""el la los las un una unos unas de del al a en y o u que por para con sin sobre tras ante su sus se lo
le les es son ha han hay mas más como pero ya este esta estos estas ese esa eso entre desde hasta muy sera será fue
tiene tienen hoy ayer nuevo nueva espana españa dice segun según cuando donde qué que""".split())

OKNO_CHASOV = 2      # берём заголовки за последние N часов
DERZHAT_CHASOV = 6   # в файле держим не старше N часов
PUT = "radar/kandidaty.json"


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def slova_zagolovka(t):
    return {w for w in re.findall(r"[a-z0-9]{4,}", norm(t)) if w not in STOP}


def vremya(el):
    for tag in ("pubDate", "{http://purl.org/dc/elements/1.1/}date", "updated", "published",
                "{http://www.w3.org/2005/Atom}updated", "{http://www.w3.org/2005/Atom}published"):
        x = el.find(tag)
        if x is not None and x.text:
            t = x.text.strip()
            try:
                return parsedate_to_datetime(t).astimezone(timezone.utc)
            except Exception:
                try:
                    return datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(timezone.utc)
                except Exception:
                    pass
    return None


def prochitat(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (radar kalmykovgroup.com)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        root = ET.fromstring(r.read())
    out = []
    items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
    for it in items:
        t = it.findtext("title") or it.findtext("{http://www.w3.org/2005/Atom}title") or ""
        link = it.findtext("link") or ""
        if not link:
            l = it.find("{http://www.w3.org/2005/Atom}link")
            link = l.get("href", "") if l is not None else ""
        out.append((t.strip(), link.strip(), vremya(it)))
    return out


def main():
    seychas = datetime.now(timezone.utc)
    granica = seychas - timedelta(hours=OKNO_CHASOV)
    zhurnal, novye = [], []
    for izd, urls in LENTY.items():
        n = vsego = 0
        for u in urls:
            try:
                for t, link, dt in prochitat(u):
                    if not t or (dt and dt < granica):
                        continue
                    vsego += 1
                    nt = norm(t)
                    if not any(re.search(r"\b" + re.escape(s), nt) for s in SLOVA):
                        continue
                    novye.append({"izd": izd, "zagolovok": t, "ssylka": link,
                                  "vremya": (dt or seychas).strftime("%Y-%m-%dT%H:%MZ")})
                    n += 1
            except Exception as e:
                zhurnal.append(f"{izd}: {u} — ошибка {type(e).__name__}")
        zhurnal.append(f"{izd}: {n} подходящих из {vsego} свежих")

    # старое из файла (не старше DERZHAT_CHASOV)
    staroe = []
    if os.path.exists(PUT):
        try:
            for tema in json.load(open(PUT, encoding="utf-8")).get("temy", []):
                for z in tema.get("zametki", []):
                    staroe.append(z)
        except Exception:
            pass
    vse, vid = [], set()
    for z in staroe + novye:
        try:
            dt = datetime.strptime(z["vremya"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
        except Exception:
            continue
        if dt < seychas - timedelta(hours=DERZHAT_CHASOV):
            continue
        k = (z["izd"], norm(z["zagolovok"]))
        if k in vid:
            continue
        vid.add(k)
        vse.append(z)

    # склейка одной новости из разных изданий: общие значимые слова
    temy = []
    for z in sorted(vse, key=lambda z: z["vremya"]):
        sl = slova_zagolovka(z["zagolovok"])
        luchshaya, ball = None, 0.0
        for tema in temy:
            obsh = len(sl & tema["_sl"])
            j = obsh / max(1, len(sl | tema["_sl"]))
            if (obsh >= 3 or j >= 0.3) and j > ball:
                luchshaya, ball = tema, j
        if luchshaya:
            luchshaya["zametki"].append(z)
            luchshaya["_sl"] |= sl
        else:
            temy.append({"_sl": set(sl), "zametki": [z]})

    itog = []
    for tema in temy:
        zm = sorted(tema["zametki"], key=lambda z: z["vremya"])
        izd = sorted({z["izd"] for z in zm})
        itog.append({"tema": zm[-1]["zagolovok"], "izdaniy": len(izd), "izdaniya": izd,
                     "pervoe": zm[0]["vremya"], "poslednee": zm[-1]["vremya"],
                     "ssylki": [z["ssylka"] for z in zm][:8], "zametki": zm})
    itog.sort(key=lambda t: (t["izdaniy"], t["poslednee"]), reverse=True)

    os.makedirs("radar", exist_ok=True)
    json.dump({"obnovleno": seychas.strftime("%Y-%m-%dT%H:%MZ"),
               "kak_chitat": "izdaniy 4+ = вся страна пишет; 1 = одно издание. Решает задача Claude «Срочные новости: радар».",
               "lenty": zhurnal, "temy": itog}, open(PUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n".join(zhurnal))
    print(f"тем: {len(itog)}, из них 3+ изданий: {sum(1 for t in itog if t['izdaniy'] >= 3)}")
    for t in itog[:10]:
        print(f"{t['izdaniy']} | {t['tema']}")


if __name__ == "__main__":
    main()

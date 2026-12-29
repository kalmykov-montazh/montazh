# Собирает единую таблицу «Архив — опись фото и видео» из всего, что описано. Запускает opis2.yml сам, руками не надо.
# Вход (папка T): all.json (список Диска), results*.jsonl, osnova.xlsx (опись 10.11 с ручными описаниями Claude), temy.json,
# bank.json (список банка кадров), tekushaya.xlsx (нынешняя таблица: из неё берём столбцы, которые дописывают чаты). Выход: novaya.xlsx, rasshifrovki/.
# Репозиторий публичный: печатаем только числа.
import collections, difflib, glob, json, os, re, sys
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as L
T = sys.argv[1] if len(sys.argv) > 1 else "t"; J = lambda n: json.load(open(f"{T}/{n}", encoding="utf-8")) if os.path.exists(f"{T}/{n}") else None
VID = (".mp4", ".mov", ".3gp", ".mkv", ".avi", ".webm", ".m4v", ".mts"); PH = (".jpg", ".jpeg", ".png", ".webp", ".heic")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manifest2 import SKIP, PHOTO_OK
RUCH = "Где уже стоял (дописывает чат монтажа)"
fid = lambda s: (re.search(r"/d/([\w-]+)", str(s or "")) or [0, ""])[1]
url = lambda i: f"https://drive.google.com/file/d/{i}/view"
CH = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]"); s_ = lambda v: "" if v is None else CH.sub("", str(v))
def cel(v):                                             # текст в ячейку: не длиннее предела и не формула
    v = s_(v)[:49000]; return "'" + v if v[:1] in ("=", "+", "@") else v

# ── что лежит на Диске сейчас
files = {}
for x in J("all.json"):
    p, n = x["Path"], x["Name"].lower()
    if SKIP.match(p) or "_служебное" in p or not x["Size"]: continue
    k = "v" if n.endswith(VID) else ("p" if n.endswith(PH) and PHOTO_OK.match(p) else "")
    if k: files[x["ID"]] = dict(p=p, s=x["Size"], t=x["ModTime"][:19], k=k, id=x["ID"])
# ── новая машинная опись: по id (файл могли перенести), запасной ключ путь и размер
R, RP = {}, {}
for f in sorted(glob.glob(f"{T}/results*.jsonl")):
    for l in open(f, encoding="utf-8"):
        try: r = json.loads(l)
        except Exception: continue
        if "error" in r: continue
        R[(r["fid"], r["size"])] = r; RP[(r["path"], r["size"])] = r
new = lambda f: R.get((f["id"], f["s"])) or RP.get((f["p"], f["s"])) or {}
# ── старая опись с описаниями Claude
W = openpyxl.load_workbook(f"{T}/osnova.xlsx", read_only=True); rows = lambda n: list(W[n].iter_rows(min_row=2, values_only=True))
OV = {fid(r[17]): r for r in rows("Видео")}; OP = {fid(r[10]): r for r in rows("Фото — все")}; SOB = rows("Фото — события")
ev = {(s_(r[1]), s_(r[8])): r for r in SOB}             # событие: день + папка
temy = J("temy.json") or {}
# ── столбцы, которые дописывают руками
ruch = {}
if os.path.exists(f"{T}/tekushaya.xlsx"):
    Z = openpyxl.load_workbook(f"{T}/tekushaya.xlsx", read_only=True)
    for sh in Z:
        it = sh.iter_rows(values_only=True); h = [s_(x) for x in next(it, [])]
        if RUCH in h and "Ссылка" in h:
            a, b = h.index(RUCH), h.index("Ссылка")
            for r in it:
                if len(r) > max(a, b) and r[a]: ruch[fid(r[b])] = s_(r[a])

RAZ = [("Опубликованные", "Вышло"), ("Готовые", "Готово, ждёт выхода"), ("К публикации", "Готово, ждёт выхода"), ("На проверке", "На проверке"), ("На потом", "На потом"),
       ("Архив для перепубликации", "Старый ролик для перевыпуска"), ("Архив Telegram", "Telegram-кружки"), ("Сырые/Без голоса", "Сырьё без голоса"), ("Сырые", "Сырьё с голосом"),
       ("Хуки", "Хуки и концовки"), ("Куски", "Куски"), ("Видеогайд", "Видеогайд (платный, не публиковать)"), ("Архив Google Фото", "Личный архив"), ("Google Фото", "Личный архив"),
       ("Посты/Фото", "Фото для постов"), ("Посты/Цены", "Фото цен")]
razd = lambda p: next((b for a, b in RAZ if p.startswith(a)), p.split("/")[0])
TEMY = [("питомцы", r"\bкот(?!л|о[рн]|ел|л)|кош[кеа]|собак|\bщен(?:ок|к)|питомц"), ("машина, права, штрафы", r"автомоб|машин|за рул|парков|шоссе|дорожн\w+ знак|водительск|\bDGT\b|техосмотр|растамож"),
        ("переезд, путь", r"чемодан|вокзал|\bпоезд(?!к)|аэропорт|самол[её]т|переезд|границ|дорог[ауе] в "), ("море, пляж, отдых", r"\bмор[еюя]|пляж|бассейн|яхт|набережн"),
        ("риск, обрыв, горы", r"обрыв|скал|ущель|пропаст|\bгоры\b|\bгорн"), ("закат, спокойная мысль", r"закат|рассвет|солнце сад"), ("еда, цены, магазин", r"супермаркет|магазин|\bрын(?:ок|к)|продукт|\bкафе|ресторан|\bеда\b|\bцен[ыа]\b|Mercadona|Меркадон"),
        ("праздники, Рождество, Фальяс", r"\b[её]лк|гирлянд|Рождеств|фальяс|фейерверк|\bпарад(?!окс|н)|карнавал|новогодн"), ("аренда и покупка жилья", r"аренд|квартир|хозяин|жиль[её]|ипотек|нотариус|недвижим|залог|фианс"),
        ("ВНЖ, защита, документы", r"ВНЖ|временн\w+ защит|\bNIE|\bTIE|пропис|миграц|гражданств|документ\w* для|юрист"), ("налоги, деньги, автономо", r"налог|автоном|аутоном|деклараци|\bбанк|зарплат|пособи|пенси"),
        ("медицина", r"врач|больниц|аптек|поликлин|страховк"), ("школа, дети, язык", r"школ|учител|испанск\w+ язык|курс\w* испан"), ("война, Украина", r"войн|обстрел|блэкаут|эвакуац|сирен|Харьков"), ("спорт", r"трениров|спортзал|футбол(?!к)|пробежк|велосипед"),
        ("Валенсия, город", r"Валенси|площад|собор|фонтан|архитектур|старинн\w+ здан"), ("снег, зима", r"\bснег|сугроб|м[её]тель"), ("дождь, погода", r"\bдожд(?:ь|я|ли|ём|ем)\b|\bлуж[аи]|\bгроза|туман|\bветер")]
TEMY = [(a, re.compile(b, re.I)) for a, b in TEMY]
def tem(vid, rech=""):                                  # видно в кадре — хватает одного слова, в речи тема должна звучать 3 раза
    return ", ".join(a for a, b in TEMY if b.search(vid) or len(b.findall(rech)) >= 3)
DET = re.compile(r"реб[её]н|подрост|мальчик|девочк|младен|\bдет(?:и|ей|ьми)\b|школьник|малыш", re.I); DOK = re.compile(r"документ|паспорт|переписк|скриншот|банковск\w+ карт|\bчек\b|удостоверен", re.I)
SEM = re.compile(r"сын|родн|жена|реб[её]н|дет[ие]|Максим|семь", re.I); NET = re.compile(r"не публиковать|семейн|личное", re.I)
GEO = {k.split("=")[0]: k.split("=")[1] for k in """Valencia=Валенсия|Ciutat Vella=Валенсия или Барселона, старый город|Alboraya=Альборайя|Meliana=Мельяна|Mislata=Мислата|Museros=Мусерос|Sedavi=Седави|Tavernes Blanques=Тавернес-Бланкес|Benitachell=Бенитачель|Sagunto=Сагунто|Cheste=Честе|Benimantell=Бенимантель|Cullera=Кульера|Canet d'En Berenguer=Канет|Montan=Монтан|Montanejos=Монтанехос|Almenara=Альменара|L'Eliana=Л'Элиана|Petres=Петрес|Albuixech=Альбуишек|Xirivella=Ширивелья|Alfafar=Альфафар|Lloret de Mar=Льорет-де-Мар|Tossa de Mar=Тосса-де-Мар|Horta-Guinardo=Барселона|Eixample=Барселона|Kharkiv=Харьков|Kulynychi=Харьков, Кулиничи|Bezlyudivka=Харьков, Безлюдовка|Khorosheve=Харьков, Хорошево|Pokotylivka=Харьков, Покотиловка|Korotych=Харьков, Коротыч|Mala Danylivka=Харьков, Малая Даниловка|Vysokyy=Харьков, Высокий|Slatyne=Слатино|Staryy Saltiv=Старый Салтов|Pechenihy=Печенеги|Kiev=Киев|Vyshhorod=Вышгород|Boryspil'=Борисполь|Yahotyn=Яготин|Odessa=Одесса|Usatove=Усатово|Serhiyivka=Сергеевка|Zatoka=Затока|Gaspra=Крым, Гаспра|Livadiya=Крым, Ливадия|Partenit=Крым, Партенит|Yalta=Крым, Ялта|Miskhor=Крым, Мисхор|Pereval'noe=Крым, Перевальное|Aviatorskoe=Днепр, аэропорт|Dnipropetrovsk=Днепр|Yablunytsya=Карпаты, Яблуница|Tatariv=Карпаты, Татаров|Yaremche=Карпаты, Яремче|Vorokhta=Карпаты, Ворохта|Yasinya=Карпаты, Ясиня|Ivano-Frankivs'k=Ивано-Франковск|Chernivtsi=Черновцы|Zhovkva=Жолква|Luhansk=Луганск|Rozkishne=Луганск, Роскошное|Horlivka=Горловка|Sharm el-Sheikh=Шарм-эль-Шейх|Al Jizah=Гиза, пирамиды|Goeynuek=Турция, Гёйнюк|Belek=Турция, Белек|Bodrum=Турция, Бодрум|Dalyan=Турция, Дальян|Kemer=Турция, Кемер|Mugla=Турция, Мугла|Kiulukioi=Турция|Kos=Кос|Hiliseu-Horia=Гилишеу-Хория|Brno=Брно|Zlatni Pyasatsi=Золотые Пески|Varna=Варна""".split("|")}
STR = {"ES": "Испания", "UA": "Украина", "EG": "Египет", "TR": "Турция", "RO": "Румыния", "BG": "Болгария", "GR": "Греция", "CZ": "Чехия", "PL": "Польша", "FR": "Франция", "MD": "Молдова", "HU": "Венгрия", "DE": "Германия", "IT": "Италия"}
def gde(o, geo):                                        # место по-русски, латинское имя в скобках, чтобы нашлось и так и так
    if geo: a, b = geo[2], STR.get(geo[3], geo[3])
    elif s_(o): a, _, b = s_(o).partition(", ")
    else: return ""
    return f"{GEO[a]} ({a}), {b}" if a in GEO else s_(o) or f"{a}, {b}"
MOG = re.compile(r"надгроб|могил|кладбищ|похорон|\bгроб\b|\bгол(?:ый|ая|ые|ого) (?:мужчин|женщин|человек|люд)|обнаж", re.I)
LUD_V = re.compile(r"женщин|девушк|\bпар[аы] (?:людей|на|в|у|стоит|сид)|\bтрое\b|\bдвое\b|бикини|купальник", re.I)      # видео: мужчина в кадре чаще всего сам Евгений
LUD_P = re.compile(LUD_V.pattern + r"|мужчин|люди (?:сидят|позир|стоят)|групп\w+ (?:людей|друзей)|селфи|без рубашки", re.I)
def mozhno(raz, staroe, opis, metki=(), video=False):
    """Можно ли брать в ролики и посты. Осторожно: сомневаемся — пишем «проверить»."""
    a = " ".join(s_(x) for x in staroe)
    if NET.search(a) or "не публиковать" in metki or "Максим" in metki or "семья" in metki: return "НЕТ, личное"
    if SEM.search(a): return "НЕТ, семья или дети в кадре"
    if raz.startswith("Видеогайд"): return "НЕТ, платный гайд"
    if not opis.strip() and not a.strip(): return "ещё не описано"
    if DOK.search(opis): return "проверить: документ или экран"
    if DET.search(opis): return "проверить: ребёнок или подросток в кадре"
    if raz == "Личный архив":                              # 29.12.2026, выборочная проверка: могилы родных, пляж и жена стояли как «да»
        if MOG.search(opis): return "НЕТ, личное"
        if (LUD_V if video else LUD_P).search(opis): return "проверить: люди в кадре, возможно родные"
    return "да"
def chisto(k):                                          # подряд одно и то же второй раз не пишем
    o = []
    for t, d in k or []:
        if o and difflib.SequenceMatcher(None, o[-1][1], d).ratio() > .62: continue
        o.append((t, d))
    return o
ms = lambda t: f"{int(t) // 60}:{int(t) % 60:02d}"

# ── какая сырая запись в каком вышедшем ролике: по совпадению слов
sl = lambda t: re.findall(r"[а-яёa-z0-9]+", re.sub(r"\[\d+\]", " ", s_(t)).lower())
def shin(t): w = sl(t); return {" ".join(w[i:i + 5]) for i in range(len(w) - 4)}
V = [f for f in files.values() if f["k"] == "v"]; vysh, idx = {}, collections.defaultdict(set)
for f in V:
    f["r"] = new(f); f["o"] = OV.get(f["id"]); f["raz"] = razd(f["p"]); f["rech"] = f["r"].get("speech") or (s_(f["o"][13]) if f["o"] else "")
    if f["raz"] in ("Вышло", "Готово, ждёт выхода") and f["rech"]:
        S = shin(f["rech"]); vysh[f["id"]] = (f, len(S))
        for x in S: idx[x].add(f["id"])
def stoyal(f):
    if f["raz"] in ("Вышло", "Готово, ждёт выхода") or not f["rech"]: return ""
    c = collections.Counter(i for x in shin(f["rech"]) for i in idx.get(x, ()))
    o = []
    for i, n in c.most_common(12):
        g, m = vysh[i]
        if n >= 10 and n >= .25 * m:
            q = g["p"].split("/"); o.append(q[-2] if len(q) > 2 else q[-1])
    return "; ".join(dict.fromkeys(o))[:900]

# ── лист «Видео»
HV = ["Раздел", "Дата", "Время", "Где снято", "Длина, с", "Формат", "Можно брать", "Что в кадре", "Что происходит по секундам", "О чём речь", "Слова дословно (секунда и текст)", "Для каких тем",
      "Рубрика", "Что вырезать или проверить", "В каком ролике звучало (само по словам)", RUCH, "Файл", "Ссылка"]
video, ops, dlin = [], 0, []
for f in V:
    r, o = f["r"], f["o"] or [""] * 18; k = chisto(r.get("kadry")); mesto = "; ".join(dict.fromkeys(x for x in (s_(o[3]), gde(o[4], r.get("geo"))) if x))
    m = re.search(r"(20\d\d)[-_]?(\d\d)[-_]?(\d\d)[-_ ]+(\d\d)[-_]?(\d\d)", os.path.basename(f["p"]))
    w = r.get("when") or (f"{m[1]}-{m[2]}-{m[3]} {m[4]}:{m[5]}" if m else "")
    sek = "\n".join(f"{ms(t)} {d}" for t, d in k); vk = s_(o[8]) or " ".join(d for _, d in k[:2])
    if k or o[8]: ops += 1
    rech = f["rech"]
    if len(rech) > 48000: dlin.append((f, rech)); rech = rech[:47800] + " … (дальше в папке «Расшифровки»)"
    video.append([f["raz"], s_(o[1]) or w[:10] or f["t"][:10], s_(o[2]) or w[11:16], mesto, r.get("dur") or (float(o[5]) if s_(o[5]) else ""), r.get("orient") or s_(o[6]),
                  mozhno(f["raz"], [] if f["raz"] in ("Вышло",) else [o[10] if s_(o[10]) not in ("нет", "—") else "", o[11]], vk + " " + sek, video=True), vk, sek, s_(o[9]) or re.sub(r"\[\d+\] ?", "", rech)[:260], rech,
                  "; ".join(x for x in (s_(o[11]), tem(" ".join((vk, sek, mesto)), rech[:20000])) if x), s_(o[15]), s_(o[16]), stoyal(f), ruch.get(f["id"], ""), f["p"], url(f["id"])])
video.sort(key=lambda x: (x[1], x[2]), reverse=True)

# ── лист «Фото»
HP = ["Раздел", "Дата", "Время", "Где снято", "Формат", "Можно брать", "Что на фото", "Для каких тем", "Метки", RUCH, "Файл", "Ссылка"]
foto, opf = [], 0
for f in files.values():
    if f["k"] != "p": continue
    r, o = new(f), OP.get(f["id"]) or [""] * 11; nm = os.path.basename(f["p"]); mt = temy.get(nm) or []; mt = mt if isinstance(mt, list) else []
    e = ev.get((s_(o[1]), os.path.dirname(f["p"]))) or [""] * 11
    m = re.search(r"(20\d\d)[-_]?(\d\d)[-_]?(\d\d)[-_]?(\d\d)?(\d\d)?", nm); w = r.get("when") or (f"{m[1]}-{m[2]}-{m[3]} {m[4] or ''}:{m[5] or ''}" if m else "")
    on = "; ".join(dict.fromkeys(x for x in (r.get("foto"), s_(o[9]), ("Событие: " + s_(e[4])) if e[4] else "") if x)); raz = razd(f["p"])
    if on: opf += 1
    foto.append([raz, s_(o[1]) or w[:10] or f["t"][:10], s_(o[2]) or w[11:16], gde(o[3], r.get("geo")) or gde(e[2], None), r.get("orient") or s_(o[4]),
                 mozhno(raz, [e[5] if s_(e[5]) not in ("нет", "—") else "", e[6]], s_(r.get("foto")), mt), on, "; ".join(x for x in (s_(e[6]), tem(on + " " + " ".join(map(str, mt)))) if x),
                 ", ".join(map(str, mt)) or s_(o[6]), ruch.get(f["id"], ""), f["p"], url(f["id"])])
foto.sort(key=lambda x: (x[1], x[2]), reverse=True)

# ── банк живых кадров
HB = ["№", "Тема", "Кусок", "Длина, с", "Для каких роликов", RUCH, "Из какой записи", "Секунда", "Файл", "Ссылка"]
bid = {x["Path"]: x for x in J("bank.json") or [] if x["Name"].endswith(".mp4")}; plan = {}
ODOBRENO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../bank_kadrov/odobreno.json"), encoding="utf-8"))   # планы, на которые Евгений сказал «ок»
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../bank_kadrov/plan_*.json"))):
    for x in json.load(open(f, encoding="utf-8")): plan[f"{x['tema']}/{x['name']}.mp4"] = {**x, "ok": os.path.basename(f) in ODOBRENO}
bank = []
for p in sorted(bid):
    x = plan.get(p, {}); i = bid[p]["ID"]
    bank.append([len(bank) + 1, p.split("/")[0], os.path.basename(p)[:-4], x.get("d", ""), ("" if x.get("ok") else "ЖДЁТ ОК ЕВГЕНИЯ, ПОКА НЕ СТАВИТЬ. ") + x.get("dlya", ""), ruch.get(i, ""), x.get("src", ""), x.get("s", ""), "Вставки/Живые кадры/" + p, url(i)])

# ── карта по месяцам
MK = collections.defaultdict(lambda: [0, 0.0, 0, [], [], 0]); LICH = ("Личный архив", "Сырьё без голоса", "Сырьё с голосом", "Фото для постов", "Фото цен", "Telegram-кружки")
for x in video:
    if x[0] in LICH:
        a = MK[x[1][:7]]; a[0] += 1; a[1] += float(x[4] or 0) / 60; a[5] += x[6].startswith("НЕТ")
        if x[6] == "да" and x[7]: a[3].append(x[7][:90])
for x in foto:
    a = MK[x[1][:7]]; a[2] += 1; a[5] += x[5].startswith("НЕТ")
    if x[5] == "да" and x[6]: a[4].append(x[6][:90])
def raznoe(l, n=7):
    o = []
    for x in l:
        if all(difflib.SequenceMatcher(None, x, y).ratio() < .5 for y in o): o.append(x)
        if len(o) == n: break
    return "; ".join(o)
karta = [[m, a[0], round(a[1]), a[2], raznoe(a[3]), raznoe(a[4]), a[5]] for m, a in sorted(MK.items(), reverse=True)]
sv = collections.defaultdict(lambda: [0, 0.0, 0, 0, 0])
for x in video: a = sv[x[0]]; a[0] += 1; a[1] += float(x[4] or 0) / 3600; a[2] += bool(x[7])
for x in foto: a = sv[x[0]]; a[3] += 1; a[4] += bool(x[6])
svod = [[k, a[0], round(a[1], 1), a[2], a[3], a[4]] for k, a in sorted(sv.items())]; svod.append(["ВСЕГО"] + [round(sum(x[i] for x in svod), 1) for i in range(1, 6)])

# ── книга
B = openpyxl.Workbook(); B.remove(B.active); HF, HC = PatternFill("solid", fgColor="1F3864"), Font(bold=True, color="FFFFFF"); TOP = Alignment(vertical="top", wrap_text=True); TOP1 = Alignment(vertical="top")
def list_(n, H, X, wid, wrap=()):
    s = B.create_sheet(n); s.append(H)
    for r in X: s.append([cel(v) if isinstance(v, str) else v for v in r])
    for c in s[1]: c.fill, c.font, c.alignment = HF, HC, Alignment(vertical="center", wrap_text=True)
    for i, w in enumerate(wid): s.column_dimensions[L(i + 1)].width = w
    s.freeze_panes = "A2"; return s
P = B.create_sheet("Поиск"); P["A1"], P["B1"], P["D1"] = "Что ищем:", "Валенсия", "← впишите в B1 слово или кусок слова: кот, снег, дождь, 2025-07, фраза из речи. В B2 «да», чтобы видеть только то, что можно публиковать"
P["A2"], P["B2"] = "Только можно:", ""; P["A1"].font = P["A2"].font = Font(bold=True); P["B1"].fill = P["B2"].fill = PatternFill("solid", fgColor="FFF2CC"); P["B1"].font = Font(bold=True, size=14)
def zapros(l, last, sel, gde, mk):
    q = lambda s: s.replace('"', '""')
    u = " or ".join(f"lower({c}) contains '\"&LOWER($B$1)&\"'" for c in gde)
    return f"IF($B$1=\"\",\"\",IFERROR(QUERY('{l}'!A2:{last},\"select {sel} where ({u})\"&IF($B$2=\"да\",\" and {mk} = 'да'\",\"\")&\" order by B desc limit 400\",0),\"нет\"))"
FV = zapros("Видео", f"R{len(video) + 1}", "B,A,D,E,G,H,I,J,O,P,Q,R", "BDHIJKLMQ", "G"); FP = zapros("Фото", f"L{len(foto) + 1}", "B,A,D,F,G,H,K,L", "BDGHIK", "F")
def form(f):                                            # так Google сам выгружает свои функции, при загрузке он их узнаёт обратно
    f = f.replace('"', '""'); part = [f[i:i + 240] for i in range(0, len(f), 240)]
    for i in range(len(part) - 1):                      # пару кавычек между кусками не разрывать
        n = len(part[i]) - len(part[i].rstrip('"'))
        if n % 2: part[i + 1] = '"' + part[i + 1]; part[i] = part[i][:-1]
    return '=IFERROR(__xludf.DUMMYFUNCTION("' + '"&"'.join(part) + '"),"")'
for i, h in enumerate(["Дата", "Раздел", "Где", "Сек", "Можно брать", "Что в кадре", "По секундам", "О чём речь", "Звучало в", "Уже стоял", "Файл", "Ссылка", "", "Дата", "Раздел", "Где", "Можно брать", "Что на фото", "Темы", "Файл", "Ссылка"]):
    if h: c = P.cell(4, i + 1, h); c.fill, c.font = HF, HC
P["A5"], P["N5"] = form(FV), form(FP); P.freeze_panes = "A5"
for i, w in enumerate([12, 16, 16, 7, 14, 40, 50, 40, 24, 20, 34, 24, 3, 12, 14, 16, 14, 50, 26, 34, 24]): P.column_dimensions[L(i + 1)].width = w
list_("Видео", HV, video, [16, 11, 7, 18, 8, 8, 14, 45, 60, 40, 60, 32, 16, 28, 28, 24, 40, 30])
list_("Фото", HP, foto, [16, 11, 7, 18, 8, 14, 60, 34, 34, 24, 40, 30])
list_("Банк живых кадров", HB, bank, [5, 22, 40, 9, 60, 30, 50, 9, 50, 40])
list_("Карта по месяцам", ["Месяц", "Видео", "Минут", "Фото", "Что есть на видео (можно брать)", "Что есть на фото (можно брать)", "Личного (не брать)"], karta, [10, 8, 8, 8, 90, 90, 12])
list_("Сводка", ["Раздел", "Видео", "Часов", "Описано видео", "Фото", "Описано фото"], svod, [36, 10, 10, 14, 10, 14])
import datetime
KAK = [f"Единая опись всех видео и фото Евгения. Обновлено {datetime.datetime.now():%d.%m.%Y}. Робот opis2.yml каждую ночь дописывает новое сам",
       "Поиск: впишите слово в B1 на листе «Поиск» (кот, снег, дождь, 2025-07, фраза из речи). Слева видео, справа фото. В B2 «да» — только то, что можно публиковать",
       "Видео: каждый файл одной строкой. «Что происходит по секундам» — минута:секунда и что видно. «Слова дословно» — секунда в скобках и текст, распознано машиной, перед цитатой переслушать",
       "Фото: каждый файл одной строкой, что на нём, где, к каким темам подходит",
       "Банк живых кадров: готовые куски 2–8 секунд без звука, 1080 на 1920, лежат в «Брокер/Вставки/Живые кадры». Для монтажа смотреть сюда первым",
       "Можно брать: «да» — можно; «НЕТ» — личное, семья, платный гайд; «проверить» — в кадре люди, ребёнок, документ или экран, сначала посмотреть глазами. Сына и родных в посты и рекламу не берём. «да» поставила машина, поэтому кадр перед вставкой всё равно посмотреть",
       "Обменка — не в публичные ролики. Документы, карты, пароли и фразы от кошельков не публиковать никогда",
       f"Поставил кусок или фото в ролик — допишите название ролика в столбец «{RUCH}». Робот его сохраняет, остальные столбцы он собирает заново, править их руками нет смысла",
       "Где снято: по меткам телефона. Пусто — телефон место не записал"]
k = B.create_sheet("Как искать"); k.column_dimensions["A"].width = 150
for x in KAK: k.append([x]); k.cell(k.max_row, 1).alignment = TOP
B.save(f"{T}/novaya.xlsx")
for n, H, X in (("видео", HV, video), ("фото", HP, foto), ("банк живых кадров", HB, bank)):   # то же текстом: чату проще искать grep-ом
    open(f"{T}/опись — {n}.tsv", "w", encoding="utf-8").write("\n".join("\t".join(re.sub(r"[\t\n]+", " / ", s_(v)) for v in r) for r in [H] + X))
os.makedirs(f"{T}/rasshifrovki", exist_ok=True)
for f, t in dlin: open(f"{T}/rasshifrovki/" + re.sub(r'[\\/:*?"<>|]', "_", os.path.basename(f["p"])) + ".txt", "w", encoding="utf-8").write(f["p"] + "\n" + url(f["id"]) + "\n\n" + re.sub(r" (?=\[\d+\])", "\n", t))
print(f"видео {len(video)}, описано {ops}; фото {len(foto)}, описано {opf}; банк {len(bank)}; ручных отметок {len(ruch)}; длинных расшифровок {len(dlin)}; нашёл, где звучало: {sum(bool(x[14]) for x in video)}")

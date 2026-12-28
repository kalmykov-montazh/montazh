# 13.12.2026 (решение Евгения): подбор окошка сайта в ролике — сам, по словам ролика.
# В spec: "sait": "auto" — по теме, а если тема не нашлась, то по кругу; "sait": "travel" — раздел сервисов поездок по теме
# (eSIM, VPN, рейс задержали, багаж, авто, отели, трансфер, паромы, поезда, экскурсии, страховка в поездку).
# В окошке крупно нужда человека, а не марка (Surfshark и AliExpress зрителю ничего не говорят).
# Скрины: hf/sait_skriny/usl_*.png (skrin-kartochki.yml) и razd_*.png (skrin-razdely.yml).
# Соседние ролики: выбор по hash имени ролика, поэтому соседи почти всегда разные.
import re, zlib

H = ". Ссылка в шапке профиля"

def ok(img, text): return {"img": img, "text": text + H}

R = {
    "yuristy": ok("usl_yuristy.png", "Документы и ВНЖ — проверенные юристы"),
    "shpargalka": ok("shpargalka_oshibki.png", "Бесплатная шпаргалка: 5 ошибок при переходе с защиты на ВНЖ"),
    "ipoteka": ok("usl_ipoteka.png", "Ипотека в Испании? Подключим проверенного брокера"),
    "rastam": ok("usl_rastam.png", "Машина на испанских номерах — всё под ключ"),
    "oae": ok("usl_oae.png", "Квартира в Дубае или Эмиратах"),
    "perevod": ok("usl_perevod.png", "Перевод денег в Испанию из вашей страны, с документами"),
    "upravl": ok("usl_upravl.png", "Сдаёте квартиру? Управление под ключ"),
    "mebel": ok("usl_mebel.png", "Кухни и шкафы на заказ в Валенсии"),
    "remont": ok("usl_remont.png", "Ремонт квартиры под ключ в Валенсии"),
    "kondic": ok("usl_kondic.png", "Установка и чистка кондиционеров"),
    "strahovka": ok("usl_strahovka.png", "Страховка для ВНЖ, жилья и поездок"),
    "espanole": ok("usl_espanole.png", "Испанский в Валенсии — школы, с которыми работаем"),
    "bbva": ok("bbva.png", "Счёт в BBVA — до 450 € по моему коду"),
    "chek": ok("chek.png", "Бесплатный чек-лист перед договором аренды"),
    "razbor": ok("razbor.png", "Проблема с квартирой? Разберу ваш договор"),
    "novosti": ok("novosti.png", "Новости Испании каждый день"),
    "magaziny": ok("razd_magaziny.png", "Магазины со скидками — по разделам на сайте"),
    # 13.12.2026 (Евгений: «Dropply везде, скрин для видео»): спортивное питание, Addrevenue
    "dropply": ok("usl_dropply.png", "Протеин и креатин с доставкой по Испании"),
    # 14.12.2026: Maikai Pets (Addrevenue) — лакомства и добавки для собак и кошек
    "maikai": ok("usl_maikai.png", "Лакомства и добавки для собак и кошек"),
    # 14.12.2026: Webgains — TUI Musement (билеты, парки, экскурсии), WattCycle (аккумуляторы на случай отключения света)
    "tui": ok("usl_tui.png", "Билеты в музеи, парки развлечений и на экскурсии"),
    "wattcycle": ok("usl_wattcycle.png", "Свет и холодильник, даже когда отключили электричество"),
    # сервисы для поездок, по разделам
    "esim": ok("razd_esim.png", "Интернет за границей без роуминга"),
    "vpn": ok("razd_vpn.png", "Свой банк и ТВ из любой страны через VPN"),
    "reys": ok("razd_reys.png", "Рейс задержали или отменили? Можно вернуть деньги"),
    "bagazh": ok("razd_bagazh.png", "Где оставить чемодан в любом городе"),
    "avto": ok("razd_avto.png", "Аренда машины в Испании и Европе"),
    "oteli": ok("razd_oteli.png", "Ещё ищете квартиру или едете в поездку? Отели по всему миру"),
    "transfer": ok("razd_transfer.png", "Трансфер из аэропорта до двери"),
    "paromy": ok("razd_paromy.png", "Билеты на паромы и на острова"),
    "poezda": ok("razd_poezda.png", "Билеты на поезда по Испании и Европе"),
    "ekskursii": ok("razd_ekskursii.png", "Экскурсии на русском и билеты в музеи"),
    "str_poezdka": ok("razd_strahovka.png", "Страховка в поездку за пару минут"),
    "bilety": ok("razd_bilety.png", "Дешёвые авиабилеты по Испании и Европе"),
    "poezdki": ok("razd_poezdki_vse.png", "Всё для поездки — по разделам на сайте"),
    # 21.12.2026: плашки-ситуации Muse (скрина нет, в ролик идёт сразу плашка)
    "otel_p": ok("muse_otel_pervye.png", "Ещё ищете квартиру? Отель на первые две недели"),
    "avto_sv": ok("muse_avto_svoey.png", "Своей машины пока нет? Аренда по всему миру"),
    "rodnye": ok("muse_rodnye.png", "Родные летят в гости? Билеты, страховка, трансфер"),
    "reys_ot": ok("muse_reys_otmenili.png", "Отменили рейс? Проверьте компенсацию"),
    "bagazh_v": ok("muse_bagazh_vecher.png", "Рейс только вечером? Сдайте чемодан на хранение"),
    "vpn_bank": ok("muse_vpn_bank.png", "Не открывается банк? VPN на телефон и компьютер"),
    "shk_viza": ok("muse_shkoly_viza.png", "Хотите учиться в Испании? Школы и учебная виза"),
    "poezda_m": ok("muse_poezda.png", "Едете поездом? Билеты по Испании и Европе"),
    "str_vnzh": ok("muse_strahovka_vnzh.png", "Нужна страховка для ВНЖ? Полисы на выбор"),
    "zhile": ok("muse_zhile.png", "Квартира в Валенсии? Снять, сдать, купить, продать"),
    "avtotur": ok("muse_avtotur.png", "Нужна машина из Европы? Автотур со специалистом"),
    "perevodchik": ok("muse_perevodchik.png", "Не хватает испанского? Переводчик пойдёт с вами"),
    "diplom": ok("muse_diplom.png", "Диплом не испанский? Помощь с омологацией"),
    "vse": ok("muse_vse_dlya_zhizni.png", "Живёте в Испании? Всё для жизни в одном месте"),
}

# порядок важен: сначала узкие темы поездок, потом услуги
TEMY = [
    (r"задерж\w* рейс|рейс\w* задерж|отмен\w* рейс|компенсац\w* за рейс", ["reys_ot", "reys"]),
    (r"багаж|чемодан|камер\w* хранени", ["bagazh_v", "bagazh"]),
    (r"есим|esim|роуминг|сим.?карт", ["esim"]),
    (r"\bvpn\b|впн|не открывается", ["vpn_bank", "vpn"]),
    (r"аренд\w* (машин|авто)|прокат\w* (машин|авто)|взять машину|своей машины", ["avto_sv", "avto"]),
    (r"трансфер|из аэропорта|до аэропорта", ["transfer"]),
    (r"паром|ибиц|майорк|менорк|балеарск", ["paromy"]),
    (r"поезд|электричк|\bave\b|ренфе|renfe", ["poezda"]),
    (r"экскурс|музе|достопримечат", ["ekskursii"]),
    (r"страховк\w* (в|на) поездк|туристическ\w* страховк", ["str_poezdka"]),
    (r"авиабилет|перел[её]т|лоукост|ryanair|райанэйр", ["bilety", "oteli"]),
    (r"отел|гостиниц|букинг|booking", ["oteli"]),
    (r"родн\w* (лет|в гост|приезж)|в гости", ["rodnye"]),
    (r"путешеств|отпуск|поездк|съездить", ["poezdki", "esim", "oteli", "ekskursii"]),
    (r"кондиционер|жар[аы]\b|зно[йя]", ["kondic"]),
    (r"ремонт\w* (квартир|дом|жиль|ванн|кухн)|строител", ["remont"]),
    (r"дуба|эмират|оаэ", ["oae"]),
    (r"ипотек", ["ipoteka"]),
    (r"(купить|продать|покупк\w*|продаж\w*) (квартир|жиль|дом)", ["zhile", "ipoteka"]),  # 21.12.2026 Сергей
    (r"сдать квартир|сда[юёе]\w* квартир|посуточн|туристическ\w* лиценз|хозяев\w* квартир", ["upravl", "zhile"]),
    (r"автотур|подержанн|пригон|пригна|машин\w* из (европ|герман|нидерланд|бельг)", ["avtotur", "rastam"]),  # 28.12.2026 Александр
    (r"переводчик|при[её]м\w* (к|у) врач|языков\w* барьер", ["perevodchik"]),  # 28.12.2026 Анастасия
    (r"омологац|диплом", ["diplom"]),  # 28.12.2026 Анастасия
    (r"растамож|номера|\bitv\b|обмен\w* прав|водительск", ["rastam"]),
    (r"перевод\w* (денег|из украин)|банк спрос|происхожден\w* денег|сбережен|наличн", ["perevod"]),
    (r"мебел|кухн\w* на заказ|шкаф", ["mebel"]),
    (r"учебн\w* виз|учиться в испани", ["shk_viza"]),
    (r"испанск\w* язык|языков\w* школ|\bdele\b", ["espanole", "shk_viza"]),
    (r"страховк\w* для внж|медстрах", ["str_vnzh", "strahovka"]),
    (r"страхов", ["strahovka"]),
    (r"временн\w* защит|модификац|\bвнж\b|\btie\b|резиденц|гражданств|аутоном|автоном|налог|документ", ["yuristy", "shpargalka"]),
    (r"залог|договор аренд|хозяин|выселен|съехать", ["zhile", "otel_p", "oteli", "razbor"]),  # 20.12.2026: отель на первое время, разбор изредка
    (r"снять квартир|аренд", ["zhile", "otel_p", "oteli", "chek"]),
    (r"спортзал|тренажерн|тренировк|фитнес|протеин|креатин|спортпит|спортивн\w* питани|качалк|мышц|похуде", ["dropply"]),
    (r"собак|кошк|питом|ветеринар|корм для|лакомств", ["maikai"]),  # 14.12.2026
    (r"парк развлечен|портавентур|portaventura|аквапарк|музе|достопримечат", ["tui"]),  # 14.12.2026
    (r"отключени\w* (свет|электрич)|без света|блэкаут|апагон|автодом|кемпер|солнечн\w* панел", ["wattcycle"]),  # 14.12.2026
    (r"меркадон|цены в магазин|покупк|скидк|amazon|амазон|алиэкспресс", ["magaziny"]),
    (r"сч[её]т в банке|открыть сч[её]т|банковск\w* сч[её]т", ["bbva"]),
]

# Общий круг. Протеин, корм, кухни, ремонт, Дубай, кондиционеры — только в ролик ровно на эту тему
# 20.12.2026 (Евгений, единая концепция): половина — поездки и VPN, юристы 3 из 20, остальное партнёры
# 21.12.2026: круг 30, как в scripts/plashki_muse/vybor.py
KRUG = ["oteli", "yuristy", "otel_p", "espanole", "bilety", "avtotur", "vpn_bank", "ipoteka", "reys_ot", "str_vnzh", "avto", "shpargalka", "rodnye", "perevodchik", "esim", "perevod", "bagazh_v", "yuristy", "poezda", "rastam", "transfer", "vpn", "shk_viza", "avto_sv", "diplom", "yuristy", "str_poezdka", "shpargalka", "paromy", "zhile", "poezdki", "yuristy", "vse"]
# скрин -> плашка Мус (hf/plashki_muse/<имя>.png). Нет пары — остаётся старый скрин
MUSE = {"usl_yuristy.png": "yurist", "shpargalka_oshibki.png": "zashita_vnzh", "usl_ipoteka.png": "ipoteka", "usl_rastam.png": "avto", "usl_oae.png": "dubai", "usl_perevod.png": "perevod",
        "usl_upravl.png": "upravlenie", "usl_mebel.png": "kuhni", "usl_remont.png": "remont", "usl_kondic.png": "kond", "usl_strahovka.png": "strahovka", "usl_espanole.png": "shkoly",
        "chek.png": "arenda", "chek-list.png": "arenda", "razbor.png": "dogovor", "konsultaciya.png": "dogovor", "usl_dropply.png": "protein", "usl_maikai.png": "lakomstva", "usl_tui.png": "ekskursii",
        "razd_esim.png": "esim", "razd_vpn.png": "vpn", "razd_reys.png": "reys", "razd_bagazh.png": "bagazh", "razd_avto.png": "arenda_avto", "usl_avto.png": "arenda_avto", "razd_oteli.png": "oteli",
        "razd_transfer.png": "transfer", "razd_paromy.png": "paromy", "razd_poezda.png": "poezda", "razd_ekskursii.png": "ekskursii", "razd_strahovka.png": "strahovka_poezdka",
        "razd_bilety.png": "bilety", "razd_poezdki_vse.png": "polet", "puteshestviya.png": "polet", "plitki.png": "pereezd", "shapka.png": "pereezd",
        "muse_otel_pervye.png": "otel_pervye", "muse_avto_svoey.png": "avto_svoey", "muse_rodnye.png": "rodnye", "muse_reys_otmenili.png": "reys_otmenili", "muse_bagazh_vecher.png": "bagazh_vecher", "muse_vpn_bank.png": "vpn_bank", "muse_shkoly_viza.png": "shkoly_viza", "muse_poezda.png": "poezda", "muse_strahovka_vnzh.png": "strahovka_vnzh", "muse_vse_dlya_zhizni.png": "vse_dlya_zhizni", "muse_zhile.png": "zhile", "muse_avtotur.png": "avtotur", "muse_perevodchik.png": "perevodchik", "muse_diplom.png": "diplom"}
def muse(img, text=""):
    if img == "usl_perevod.png" and re.search("украин", (text or "").lower()): return "perevod_ua"
    return MUSE.get(img)
TRAVEL = ["otel_p", "avto_sv", "rodnye", "reys_ot", "bagazh_v", "vpn_bank", "esim", "reys", "bagazh", "avto", "transfer", "vpn", "oteli", "ekskursii", "paromy", "poezda", "str_poezdka", "bilety", "poezdki"]


def vybrat(tekst, imya, tolko_poezdki=False):
    t = (tekst or "").lower().replace("ё", "е")
    seed = zlib.crc32((imya or t[:200]).encode("utf-8"))
    for rx, keys in TEMY:
        if tolko_poezdki and keys[0] not in TRAVEL: continue
        if re.search(rx.replace("ё", "е"), t):
            k = keys[seed % len(keys)]
            return dict(R[k]), "по теме: " + k
    spisok = TRAVEL if tolko_poezdki else KRUG
    k = spisok[seed % len(spisok)]
    return dict(R[k]), "по кругу: " + k


if __name__ == "__main__":
    import sys
    print(vybrat(" ".join(sys.argv[2:]), sys.argv[1]))

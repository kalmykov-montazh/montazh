# Blotato: Instagram, Threads, TikTok, YouTube (решение Евгения 22.10.2026). Facebook остаётся на роботе (fb.py).
# Берёт ролики, которые planner.py уже поставил в Facebook (_план.json), и ставит их в Blotato на 10 минут позже FB.
# Если это время уже прошло — через 20–30 минут. Ролики с прошедшей датой не трогает (они уже выложены).
# Ключ API — файл blotato_ключ.txt рядом со скриптом. Учёт — «_задания\_blotato.json», чтобы не ставить дважды.
# Без браузера, лимит Claude не тратит. Ошибки — в журнал и в Telegram (как у робота FB).
# X (Twitter) добавлен 22.10.2026: не все ролики, а 1–3 в день по плану наращивания (X_PLAN), только до 2:20,
# короткий текст без ссылок. Ошибки X не мешают переносу папки в «опубликованные».
# LinkedIn добавлен 23.10.2026: прогрев — вт, чт, сб по 1 ролику (вечерний), без путешествий (ПАЛЬМА/ПУТЕШ),
# текст — упаковка целиком без ссылок. LinkedIn тоже не влияет на перенос папки.
# Bluesky добавлен 23.10.2026: новый аккаунт, наращивание как у X (BS_PLAN), видео до 3:00, текст до 300 знаков без ссылок.
# Проверка исправлена 23.10.2026: после переноса времени старый id отвечает «in-progress» вечно — теперь check() ищет пост
# в списке GET /v2/posts (сеть + видео), «не ясно» пишет в журнал раз в час, через 2 часа — журнал + Telegram.
# TikTok (23.10.2026): API TikTok не берёт картинку-обложку, только кадр видео. Основное решение — автомонтаж вшивает
# обложку первым кадром. ВРЕМЕННО, для роликов, смонтированных до этого: если первый кадр не похож на обложка.jpg,
# скрипт через ffmpeg делает копию с обложкой первым кадром (1/30 с) только для TikTok. Нет ffmpeg — уходит обычное видео.
# Текстовые посты (24.10.2026): задания из «Посты!\Соцсети\*.json» → Threads, X, Bluesky, Instagram (с картинкой), LinkedIn.
# 07.11.2026: упавшие сети перевыкладывает только облачный сторож (_blotato_повторы.json), компьютер подхватывает новый id.
# 09.11.2026: Blotato часто оставляет X и Bluesky в «in-progress», хотя пост вышел. Bluesky теперь проверяется напрямую
# через открытый API (без ключа), X без ошибки через 2 часа помечается «вышел?» без тревоги. Копия до правки — blotato.py.bak0911.
# 23.11.2026: side_retry — разовая выкладка в X/Bluesky/LinkedIn по _соцсети_повтор.txt (копия до правки — blotato.py.bak2311side).
# 11.11.2026: новые ролики в Blotato (IG, TikTok, YouTube, Threads) ставит облако — рубильник _blotato_облако_вкл.txt.
# Компьютер забирает записи из _blotato_облако.json (_adopt_cloud) и дальше проверяет, X/Bluesky/LinkedIn, архив. Копия до правки — blotato.py.bak1111.
# С 23.10.2026 опубликованные папки — по месяцам: «!!!ШОРТЫ ОПУБЛИКОВАННЫЕ\Октябрь 2026», список роликов — один, в корне.
import json, re, os, struct, time, random, datetime, shutil, subprocess, tempfile, glob, urllib.request, urllib.error, urllib.parse
from pathlib import Path
from common import HERE, PUB, QUEUE, ROOT, log, read_pack, pack_guard, caption_problems

API = 'https://backend.blotato.com/v2'
KEYS = [HERE / 'blotato_ключ.txt', HERE / 'blotato_ключ.txt.txt']
STATE = QUEUE / '_blotato.json'
LOCK = QUEUE / '_blotato.lock'
FBPLAN = QUEUE / '_план.json'
MOVE = QUEUE / '_blotato_перенос.json'      # {"папка": "2026-10-22 19:30"} — перенести время в 4 сетях
DONE_DIR = ROOT / 'Брокер' / 'Опубликованные' / 'Шортсы'  # вышло везде — папка уезжает сюда
PLATFORMS = ['youtube', 'instagram', 'tiktok', 'threads']
DELAY_MIN = 10
YT_SPAIN = '54490'                # «С нуля в Испании»; крипто-канал 54914 ведёт crypto_yt.py (25.10.2026)                    # через сколько минут после Facebook

# X (Twitter): с какой даты, и сколько роликов в день до какой даты включительно (решение Евгения 22.10.2026)
X_START = '2026-10-23'
# 26.10.2026: 1 в день до 4.11, неделя по 2, две недели по 3, с 26.11 — все 4
X_PLAN = [('2026-11-04', 1), ('2026-11-11', 2), ('2026-11-25', 3), ('9999-12-31', 4)]
X_MAX_SEC = 140                   # видео в X — не длиннее 2:20
X_SAFE_SEC = 139                  # 21.11.2026: ровно 2:20 X может не принять — всё, что длиннее 2:19, режем до 2:19
X_TRIM_MAX = 180                  # режем только ролики до 3:00 (длиннее — пропуск, иначе теряется слишком много)
X_MAX_TEXT = 280

# LinkedIn (личный профиль): с какой даты, в какие дни недели (0=пн … 5=сб), сколько роликов в такой день
LI_START = '2026-10-23'
LI_DAYS = {1, 3, 5}                # вторник, четверг, суббота — только до LI_DAILY
LI_PER_DAY = 1
# 26.10.2026: до 8.11 — вт/чт/сб по 1; с 9.11 — каждый день по 1; с 23.11 — каждый день по 2
LI_DAILY = '2026-11-09'
LI_TWO = '2026-11-23'
# в LinkedIn только деловые темы: недвижимость, аренда, налоги, деньги, документы, работа
LI_TOPIC = re.compile(r'недвиж|аренд|квартир|жиль|ипотек|налог|залог|арендат|хозя|собственник|покуп|прода|сдач|сдать|сдаю|окупас|'
                      r'риэлт|агентств|нотари|договор|контракт|автоном|autónomo|irpf|ibi|itp|plusval|бизнес|зарплат|работ|'
                      r'внж|пмж|документ|штраф|закон|пенси|выплат|\bнедв\b|\bск\b|\bбиз\b', re.I)
LI_SKIP = ('ПАЛЬМА', 'ПУТЕШ')     # ролики про путешествия в LinkedIn не ставим
LI_MAX_TEXT = 3000
# 01.01.2027 (решение Евгения): LinkedIn отключён от Blotato, за 90 дней 187 показов на ~100 роликов. Дальше там только
# тексты на испанском для партнёров, их ставят руками из браузера. Включить обратно: вернуть аккаунт в Blotato и убрать LI_STOP
LI_STOP = '2027-01-01 16:00'

# Bluesky: новый аккаунт (23.10.2026) — 1 ролик в день две недели, потом 2, потом 3
BS_START = '2026-10-24'
# 26.10.2026: 1 в день до 6.11, неделя по 2, две недели по 3, с 28.11 — все 4
BS_PLAN = [('2026-11-06', 1), ('2026-11-13', 2), ('2026-11-27', 3), ('9999-12-31', 4)]
BS_MAX_SEC = 180                  # видео в Bluesky — не длиннее 3:00
BS_MAX_TEXT = 300
BS_MAX_MB = 95                     # 19.11.2026: Bluesky принимает видео до 100 МБ — тяжелее уходит облегчённой копией
SIDE_AHEAD = 3                    # 23.11.2026 (решение Евгения): все сети, включая X, Bluesky, LinkedIn, — на 3 дня (сегодня + 2); было 2 с 17.11

# Плейлисты YouTube (новая структура из 10 плейлистов, решение Евгения 25.10.2026;
# файл проекта «YouTube — плейлисты и автораскладка шортсов»). Один плейлист на шортс, по id.
PL = {
    'rent':   'PLmG0Z0zkAWLwU3v8reBkiRdjnH8qHWpAq',  # Аренда и недвижимость в Испании
    'vnzh':   'PLLpbvRw71C5k',                       # ВНЖ, временная защита и документы в Испании
    'auto':   'PLmG0Z0zkAWLzmm9HIJ2kkdDgvIwK1tfh2',  # Машины, ПДД и штрафы в Испании
    'money':  'PLmG0Z0zkAWLxx4cP0WvC8xi0_WFgcB11q',  # Деньги в Испании: налоги, пенсия, работа
    'life':   'PLmG0Z0zkAWLzY3ODXfC6Saa2CoCZ4XwxE',  # Жизнь в Испании: цены, быт, адаптация
    'vlc':    'PLmG0Z0zkAWLwsAe8qpWYaV-1dRsQeJ1V3',  # Валенсия: районы, город и праздники
    'travel': 'PLEL0Wb3EBHw8',                       # Путешествия без переплат!
    'path':   'PLmG0Z0zkAWLwBClBzRVxdvlwf1H0u2vqH',  # Мой путь: с нуля в третий раз
    'obj':    'PLmG0Z0zkAWLylDNlBRwcudBVTJpsLOPRF',  # Квартиры в Валенсии: аренда и продажа
}
LABELS = [
    (('ПАЛЬМА', 'ПУТЕШ'), 'travel'),
    (('НЕДВ', 'СК'), 'rent'),
    (('ВНЖ',), 'vnzh'),
    (('АВТО',), 'auto'),
    (('БИЗ',), 'money'),
    (('ПУТЬ',), 'path'),
    (('ЖИЗНЬ',), 'life'),
]
# для ЖИЗНЬ и роликов без метки — уточнение по словам в имени папки (первое совпадение)
WORDS = [
    (('защит', 'внж', 'пмж', 'арраиго', 'гражданств', 'nie', 'tie', 'прописк', 'empadron', 'документ'), 'vnzh'),
    (('штраф', 'пдд', 'маяч', 'номер', 'машин', 'авто', 'парковк', 'права'), 'auto'),
    (('налог', 'пенси', 'стаж', 'imv', 'пособ', 'выплат', 'банк', 'autonomo', 'автоном', 'зарплат', 'работ'), 'money'),
    (('аренд', 'квартир', 'жиль', 'окупас', 'залог', 'ипотек', 'недвиж'), 'rent'),
    (('валенси', 'район', 'fallas', 'праздник', 'пляж'), 'vlc'),
    (('соцсет', 'подписчик', 'блогер', 'youtube', 'тикток', 'instagram'), 'path'),
    (('отел', 'билет', 'багаж', 'букинг', 'путешеств'), 'travel'),
]

def _key():
    for k in KEYS:
        if k.exists():
            return k.read_text(encoding='utf-8-sig').strip()
    return None

# 06.12.2026 (решение Евгения): в Threads ссылки в посте режут охват, а в ответах кликаются и там много просмотров.
# Под каждым нашим постом Threads — ОДИН ответ-продолжение (additionalPosts) с рекламой: по теме ролика, иначе по кругу.
_TH_LBL = {
 "expondo": "🍳 Открываете в Испании кафе или мастерскую? Оборудование с доставкой",
 "diplom": "🎓 Хотите работать в Испании по своей профессии? Помощь с омологацией диплома, можно из другой страны",
 "perevodchik": "🗣 Записались к врачу, а испанского не хватает? Переводчик пойдёт с вами",
 "avtotur": "🚗 Хотите купить машину в Европе, а одному ехать страшновато? Автотур вместе со специалистом",
 "saily": "📶 eSIM Saily: интернет в поездке без роуминга",
 "axa": "🩺 Едете в отпуск? Страховка в поездку оформляется за пару минут, полис сразу на почту",
 "paromy": "⛴ Собираетесь на острова или в Марокко? Цены и рейсы всех паромов в одном месте",
 "trainline": "🚆 Едете поездом? Билеты по Испании и Европе в одном поиске",
 "avto": "🚗 Своей машины пока нет или едете в отпуск? Аренда авто по всему миру, цены можно сравнить здесь",
 "bilety": "✈️ Летите к родным или ждёте их в гости? Цены на авиабилеты можно сравнить здесь",
 "oteli": "🏨 Ещё ищете квартиру или едете в поездку? Отели по всему миру, есть много вариантов дешевле Booking",
 "simbye": "📲 Едете за границу? eSIM с интернетом на 15% дешевле по промокоду KALMYKOV",
 "transfer": "🚕 Прилетаете ночью или с чемоданами? Трансфер до двери, цена известна заранее",
 "ekskursii": "🗺 Экскурсии по Испании на русском от местных гидов",
 "muzei": "🏛 Экскурсии и билеты на достопримечательности по всему миру",
 "tiqets": "🎫 Билеты в музеи без очереди",
 "audiogid": "🎧 Аудиогид на русском в телефоне — гуляете сами",
 "sputnik": "🗺 Экскурсии по Валенсии, Барселоне и Мадриду на русском",
 "bagazh": "🧳 Выселились утром, а рейс вечером? Чемодан можно сдать на хранение на пару часов",
 "vio": "🏨 Отели по всему миру с реальными ценами",
 "airalo": "📶 eSIM Airalo — интернет по всей Европе без роуминга",
 "esim": "🌐 eSIM Yesim — интернет в 200+ странах",
 "economybookings": "🚙 Прокат авто в аэропортах Испании — сравнение цен",
 "qeeq": "🚘 Прокат авто на долгий срок дешевле",
 "autoeurope": "🚗 Прокат авто с базовой страховкой в цене",
 "getrentacar": "🔑 Машина от местных прокатов без большого депозита",
 "welcome": "🚖 Встреча в аэропорту с водителем, цена известна заранее",
 "aviaapp": "🔔 Приложение Aviasales — сообщит, когда билет подешевеет",
 "kompensaciya": "✈️ Рейс опоздал или его отменили? Проверьте здесь, положена ли вам компенсация",
 "yuristy": "⚖️ Вопрос по ВНЖ, защите или налогам? Первая консультация юриста бесплатно",
 "strahovka": "🛡 Нужна страховка для ВНЖ, квартиры или здоровья? Специалист подскажет вариант",
 "ipoteka": "🏦 Покупаете квартиру в Испании или банк уже отказал? Брокер подберёт ипотеку",
 "rastamozhka": "🚙 Машина на иностранных номерах? Растаможка, перерегистрация и обмен прав",
 "investory": "🏚 Квартиры с жильцами и с торгов — для инвесторов",
 "oae": "🌴 Квартира в Дубае и Эмиратах: подбор под ваш бюджет, для жизни или сдачи",
 "mebel": "🪑 Кухни, шкафы и гардеробные на заказ в Валенсии: замер, изготовление и установка",
 "remont": "🔨 Ремонт квартиры под ключ",
 "kondicionery": "❄️ Кондиционеры: установка и чистка",
 "legalizaciya": "💶 Перевод денег из Украины в Испанию с документами для испанского банка",
 "zhile": "🔑 Хотите снять, сдать, купить или продать квартиру в Валенсии? Оставьте заявку, агент свяжется с вами",
 "upravlenie": "🏠 Сдаёте квартиру и некогда ею заниматься? Управление под ключ",
 "bbva": "💳 Счёт в BBVA и бонус до 450 € по коду приглашения",
 "cheklist": "📋 Бесплатный чек-лист: 10 пунктов до подписи договора аренды",
 "razbor": "📝 Разбор договора аренды — от 80 €",
 "priehal": "📗 Гайд «Приехал в Испанию»: защита, TIE, прописка, банк — всё по шагам, с телефонами",
 "arendagaid": "📘 Гайд «Аренда жилья в Испании»: что проверить, прежде чем отдать деньги",
 "videogaid": "🎬 Видеогайд «Договор без ловушек»: проверьте свой договор аренды сами — 29 €",
 "montazh": "🎬 Монтаж роликов через Telegram-бота — 200 бесплатных кредитов",
 "espanole": "🇪🇸 Учите испанский? Школа Españolé в Валенсии, курсы от 16 лет и жильё от школы",
 "aip": "🎓 Учебная виза в Испанию — годовой курс испанского в AIP Language Institute",
 "euroace": "🗣 Разговорный испанский вечером после работы — школа Euroace в Валенсии",
 "vpn": "🔐 Не открывается нужный сайт или банк? Поможет VPN, работает и на телефоне, и на компьютере",
 "surfshark": "🛡 VPN Surfshark: одна подписка на все телефоны и ноутбуки семьи",
 "hidemy": "🕶 VPN HideMy.name: сайт и поддержка на русском",
 "petplan": "🐶 Страховка для собаки или кошки в Испании — лечение и ответственность",
 "petgood": "🦴 Корм, лакомства и всё для питомца с доставкой по Испании",
 "tui": "🎟 Экскурсии, билеты в музеи и парки развлечений по Испании и миру — TUI Musement",  # 14.12.2026 Webgains
 "wattcycle": "🔋 Аккумуляторы для дома и автодома: свет и холодильник работают, когда отключили электричество",  # 14.12.2026 Webgains
 "iberdrola": "⚡ Договор на свет и газ с Iberdrola можно оформить онлайн за несколько минут",  # 16.12.2026 Tradedoubler, 70 € за договор
 "igry": "🎮 Официальные ключи к компьютерным играм для Steam, Epic и GOG со скидками",
 "honor": "📱 Меняете телефон? Смартфоны, ноутбуки и часы HONOR из официального магазина в Испании",  # 21.12.2026 Awin, 5 %  # 16.12.2026 Fortuna Digital (Addrevenue)
 "maikai": "🐶 Натуральные лакомства и добавки для собак и кошек с доставкой за 1–2 дня",  # 14.12.2026 Maikai Pets (Addrevenue)
 "dropply": "💪 Протеин, креатин и витамины для тренировок с доставкой по Испании",  # 13.12.2026 Dropply (Addrevenue)
 "fit2trip": "🧳 Страховка в поездку онлайн — оформляется за пару минут",
 "amigo": "📶 eSIM Amigo — интернет в поездке без роуминга",
 "preply": "🗣 Уроки английского, испанского и других языков онлайн с репетитором",  # 20.12.2026
 "talkual": "🥕 Фрукты и овощи с фермы с доставкой по Испании",
 "vosk": "🗿 Музей восковых фигур Барселоны — билеты онлайн",
 "falyas": "🔥 Едете на Фальяс в Валенсию? Отели на 15–20 марта с реальными ценами",
 "sroki": "📅 Когда у вас 5 лет для ПМЖ и когда менять TIE: посчитает и напомнит бот",  # 18.12.2026
 "fallasgaid": "🔥 Гайд «Фальяс 2027 в Валенсии»: что смотреть, когда и где жить — 4,95 € до 31 января",
 "amazon": "🛒 Что купить в съёмную квартиру в Испании — подборка на Amazon (партнёрская ссылка)",
 "ekonomika": "💶 Цены, налоги и пенсии в Испании коротко каждый день в моём канале",
 "novosti": "📰 Новости и законы Испании коротко в моём канале",
 "sait": "🏠 Аренда, покупка и все мои контакты"
}
_TH_URL = {'sait': 'https://kalmykovgroup.com/?src='}   # 01.01.2027: каналы теперь через /go/novosti и /go/ekonomika, чтобы видеть нажатия по сетям
# Круг и темы — копия sait/_kg/ads.js (круг Telegram-каналов) на 06.12.2026 + наши два канала через каждые 9 позиций + сайт
_TH_TOPIC = [
    ('бензин|дизел|автострад|платн\\S* дорог', 'avto'),   # 01.01.2027: «налог на бензин» — это не к юристам
    ('легализац(?!\\S* (денег|средств|капитал))', 'yuristy'),   # легализация людей — юристы, денег — перевод денег (31.12.2026)
# СНЯТО:expondo     ('(откры(ть|ва\\S*|л\\S*)|оборудован\\S*) (\\S+ ){0,2}(кафе|ресторан|бар([^а-яё]|$)|кофейн|пекарн|салон красоты|мастерск)|оборудован\\S* для (кухн|бизнес|мастерск)', 'expondo'),
    ('омологац|гомологац|(подтвер\\S*|признан\\S*) (\\S+ )?диплом|диплом\\S* (врач|медсест|инженер)|(врач|медсестр|инженер)\\S* (\\S+ )?(диплом|не хватает)', 'diplom'),
    ('переводчик|(при[её]м\\S*|запис\\S*|сходить|пойти) (к|у) врач|языков\\S* барьер', 'perevodchik'),
    ('автотур|подержанн|пригон|пригна|машин\\S* из (европ|герман|нидерланд|голланд|бельг)|(цены на|рынок) (\\S+ )?(авто|машин)', 'avtotur'),
    ('европротокол|авари|\\bдтп\\b', 'strahovka'),
    ('испанск\\w* (язык|слов)|школ\\w* испанск|языков\\w* школ|españolé|espanole|(учить|учат|урок\\w*|курс\\w*) испанск', 'espanole'),
    ('фальяс|фалья|fallas|falles|масклет|mascl', 'falyas'),
    ('фальяс|фалья|fallas|falles|масклет|mascl', 'fallasgaid'),
    ('пмж|larga duraci|\\btie\\b', 'sroki'),
    ('(отмен|задерж)\\S*.{0,15}(рейс|вылет)|забаст\\S*.{0,40}(аэропорт|авиа|пилот|ryanair|vueling|iberia)', 'kompensaciya'),
    ('ипотек|euribor|еврибор', 'ipoteka'),
    ('растамож|украинск\\S* номер|перерегистрац|покупк\\S* (авто|машин)|купить (авто|машин)', 'rastamozhka'),
    # 13.12.2026: investory (Макс) убран по решению 10.12 — недвижимость не рекламируем
    ('легализац|происхожден\\S* (денег|средств)|перевести деньги|перевод\\S* денег|ввоз\\S* денег|завести деньги|крипт|биткоин|стейбл|usdt|наличн\\S* (денег|деньг|евро|доллар)|сбережени|отмыван|блокир\\S* сч[её]т', 'legalizaciya'),
    ('внж|временн\\S* защит|арраиго|arraigo|гражданств|extranjer|миграцион|\\bnie\\b|\\btie\\b|налог|декларац|наследств|адвокат|юрист', 'yuristy'),
    ('временн\\S* защит|\\bnie\\b|\\btie\\b|прописк|empadron|переезд|приехал|украин\\S* беженц|creade', 'priehal'),
    ('открыть сч[её]т|банковск\\S* сч[её]т|\\bbbva\\b|банк\\S* (комисс|карт)', 'bbva'),
    ('договор\\S* (купл|покуп)|купл\\S*.продаж', 'yuristy'),   # 17.12.2026: покупку не разбираем, к юристам
    ('(снять|продать|купить|покупк\\S*|продаж\\S*|аренд\\S*|съ[её]м\\S*) (квартир|жиль|комнат)', 'zhile'),  # 21.12.2026 Сергей берёт всех
    ('договор\\S* аренд|аренд\\S* (квартир|жиль)|залог|хозяин|арендатор|съ[её]м', 'oteli'),  # 20.12.2026: продаём отель на первое время, гайд реже
    ('договор\\S* аренд', 'razbor'),
    ('договор\\S* аренд', 'videogaid'),
    ('аренд\\S* (квартир|жиль)|залог|хозяин|арендатор|жилец|съ[её]м', 'cheklist'),
    ('аренд\\S* (квартир|жиль)|залог|хозяин|арендатор|жилец|съ[её]м', 'arendagaid'),
    ('сдава\\S* квартир|туристическ\\S* квартир|посуточн', 'upravlenie'),
    ('кондиционер|жар[аы]\\b|зно[йя]', 'kondicionery'),
    ('ремонт\\S* (квартир|дом|жиль)|строител', 'remont'),
    ('мебел|кухн\\S* на заказ|шкаф|гардероб', 'mebel'),
    ('сырост|плесен|отоплен|обогрев|осушител|холодно в квартир', 'amazon'),
    ('(^|[^а-яё])поезд|электричк|renfe|ouigo|iryo|железн\\S* дорог', 'trainline'),
    ('паром|балеар|майорк|ибиц|менорк|танжер', 'paromy'),
    ('эмират|оаэ|дуба[йея]|абу.даби|шарджа', 'oae'),
    ('учебн\\S* виз|студенческ\\S* виз|виз\\S* (на |для )?учеб|поступ\\S* в (вуз|университет)', 'aip'),
    ('испанск\\S* (язык|курс)|курс\\S* испанск|учить испанск|языков\\S* школ|школ\\S* испанск|\\bdele\\b', 'espanole'),
    ('испанск\\S* (язык|курс)|курс\\S* испанск|учить испанск|языков\\S* школ|\\bdele\\b', 'euroace'),
    ('\\bvpn\\b|\\bвпн\\b|блокир\\S* (сайт|доступ|приложен)|wi-?fi|вайфай|кибератак|хакер|утечк\\S* данных', 'vpn'),
    ('монтаж|блогер|tiktok|тикток|youtube|ютуб|instagram|инстаграм|соцсет', 'montazh'),
    ('собак|кошк|питом|ветеринар|животн|\\bпс[ауо]\\b', 'petplan'),
# СНЯТО:petgood     ('собак|кошк|питом', 'petgood'),
# СНЯТО:maikai     ('собак|кошк|питом|корм|лакомств|ветеринар', 'maikai'),  # 14.12.2026
    # ПАУЗА 18.12.2026, Iberdrola в соцсетях ждём ответа Tradedoubler: ('сч[её]т\\S* за (свет|газ|электр)|тариф\\S* (на )?(свет|газ|электр)|цен\\S* (на )?(свет|газ|электр)|электроэнерг|электричеств|поставщик\\S* (света|газа|электр)|iberdrola|ибердрол', 'iberdrola'),  # 16.12.2026
# СНЯТО:honor     ('смартфон|нов\\S* телефон|купить телефон|honor|хонор|умн\\S* час|ноутбук', 'honor'),  # 21.12.2026
# СНЯТО:igry     ('видеоигр|компьютерн\\S* игр|\\bsteam\\b|playstation|xbox|nintendo|геймер|игров\\S* (приставк|консол)', 'igry'),  # 16.12.2026
# СНЯТО:tui     ('парк развлечен|портавентур|аквапарк|билет\\S* в музе|достопримечат', 'tui'),  # 14.12.2026 Webgains
# СНЯТО:wattcycle     ('автодом|кемпер|караван|отключени\\S* (свет|электрич)|без света|блэкаут|апагон|солнечн\\S* панел', 'wattcycle'),  # 14.12.2026 Webgains
# СНЯТО:dropply     ('спортзал|тренажерн|тренажёрн|тренировк|фитнес|протеин|креатин|спортпит|качалк|бодибилд|мышц', 'dropply'),  # 13.12.2026
    ('английск|репетитор|уроки онлайн', 'preply'),  # 20.12.2026: стоял talkual, а это овощи с фермы
# СНЯТО:fit2trip     ('страхов\\S* (в поездк|путешеств|для визы)|шенген', 'fit2trip'),
    ('страховк|страховани', 'strahovka'),
    ('рейс|самол[её]т|аэропорт|авиа|лоукост|ryanair|vueling|iberia|wizz', 'bilety'),
    ('(?<!стиральн.. )(?<!стиральной )машин(?!ист)|автомоб|\\bавто\\b|водител|дтп|\\bdgt\\b|водительск\\S* прав|бензин|трасс|\\bitv\\b|парковк', 'avto'),
    ('роуминг|мобильн\\S* (интернет|связ|оператор|тариф)|сим-карт|\\besim\\b', 'simbye'),
    ('музе|выставк|достопримечат', 'muzei'),
    ('экскурс|\\bгид(ы|а|ов|ом)?\\b', 'ekskursii'),
    ('отпуск|турист|туризм|отел|путешеств|на праздники|пасх|\\bмост(а|у|ом)?\\b', 'oteli'),
    ('цен[аыу]|св[её]т\\b|зарплат|пенси|меркадон|деньг|\\bевро\\b', 'ekonomika'),
    ('закон|новост|забастов', 'novosti'),
]
_TH_RING = ["avto", "yuristy", "oteli", "espanole", "bilety", "vpn", "ipoteka", "transfer", "simbye", "kompensaciya", "zhile", "bagazh", "amazon", "trainline", "legalizaciya", "oteli", "novosti", "avto", "yuristy", "bilety", "aip", "muzei", "petplan", "paromy", "rastamozhka", "priehal", "euroace", "avtotur", "diplom", "perevodchik", "ekonomika", "oteli", "upravlenie", "axa", "kompensaciya", "sroki", "avto", "espanole", "ekskursii", "ipoteka", "bilety", "vpn", "novosti", "falyas", "bbva", "transfer", "arendagaid", "simbye", "oae", "bagazh", "zhile", "ekonomika"]  # 20.12.2026: та же концепция, калькулятора и разбора нет

# 08.12.2026 (решение Евгения): текстовые посты в Threads залетают чаще роликов — под ними только денежная реклама (состав с 20.12.2026 — «Реклама и концовки — единая концепция»)
_TH_MONEY = ["avto", "oteli", "yuristy", "ekonomika", "novosti", "bilety", "vpn", "espanole", "kompensaciya", "oteli", "zhile", "transfer", "amazon", "ekonomika", "novosti", "simbye", "bilety", "ipoteka", "yuristy", "trainline", "oteli", "rastamozhka", "avto", "ekonomika", "novosti", "amazon", "vpn", "aip", "bilety", "legalizaciya", "bagazh", "yuristy", "oteli", "ekonomika", "novosti", "euroace", "strahovka", "avto", "amazon", "oteli", "diplom", "kompensaciya", "vpn", "ekonomika", "novosti", "upravlenie", "bilety", "yuristy", "transfer", "perevodchik", "simbye", "oteli", "amazon", "ekonomika", "novosti", "avtotur", "trainline", "yuristy", "falyas", "axa"]  # 01.01.2027 (решение Евгения): каналы 20 %, дальше поездки и VPN, партнёры, юристы, Amazon

def _th_is_text(c):
    m = [str(u).lower() for u in (c.get('mediaUrls') or [])]
    return not any(re.search(r'\.(mp4|mov|m4v|webm)(\?|$)|video', u) for u in m)

def _th_slovo(pat, low):
    # 22.12.2026: совпадение только с начала слова — «стоимость» больше не «мост» (отели), «расчёт» не «счёт» (банк), как в sait/_kg/ads.js
    for m in re.finditer(pat, low):
        i = m.start()
        if not i or not low[i:i + 1].isalnum() or not low[i - 1].isalnum():
            return True
    return False

# 01.01.2027 (решение Евгения): реклама ответом под текстами Threads, X и Bluesky. Из соцсетей зовём только в Telegram-каналы и на услуги.
# Порядок: тема поста → если эта услуга уже стояла под одним из 2 прошлых постов или темы нет, следующая по кругу. Каналов не больше 2 из 10.
_TH_VAR = {
 'novosti': ["📰 Что меняется в законах Испании, кого касается и с какой даты, каждый день пишу в Telegram",
             "📰 Если вы живёте в Испании и не хотите пропустить новый закон или забастовку, подпишитесь на мой Telegram-канал",
             "📰 Штрафы, документы и новые правила в Испании каждый день простыми словами в моём Telegram-канале"],
 'ekonomika': ["💶 Реальные цены в Испании, налоги и пенсии каждый день простыми словами в моём Telegram-канале",
               "💶 Если хотите понимать, что в Испании дорожает и что будет с налогами, подпишитесь на мой Telegram-канал",
               "💶 Про свет, бензин, ипотеку и зарплаты в Испании коротко пишу каждый день в Telegram, подписывайтесь"],
}
# Amazon под текстами — вещь по сезону, а не общая витрина (ключи есть в sait/functions/go/[key].js)
_AMAZON_SEZON = [((11, 12, 1, 2), 'osushitelamz', "🛒 Зимой в испанских квартирах бывает сыро и холодно. Осушители воздуха на Amazon, ссылка партнёрская"),
                 ((5, 6, 7, 8, 9), 'ventilyator', "🛒 Ночью жарко спать, а кондиционера нет? Тихие вентиляторы на Amazon, ссылка партнёрская"),
                 ((3, 4, 10), 'pauerbank', "🛒 Телефон садится в дороге или дома отключили свет? Пауэрбанки на Amazon, ссылка партнёрская")]
_BEZ_REKLAMY = re.compile(r'\b(умер(ла|ли)?|смерт\S*|скончал\S*|погиб\S*|жертв\S*|траур\S*|теракт\S*|убит\S*|убийств\S*|похорон\S*|соцслужб\S*|изъя\S* (дет|реб)\S*|войн\S*)\b', re.I)
_KANALY = ('novosti', 'ekonomika')

def _rekl_klyuch(text, ring, u):
    """Ключ рекламы под пост. u — учёт сети {'i': место в круге, 'posl': [9 последних]}; None — под этим постом рекламы нет.
    01.01.2027 (решение Евгения): Telegram-каналам 20 % — не больше 2 из каждых 10 комментариев, остальное услугам."""
    low = (text or '').lower()
    if _BEZ_REKLAMY.search(low):
        return None
    posl = u.setdefault('posl', [])
    nelzya = set(posl[-2:])
    if sum(k in _KANALY for k in posl[-9:]) >= 2:
        nelzya |= set(_KANALY)
    key = next((k for pat, k in _TH_TOPIC if k in ring and _th_slovo(pat, low[:400])), None)
    if key in nelzya:
        key = None                                  # услуга только что стояла или каналов уже 2 из 10 — следующая по кругу
    if not key and len(posl) >= 4 and not any(k in _KANALY for k in posl[-4:]):
        k = next((x for x in reversed(posl) if x in _KANALY), 'ekonomika')
        key = 'novosti' if k == 'ekonomika' else 'ekonomika'      # 4 комментария подряд без канала — ставим канал, по очереди
        if key not in ring or key in nelzya:
            key = None
    for _ in range(len(ring)):
        if key:
            break
        k = ring[u.get('i', 0) % len(ring)]; u['i'] = u.get('i', 0) + 1
        key = k if k not in nelzya else None
    u['posl'] = (posl + [key])[-9:]
    return key

def _rekl_tekst(key, src, u=None, now=None):
    if key == 'amazon':
        m = (now or datetime.datetime.now()).month
        _, k, lbl = next(x for x in _AMAZON_SEZON if m in x[0])
        return f"{lbl}: https://kalmykovgroup.com/go/{k}?src={src}"
    if key in _TH_VAR:
        n = (u or {}).get('v', 0)
        if u is not None:
            u['v'] = n + 1
        return f"{_TH_VAR[key][n % len(_TH_VAR[key])]}: https://kalmykovgroup.com/go/{key}?src={src}"
    url = _TH_URL[key] + src if key in _TH_URL else f'https://kalmykovgroup.com/go/{key}?src={src}'
    return f"{_TH_LBL[key]}: {url}"

# Сколько ответов с рекламой в день ставит робот. Threads: 3 на пробу 02.01.2027 (07.12 Blotato давал «Fatal»), вышли чисто — поднять до 99.
# X: 1, весной аккаунт блокировали, похоже, из-за ссылок; в день поста «один отель» (там своя ссылка) ноль. Bluesky: 2, в день отеля 1.
REKL_V_DEN = {'threads': 3, 'twitter': 1, 'bluesky': 2}
REKL_S = '2027-01-02'
REKL_SRC = {'threads': 'th', 'twitter': 'x', 'bluesky': 'bs'}
REKL_CHAS = {'twitter': (12,), 'bluesky': (9, 18)}        # с какого часа можно первую, вторую
def _rekl_otvet(s, p, text, now):
    """Ответ-реклама под текстовый пост или None. Учёт «_rekl» в _blotato.json."""
    den = f"{now:%Y-%m-%d}"
    if p not in REKL_V_DEN or den < REKL_S:
        return None
    u = s.setdefault('_rekl', {}).setdefault(p, {})
    if u.get('den') != den:
        u.update(den=den, n=0)
    lim = REKL_V_DEN[p] - (1 if p != 'threads' and _otel_den(den) else 0)
    if u['n'] >= lim or (p in REKL_CHAS and now.hour < REKL_CHAS[p][u['n']]):
        return None
    key = _rekl_klyuch(text, _TH_MONEY, u)
    if not key:
        return None
    u['n'] += 1
    return key, _rekl_tekst(key, REKL_SRC[p], u, now)

def _th_ad(text, money=False):
    """Старый путь (ролики), выключен вместе с TH_ADS_ON."""
    u = {}
    return _rekl_tekst(_rekl_klyuch(text, _TH_MONEY if money else _TH_RING, u) or 'novosti', 'th', u)

# 08.12.2026: ответ-реклама через Blotato выключен — с ним Threads отвечал «Fatal» (07.12: 4 ошибки, все у постов с рекламой, без рекламы — ни одной),
# робот перевыкладывал и мог задвоить. Рекламу под постами ставит задача «Threads: реклама под постами» через браузер. Включить — True
TH_ADS_ON = False

def _th_add(body):
    try:
        c = ((body or {}).get('post') or {}).get('content') or {}
        if c.get('platform') == 'threads' and not c.get('additionalPosts'):
            c['additionalPosts'] = [{'text': _th_ad(c.get('text', ''), _th_is_text(c)), 'mediaUrls': []}]
    except Exception as ex:
        log(f"Threads реклама-ответ: {str(ex)[:100]}")
    return body

def _req(method, path, body=None, key=None):
    if TH_ADS_ON and method == 'POST' and path == '/posts':
        body = _th_add(body)
    data = json.dumps(body).encode() if body is not None else None
    h = {'blotato-api-key': key}
    if data is not None:                       # 16.11.2026: DELETE с Content-Type и пустым телом Blotato отвечает 400
        h['Content-Type'] = 'application/json'
    r = urllib.request.Request(API + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            return json.loads(resp.read() or b'{}')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path}: {e.code} {e.read()[:300].decode('utf-8', 'replace')}")

BIG = 350 * 1024 * 1024   # 05.12.2026: Blotato (наш тариф) не берёт файлы больше 400 МБ — «File exceeds the maximum upload size»

def _shrink(path):
    """05.12.2026 (решение Евгения, ролик «Декабрь, на улице плюс 16» 458 МБ упал во всех 4 сетях):
    видео больше 350 МБ перед загрузкой пережимаем во временную копию (H.264 CRF 21, до 12 Мбит/с, AAC 192k).
    Исходник на Диске не трогаем. Не вышло или стало не меньше — отдаём исходник как есть."""
    try:
        if path.suffix.lower() != '.mp4' or path.stat().st_size <= BIG:
            return path
        ff = _ffmpeg()
        if not ff:
            log(f'ОШИБКА видео {path.name} {path.stat().st_size // 1048576} МБ — больше 400 МБ Blotato не возьмёт, а ffmpeg не найден')
            return path
        import tempfile
        out = type(path)(tempfile.gettempdir()) / f'blotato_small_{os.getpid()}_{abs(hash(str(path))) % 10**8}.mp4'
        subprocess.run([ff, '-v', 'error', '-y', '-i', str(path), '-map', '0:v:0', '-map', '0:a?', '-c:v', 'libx264',
                        '-preset', 'veryfast', '-crf', '21', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(out)], check=True, timeout=3600)
        if out.exists() and 1024 * 1024 < out.stat().st_size < path.stat().st_size:
            log(f'видео {path.name}: {path.stat().st_size // 1048576} МБ → {out.stat().st_size // 1048576} МБ (пережал перед Blotato)')
            return out
    except Exception as ex:
        log(f'ОШИБКА пережать {path.name}: {str(ex)[:200]}')
    return path

def _upload(path, key):
    path = _shrink(path)
    up = _req('POST', '/media/uploads', {'filename': 'video.mp4' if path.suffix.lower() == '.mp4' else 'cover.jpg'}, key)
    ctype = 'video/mp4' if path.suffix.lower() == '.mp4' else 'image/jpeg'
    r = urllib.request.Request(up['presignedUrl'], data=path.read_bytes(), method='PUT', headers={'Content-Type': ctype})
    with urllib.request.urlopen(r, timeout=1800) as resp:
        if resp.status >= 300:
            raise RuntimeError(f"загрузка {path.name}: {resp.status}")
    return up['publicUrl']

def _load(p, default):
    try: return json.loads(p.read_text(encoding='utf-8'))
    except Exception: return default

def _save(s):
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding='utf-8')

def _full(x):
    """16.11.2026: Blotato отказал, потому что очередь полна (200 постов на Starter, код 20010). Это не ошибка поста —
    сеть ставим позже, когда место освободится."""
    if isinstance(x, dict):
        x = (x.get('error') or '') if x.get('status') in ('ошибка', 'очередь полна') else ''
    x = str(x or '')
    return '20010' in x or 'maximum number of scheduled' in x

def _ig_tags(t, n=5):
    """27.11.2026: Instagram берёт не больше 5 хештегов (Blotato 422, код 30004). Лишние с конца убираем."""
    tags = re.findall(r'#\w+', t or '')
    if len(tags) <= n:
        return t
    keep = n
    def cut(m):
        nonlocal keep
        if keep > 0:
            keep -= 1; return m.group(0)
        return ''
    t = re.sub(r'#\w+', cut, t)
    return re.sub(r'[ \t]+\n', '\n', re.sub(r'[ \t]{2,}', ' ', t)).rstrip()

def _has(e, plat):
    """Сеть уже поставлена (или окончательно упала). Пост, не вставший из-за полной очереди, — не считается."""
    x = (e.get('posts') or {}).get(plat)
    return bool(x) and not _full(x)

def _side_limit():
    return (datetime.date.today() + datetime.timedelta(days=SIDE_AHEAD - 1)).isoformat()

def _full_log(s, what):
    """Про полную очередь — в журнал и Telegram не чаще раза в сутки."""
    today = datetime.date.today().isoformat()
    if s.get('_full_log') != today:
        s['_full_log'] = today
        log(f"ОШИБКА blotato: очередь Blotato полна (200 постов) — {what}. Поставлю сам, когда место освободится")
    else:
        print('blotato: очередь полна —', what)

def _accounts(key, s):
    if s.get('_accounts') and s['_accounts'].get('_v') == 5:
        return s['_accounts']
    items = _req('GET', '/users/me/accounts', key=key).get('items', [])
    acc = {a['platform']: a['id'] for a in items if a['platform'] in PLATFORMS}
    for a in items:                                  # X в Blotato может называться twitter или x
        if str(a.get('platform', '')).lower() in ('twitter', 'x'):
            acc['twitter'] = a['id']
        if str(a.get('platform', '')).lower() == 'linkedin':
            acc['linkedin'] = a['id']
        if str(a.get('platform', '')).lower() == 'bluesky':
            acc['bluesky'] = a['id']
    if 'youtube' in acc:
        acc['youtube'] = YT_SPAIN                     # два YouTube в Blotato — испанские ролики только на свой канал
    acc['_v'] = 5
    if 'youtube' in acc:
        pl = _req('GET', f"/users/me/accounts/{acc['youtube']}/subaccounts", key=key).get('items', [])
        acc['_playlists'] = {p['name']: p['id'] for p in pl}
    s['_accounts'] = acc
    return acc

def _playlists(folder, acc):
    """Плейлист по метке папки + второй по словам в имени, если тема другая (до 2, решение Евгения 25.10.2026).
    Без метки — по словам; по умолчанию «Жизнь в Испании»"""
    up, low = folder.upper().split(), folder.lower()
    keys = []
    for tags, k in LABELS:
        if any(t in up for t in tags):
            keys.append(k); break
    for words, k in WORDS:
        if any(w in low for w in words) and k not in keys:
            if keys == ['life']:
                keys = [k]          # ЖИЗНЬ + явная тема → тематический плейлист вместо общего
            else:
                keys.append(k)
            break
    if not keys:
        keys = ['life']
    return [PL[k] for k in keys[:2]]

def _yt_title(title):
    """Название YouTube + « #shorts», если влезает в 100 знаков (решение Евгения 22.10.2026)"""
    title = title.strip()[:100]
    if '#shorts' not in title.lower() and len(title) + 8 <= 100:
        title += ' #shorts'
    return title

def _ig_cover(name, cover_url, key):
    """22.12.2026: сетка Instagram срезает верх обложки. Рядом лежит «обложка инста.jpg» (надпись ниже) — в Instagram идёт она,
    в остальные сети обычная обложка.jpg. Нет файла или не загрузился — как раньше."""
    f = PUB / name / 'обложка инста.jpg'
    try:
        return _upload(f, key) if f.exists() else cover_url
    except Exception as ex:
        log(f"blotato {name}: обложка инста не загрузилась ({str(ex)[:100]}) — ставлю обычную")
        return cover_url

TT_ZHDEM_CH = 12                 # за сколько часов до выхода больше не ждём «тикток.json»

def _tt(name):
    """30.12.2026 (решение Евгения): «тикток.json» рядом с роликом пишет робот scripts/tiktok_kopiya. В нём пометки TikTok
    (brend — зовём на свой сайт, partner — услуга партнёра за комиссию, ii — нарисованная обложка), нужна ли своя копия
    «тикток.mp4» без запрещённой рекламы (юристы, ипотека, страховки, переводы) и можно ли ставить вообще. Нет файла — None."""
    try:
        z = json.loads((PUB / name / 'тикток.json').read_text(encoding='utf-8-sig'))
        if not isinstance(z, dict): return None
        if z.get('video') and not z.get('provereno') and not z.get('ne_stavit'):      # Евгений 30.12.2026 15:00: копии не на автомате, каждую сначала проверяет Claude
            z = dict(z, ne_stavit=True, zhdet=True, pochemu='копию для TikTok ещё не проверили')
        return z
    except Exception:
        return None

def _tt_zhdat(name, date, hhmm, now):
    """Ролик ещё не разобран для TikTok, а время есть — подождать: робот копий ходит раз в час."""
    z = _tt(name)
    if z is not None and not z.get('zhdet'):
        return False
    try:
        return datetime.datetime.fromisoformat(f'{date} {hhmm}') - now > datetime.timedelta(hours=TT_ZHDEM_CH)
    except ValueError:
        return False

def _target(platform, title, cover_url, acc, folder):
    if platform == 'youtube':
        t = {'targetType': 'youtube', 'title': _yt_title(title), 'privacyStatus': 'public',
             'shouldNotifySubscribers': True, 'isMadeForKids': False, 'containsSyntheticMedia': False,
             'playlistIds': _playlists(folder, acc)}
        if cover_url: t['thumbnailUrl'] = cover_url
        return t
    if platform == 'instagram':
        t = {'targetType': 'instagram', 'mediaType': 'reel', 'shareToFeed': True}
        if cover_url: t['coverImageUrl'] = cover_url
        return t
    if platform == 'tiktok':
        z = _tt(folder) or {}                      # не разобран — помечаем по полной: лишняя пометка безопаснее пропущенной
        return {'targetType': 'tiktok', 'privacyLevel': 'PUBLIC_TO_EVERYONE', 'disabledComments': False,
                'disabledDuet': False, 'disabledStitch': False, 'isBrandedContent': bool(z.get('partner', True)),
                'isYourBrand': bool(z.get('brend', True)), 'isAiGenerated': bool(z.get('ii', True)), 'isDraft': False, 'videoCoverTimestamp': 0}
    return {'targetType': 'threads', 'replyControl': 'everyone'}

def _ffmpeg():
    """ffmpeg: из PATH или из папки winget (Планировщик может не видеть новый PATH до перезагрузки)."""
    f = shutil.which('ffmpeg')
    if f:
        return f
    try:                                                         # 21.11.2026: облако (GitHub) — ffmpeg из imageio-ffmpeg
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    la = os.environ.get('LOCALAPPDATA', '')
    for pat in (os.path.join(la, 'Microsoft', 'WinGet', 'Links', 'ffmpeg.exe'),
                os.path.join(la, 'Microsoft', 'WinGet', 'Packages', '*FFmpeg*', '*', 'bin', 'ffmpeg.exe'),
                r'C:\ffmpeg\bin\ffmpeg.exe', r'C:\Program Files\ffmpeg\bin\ffmpeg.exe'):
        hit = glob.glob(pat)
        if hit:
            return hit[0]
    return None

def _tt_pauza(ff, video, cover, out, sek=0.3, flags=0):
    """30.12.2026 (решение Евгения 17:14): в TikTok обложка стоит 0,3 с в тишине, потом голос. Тогда в сетке профиля она не мигает
    и закреплять её руками не надо (у роликов с рекламной пометкой TikTok кнопку правки убрал), а первое слово не теряется при перелистывании.
    Речь не режется, конец не меняется. Возвращает 'готово' (файл в out) или 'уже стоит'. Не вышло — исключение.
    Эту функцию берут и scripts/obl_ocheredi/zam_fajl.py, scripts/tiktok_kopiya/zam_tt.py, pauza_ocheredi.py: имя и порядок параметров не менять."""
    run = lambda *a: subprocess.run([ff, '-hide_banner', *a], capture_output=True, timeout=1800, creationflags=flags)
    t = lambda b: (b or b'').decode('utf-8', 'replace')
    inf = t(run('-i', str(video)).stderr)
    m = re.search(r'Video: .*?(\d{3,5})x(\d{3,5}).*?([\d.]+) fps', inf)
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', inf)
    if not m or not d or 'Audio:' not in inf:
        raise RuntimeError('не прочитал ролик')
    w, h, f = int(m.group(1)), int(m.group(2)), round(float(m.group(3)))
    dlina = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3))
    nado = round(sek * f)
    r = run('-i', str(video), '-loop', '1', '-framerate', str(f), '-i', str(cover), '-filter_complex',
            f'[0:v]fps={f},trim=end_frame={nado},scale=270:480,setsar=1,format=yuv420p,setpts=N/{f}/TB[a];'
            f'[1:v]trim=end_frame={nado},scale=270:480,setsar=1,format=yuv420p,setpts=N/{f}/TB[b];[a][b]ssim=stats_file=-', '-f', 'null', '-')
    vsh = 0                                                     # сколько первых кадров уже обложка
    for x in re.findall(r'All:([\d.]+)', t(r.stdout)):
        if float(x) < 0.9: break
        vsh += 1
    if vsh >= nado - 1:
        return 'уже стоит'
    x = t(run('-i', str(video), '-t', '2', '-af', 'silencedetect=n=-38dB:d=0.03', '-vn', '-f', 'null', '-').stderr)
    g = re.search(r'silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)', x)
    tish = float(g.group(2)) if g and float(g.group(1)) < 0.02 else 0.0
    n = max(nado - int(tish * f), nado - vsh)
    if vsh:
        ob = f'[0:v]fps={f},setsar=1,format=yuv420p,split=2[p][q];[q]trim=end_frame=1,loop={n - 1}:1:0,setpts=N/{f}/TB[s];[p]setpts=PTS-STARTPTS[v];'
        vhod = ['-i', str(video)]
    else:
        ob = (f'[0:v]fps={f},setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v];[1:v]scale={w}:{h}:out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,'
              f'trim=end_frame={n},setpts=N/{f}/TB[s];')
        vhod = ['-i', str(video), '-loop', '1', '-framerate', str(f), '-i', str(cover)]
    r = run('-v', 'error', '-y', *vhod, '-filter_complex', ob + f'[s][v]concat=n=2:v=1:a=0[o];[0:a]adelay={round(n / f * 1000)}:all=1[u]',
            '-map', '[o]', '-map', '[u]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '14000k', '-bufsize', '28000k',
            '-x264-params', 'aq-mode=3', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', str(out))
    if r.returncode != 0 or not os.path.exists(out):
        raise RuntimeError(t(r.stderr)[-200:])
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', t(run('-i', str(out)).stderr))
    stalo = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3)) if d else 0
    if abs(stalo - dlina - n / f) > 0.15:                        # ролик обрезался или растянулся — такой не отдаём
        raise RuntimeError(f'длина {stalo:.2f} вместо {dlina + n / f:.2f}')
    return 'готово'

def _tiktok_video(video, cover):
    """Копия ролика для TikTok: обложка первые 0,3 с (_tt_pauza). Уже стоит или не вышло — None (уйдёт обычное видео)."""
    ff = _ffmpeg()
    if not ff:
        today = datetime.date.today().isoformat()
        flag = QUEUE / '_нет_ffmpeg.txt'
        if not flag.exists() or flag.read_text(encoding='utf-8').strip() != today:
            flag.write_text(today, encoding='utf-8')
            log("BLOTATO TikTok: ffmpeg не найден — ролики уходят без вшитой обложки")
        return None
    if not cover.exists():
        return None
    out = os.path.join(tempfile.gettempdir(), 'blotato_tiktok.mp4')
    try:
        if _tt_pauza(ff, video, cover, out, flags=0x08000000 if os.name == 'nt' else 0) != 'готово':   # 0x08000000 — без чёрного окна
            return None
        from pathlib import Path
        return Path(out)
    except Exception as ex:
        log(f"BLOTATO TikTok: паузу с обложкой поставить не вышло ({str(ex)[:150]}) — уходит обычное видео")
        return None

def _bs_video(nm):
    """19.11.2026: видео для Bluesky. Bluesky не берёт файлы тяжелее 100 МБ («Failed to upload video to Bluesky: Bad Request»,
    так упал «90 АВТО Цвет парковки», 358 МБ). Тяжелее BS_MAX_MB — облегчённая копия ffmpeg под ~90 МБ, только для Bluesky.
    Возвращает путь к копии или None (копия не нужна или не вышла)."""
    src = None
    for d in [PUB / nm] + sorted(DONE_DIR.glob('*/' + re.sub(r'^\d+\s+', '', nm)), reverse=True):
        if d.exists():
            src = next((f for f in d.glob('*.mp4') if f.name.startswith('!!!')), None)
            if src:
                break
    if not src or src.stat().st_size <= BS_MAX_MB * 1024 * 1024:
        return None
    ff = _ffmpeg()
    dur = _duration(src)
    if not ff or not dur:
        log(f"BLOTATO Bluesky — {nm}: видео {src.stat().st_size // 1048576} МБ, облегчить нечем (ffmpeg или длина) — уходит как есть")
        return None
    kbps = max(800, min(6000, int(88 * 8 * 1024 / dur) - 160))      # ~88 МБ на весь ролик, звук 128k
    out = os.path.join(tempfile.gettempdir(), 'blotato_bluesky.mp4')
    flags = 0x08000000 if os.name == 'nt' else 0
    cmd = [ff, '-v', 'error', '-y', '-i', str(src), '-vf', "scale='min(1080,iw)':-2", '-c:v', 'libx264', '-preset', 'veryfast',
           '-b:v', f'{kbps}k', '-maxrate', f'{int(kbps * 1.3)}k', '-bufsize', f'{kbps * 2}k', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out]
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=1800, creationflags=flags)
        if r.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) < 100000:
            log(f"BLOTATO Bluesky — {nm}: облегчить не вышло ({(r.stderr or b'').decode('utf-8', 'replace')[-200:]})")
            return None
        from pathlib import Path
        log(f"BLOTATO Bluesky — {nm}: {src.stat().st_size // 1048576} МБ → {os.path.getsize(out) // 1048576} МБ (копия для Bluesky)")
        return Path(out)
    except Exception as ex:
        log(f"BLOTATO Bluesky — {nm}: облегчить не вышло ({str(ex)[:150]})")
        return None

def _x_video(nm):
    """21.11.2026 (слово Евгения): X берёт видео до 2:20, ровно 2:20 может не пройти. Ролик длиннее 2:19 (до 3:00) —
    копия, обрезанная до 2:19 (без перекодирования), только для X. Возвращает путь к копии или None (не нужна или не вышла)."""
    src = None
    for d in [PUB / nm] + sorted(DONE_DIR.glob('*/' + re.sub(r'^\d+\s+', '', nm)), reverse=True):
        if d.exists():
            src = next((f for f in d.glob('*.mp4') if f.name.startswith('!!!')), None)
            if src:
                break
    dur = _duration(src) if src else None
    if not dur or dur <= X_SAFE_SEC:
        return None
    ff = _ffmpeg()
    if not ff:
        log(f"BLOTATO X — {nm}: видео {int(dur)} с, обрезать нечем (нет ffmpeg) — уходит как есть")
        return None
    out = os.path.join(tempfile.gettempdir(), 'blotato_x.mp4')
    flags = 0x08000000 if os.name == 'nt' else 0
    try:
        r = subprocess.run([ff, '-v', 'error', '-y', '-i', str(src), '-t', str(X_SAFE_SEC), '-c', 'copy',
                            '-movflags', '+faststart', out], capture_output=True, timeout=600, creationflags=flags)
        if r.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) < 100000:
            log(f"BLOTATO X — {nm}: обрезать не вышло ({(r.stderr or b'').decode('utf-8', 'replace')[-200:]})")
            return None
        from pathlib import Path
        log(f"BLOTATO X — {nm}: {int(dur)} с → {X_SAFE_SEC} с (копия для X)")
        return Path(out)
    except Exception as ex:
        log(f"BLOTATO X — {nm}: обрезать не вышло ({str(ex)[:150]})")
        return None

BS_RETRY = QUEUE / '_bluesky_повтор.txt'        # 19.11.2026: папки (по одной в строке), которые заново поставить в Bluesky

def bs_retry(key, s):
    """Разовая перевыкладка в Bluesky упавших роликов из файла _bluesky_повтор.txt (только компьютер, облако это не вызывает).
    Тяжёлое видео — облегчённой копией (_bs_video). Обработанные строки убираются, пустой файл удаляется."""
    if not BS_RETRY.exists():
        return
    names = [l.strip() for l in BS_RETRY.read_text(encoding='utf-8-sig').splitlines() if l.strip()]
    acc = s.get('_accounts') or _accounts(key, s)
    left = []
    for nm in names:
        e = s.get(nm)
        x = (e or {}).get('posts', {}).get('bluesky') or {}
        if not e or not e.get('video') or 'bluesky' not in acc:
            log(f"BLOTATO Bluesky повтор — {nm}: нет в учёте, пропускаю"); continue
        if x.get('status') in ('запланирован', 'вышел'):
            continue
        d = PUB / nm
        if not d.exists():
            d = next(iter(sorted(DONE_DIR.glob('*/' + re.sub(r'^\d+\s+', '', nm)), reverse=True)), d)
        try:
            if not e.get('video_bs'):
                bsv = _bs_video(nm)
                if bsv:
                    e['video_bs'] = _upload(bsv, key); _save(s)
            at = datetime.datetime.now() + datetime.timedelta(minutes=random.randint(20, 30))
            body = {'post': {'accountId': acc['bluesky'],
                             'content': {'text': _x_text(read_pack(d), nm, BS_MAX_TEXT),
                                         'mediaUrls': [e.get('video_bs') or e['video']], 'platform': 'bluesky'},
                             'target': {'targetType': 'bluesky'}},
                    'scheduledTime': at.astimezone().isoformat(timespec='seconds')}
            r = _req('POST', '/posts', body, key)
            e['posts']['bluesky'] = {'id': r.get('postSubmissionId'), 'status': 'запланирован', 'повтор': at.isoformat(timespec='minutes')}
            _save(s)
            log(f"BLOTATO Bluesky повтор {at:%Y-%m-%d %H:%M} — {nm}")
        except Exception as ex:
            if _full(ex):
                left.append(nm)
            log(f"ОШИБКА blotato Bluesky повтор — {nm}: {str(ex)[:200]}")
    if left:
        BS_RETRY.write_text('\n'.join(left), encoding='utf-8')
    else:
        BS_RETRY.unlink(missing_ok=True)

SIDE_RETRY = QUEUE / '_соцсети_повтор.txt'     # 23.11.2026: разовая выкладка уже вышедшего ролика в X / Bluesky / LinkedIn
# строка: «сеть | папка | ГГГГ-ММ-ДД ЧЧ:ММ» (сеть: x, bluesky, linkedin; время необязательно — иначе через 20–30 мин)

def side_retry(key, s):
    """Разовая выкладка в X, Bluesky, LinkedIn по файлу _соцсети_повтор.txt (только компьютер). X — копия до 2:19,
    Bluesky — облегчённая копия до 100 МБ, LinkedIn — исходное видео, текст упаковки без ссылок. Выполненные строки убираются."""
    if not SIDE_RETRY.exists():
        return
    lines = [l.strip() for l in SIDE_RETRY.read_text(encoding='utf-8-sig').splitlines() if l.strip()]
    acc = s.get('_accounts') or _accounts(key, s)
    left = []
    for line in lines:
        parts = [x.strip() for x in line.split('|')]
        if len(parts) < 2:
            log(f"BLOTATO повтор соцсетей — непонятная строка: {line[:80]}"); continue
        plat = _plat(parts[0])
        nm = parts[1]
        e = s.get(nm)
        if plat not in ('twitter', 'bluesky', 'linkedin') or plat not in acc or not e or not e.get('video'):
            log(f"BLOTATO повтор соцсетей — {line[:80]}: нет сети или ролика в учёте, пропускаю"); continue
        x = (e.get('posts') or {}).get(plat) or {}
        if x.get('status') in ('запланирован', 'вышел'):
            continue
        d = PUB / nm
        if not d.exists():
            d = next(iter(sorted(DONE_DIR.glob('*/' + re.sub(r'^\d+\s+', '', nm)), reverse=True)), d)
        try:
            at = None
            if len(parts) > 2 and parts[2]:
                at = datetime.datetime.fromisoformat(parts[2])
            if not at or at < datetime.datetime.now() + datetime.timedelta(minutes=10):
                at = datetime.datetime.now() + datetime.timedelta(minutes=random.randint(20, 30))
            pack = read_pack(d)
            vurl = e['video']
            if plat == 'twitter':
                if not e.get('video_x'):
                    xv = _x_video(nm)
                    if xv:
                        e['video_x'] = _upload(xv, key); _save(s)
                vurl = e.get('video_x') or vurl
                text = _x_text(pack, nm, X_MAX_TEXT)
            elif plat == 'bluesky':
                if not e.get('video_bs'):
                    bsv = _bs_video(nm)
                    if bsv:
                        e['video_bs'] = _upload(bsv, key); _save(s)
                vurl = e.get('video_bs') or vurl
                text = _x_text(pack, nm, BS_MAX_TEXT)
            else:
                text = _no_links(pack) or re.sub(r'^\d+\s+', '', nm)
                if len(text) > LI_MAX_TEXT:
                    text = text[:LI_MAX_TEXT - 1].rsplit(' ', 1)[0] + '…'
            body = {'post': {'accountId': acc[plat], 'content': {'text': text, 'mediaUrls': [vurl], 'platform': plat},
                             'target': {'targetType': plat}},
                    'scheduledTime': at.astimezone().isoformat(timespec='seconds')}
            r = _req('POST', '/posts', body, key)
            e.setdefault('posts', {})[plat] = {'id': r.get('postSubmissionId'), 'status': 'запланирован', 'повтор': at.isoformat(timespec='minutes')}
            _save(s)
            log(f"BLOTATO повтор {plat} {at:%Y-%m-%d %H:%M} — {nm}")
        except Exception as ex:
            left.append(line)
            log(f"ОШИБКА blotato повтор {plat} — {nm}: {str(ex)[:200]}")
        time.sleep(2)
    if left:
        SIDE_RETRY.write_text('\n'.join(left), encoding='utf-8')
    else:
        SIDE_RETRY.unlink(missing_ok=True)

def _when(fb_date, fb_time, now, name=None):
    # 07.11.2026 (решение Евгения): не ровно через 10 мин после FB, а через 5–40 мин — у каждого ролика своё
    delay = random.Random(f"blotato-{name}").randint(5, 40) if name and fb_date >= '2026-11-08' else DELAY_MIN
    at = datetime.datetime.fromisoformat(f"{fb_date} {fb_time}") + datetime.timedelta(minutes=delay)
    if at < now + datetime.timedelta(minutes=15):
        at = now + datetime.timedelta(minutes=random.randint(20, 30))
    return at

def _orphans(key, at, title, plats):
    """14.11.2026 (дубль «72 Мадрид зимой» на YouTube): прошлая постановка могла зависнуть ПОСЛЕ того, как Blotato
    уже создал пост, — id не записался, запись «загрузка» убрали, робот поставил заново, и вышло два ролика.
    Перед постановкой ищем в расписании Blotato посты этой же сети с тем же названием (±2 суток)
    или с пустым текстом ровно на это время (±5 мин). Возвращаем [(сеть, id расписания)]."""
    items, cursor = [], None
    for _ in range(20):
        r = _req('GET', '/schedules?limit=50' + (f'&cursor={cursor}' if cursor else ''), key=key)
        items += r.get('items', [])
        cursor = r.get('cursor')
        if not cursor:
            break
    def _first(t):
        t = re.sub(r'[#⠀]', '', (t or '')).strip()
        return t.splitlines()[0].strip()[:30].lower() if t else ''
    head = _first(title)
    found = []
    for it in items:
        d = it.get('draft') or {}
        c = d.get('content') or {}
        plat = _plat((d.get('target') or {}).get('targetType') or c.get('platform'))
        if plat not in plats:
            continue
        try:
            w = datetime.datetime.fromisoformat(str(it.get('scheduledAt') or it.get('scheduledTime')).replace('Z', '+00:00'))
            w = w.astimezone().replace(tzinfo=None)
        except Exception:
            w = None
        txt = c.get('text') or ''
        ytt = (d.get('target') or {}).get('title') or ''
        same = bool(head) and len(head) >= 12 and (_first(txt) == head or _first(ytt) == head) and \
               (w is None or abs(w - at) <= datetime.timedelta(days=2))
        if not same and w and not txt.strip() and abs(w - at) <= datetime.timedelta(minutes=5):
            same = True
        if same:
            found.append((plat, it.get('id')))
    return found

def schedule(key, s):
    fb = _load(FBPLAN, {})
    now = datetime.datetime.now()
    today = now.date().isoformat()
    for name, v in sorted(fb.items(), key=lambda kv: (kv[1].get('date', ''), kv[1].get('time', ''))):
        if v.get('platform', 'fb') != 'fb' or v.get('date', '') < today or name in s:
            continue
        folder = PUB / name
        video = next((f for f in folder.glob('*.mp4') if f.name.startswith('!!!')), None) if folder.exists() else None
        if not video:
            continue
        if not pack_guard(folder):                 # 10.11.2026: без нормальной упаковки в Blotato не ставим
            continue
        if _tt_zhdat(name, v['date'], v['time'], now):
            print('жду разбор для TikTok:', name); continue
        acc = _accounts(key, s)
        e = s[name] = {'fb': f"{v['date']} {v['time']}", 'status': 'загрузка', 'posts': {}}
        _save(s)                                   # отметка до загрузки — второй запуск не задвоит
        text = read_pack(folder)
        title = text.splitlines()[0].strip() if text else re.sub(r'^\d+\s+', '', name)
        vurl = _upload(video, key)
        cover = folder / 'обложка.jpg'
        curl = _upload(cover, key) if cover.exists() else None
        at = _when(v['date'], v['time'], datetime.datetime.now(), name)
        e['at'] = f"{at:%Y-%m-%d %H:%M}"
        e['video'] = vurl
        if curl:
            e['cover'] = curl
        _save(s)
        try:                                       # 14.11.2026: защита от дублей после зависшей постановки
            for plat, sid in _orphans(key, at, title, [p for p in PLATFORMS if p in acc]):
                try:
                    _req('DELETE', f"/schedules/{sid}", key=key)
                    log(f"BLOTATO ДУБЛЬ: в расписании уже был пост {plat} (id {sid}) — {name}, удалил перед новой постановкой")
                except Exception as ex:
                    log(f"ОШИБКА blotato дубль {plat} — {name}: не удалился старый пост {sid} ({str(ex)[:150]}) — не ставлю, чтобы не задвоить")
                    e['posts'][plat] = {'status': 'ошибка', 'error': f'старый пост {sid} не удалился'}
        except Exception as ex:
            log(f"blotato проверка дублей — {name}: {str(ex)[:150]}")
        tturl = vurl
        ttz = _tt(name) or {}
        ttsvoya = folder / 'тикток.mp4' if ttz.get('video') else None
        if ttsvoya and not ttsvoya.exists():       # копия обещана, а файла нет: обычный ролик с запрещённой рекламой в TikTok не отправляем
            ttz = dict(ttz, ne_stavit=True, pochemu='нет файла тикток.mp4'); ttsvoya = None
        if 'tiktok' in acc and not ttz.get('ne_stavit'):
            ttv = _tiktok_video(ttsvoya or video, cover)
            if ttsvoya and not ttv:
                ttv = Path(tempfile.gettempdir()) / 'blotato_tiktok_kopiya.mp4'; shutil.copyfile(ttsvoya, ttv)
            if ttv:
                try:
                    tturl = e['video_tt'] = _upload(ttv, key)
                except Exception as ex:
                    if ttsvoya: ttz = dict(ttz, ne_stavit=True, pochemu='копия не загрузилась')
                    log(f"BLOTATO TikTok: копия не загрузилась ({str(ex)[:150]}) — {'в TikTok не ставлю' if ttsvoya else 'уходит обычное видео'}")
                try: ttv.unlink()
                except Exception: pass
        for p in PLATFORMS:
            if p not in acc:
                e['posts'][p] = {'status': 'нет аккаунта'}; continue
            if (e['posts'].get(p) or {}).get('status') == 'ошибка':
                continue
            if p == 'tiktok' and ttz.get('ne_stavit'):               # «вышел» — чтобы папка ушла в «Опубликованные»
                e['posts'][p] = {'status': 'вышел', 'propusk': 'TikTok: ' + ttz.get('pochemu', '')}
                log(f"ПРОПУСК: ролик не ставлю в TikTok, в остальные сети он идёт. {name}: {ttz.get('pochemu', '')}")
                continue
            if p in TEKST_SETI and v['date'] >= TEKST_S:             # «вышел» — чтобы папка ушла в «Опубликованные»
                e['posts'][p] = {'status': 'вышел', 'propusk': 'вместо ролика выжимка текстом'}
                continue
            if p == 'threads' and _otel_vmesto(name, v['date'], s, fb):   # «вышел» — чтобы папка ушла в «Опубликованные»
                e['posts'][p] = {'status': 'вышел', 'propusk': 'вместо него пост про отель'}
                log(f"BLOTATO threads — {name}: не ставлю, вместо него сегодня пост про отель")
                continue
            ptext = read_pack(folder, raw=True) if p == 'youtube' else text   # YouTube — упаковка как есть, со строкой про полное видео (решение 25.10.2026)
            if p == 'instagram':
                ptext = _ig_tags(ptext)
            if p == 'threads':
                ptext = _threads_clean(ptext)
            if p == 'threads':                                 # у Threads лимит 500 знаков
                ptext = _threads_fit(ptext)
            if caption_problems(ptext):                # 18.11.2026: служебные строки в подписи — не ставим
                log(f"ОШИБКА в подписи {p} служебные строки ({' | '.join(caption_problems(ptext))}) — {name}, не ставлю")
                e['posts'][p] = {'status': 'ошибка', 'error': 'служебные строки в подписи'}
                continue
            body = {'post': {'accountId': acc[p],
                             'content': {'text': ptext, 'mediaUrls': [tturl if p == 'tiktok' else vurl], 'platform': p},
                             'target': _target(p, title, _ig_cover(name, curl, key) if p == 'instagram' else curl, acc, name)},
                    'scheduledTime': at.astimezone().isoformat(timespec='seconds')}
            try:
                r = _req('POST', '/posts', body, key)
                e['posts'][p] = {'id': r.get('postSubmissionId'), 'status': 'запланирован'}
            except Exception as ex:
                if _full(ex):                          # 16.11.2026: очередь полна — поставит _retry_full позже
                    e['posts'][p] = {'status': 'очередь полна', 'error': str(ex)[:300]}
                    log(f"BLOTATO очередь полна — {name} {p}: поставлю позже")
                else:
                    e['posts'][p] = {'status': 'ошибка', 'error': str(ex)[:300]}
                    log(f"ОШИБКА blotato {p} — {name}: {str(ex)[:200]}")
            _save(s)
            time.sleep(2)
        e['status'] = 'запланирован'
        _save(s)
        ok = [p for p, x in e['posts'].items() if x['status'] == 'запланирован']
        log(f"BLOTATO {e['at']} — {name}: {', '.join(ok) or 'ничего'}")

def _duration(path):
    """Длина mp4 в секундах из заголовка (mvhd), без ffmpeg. Не смог прочитать — None."""
    try:
        size = os.path.getsize(path)
        with open(path, 'rb') as f:
            pos = 0
            while pos + 8 <= size:
                f.seek(pos)
                sz, typ = struct.unpack('>I4s', f.read(8))
                hdr = 8
                if sz == 1:
                    sz = struct.unpack('>Q', f.read(8))[0]; hdr = 16
                elif sz == 0:
                    sz = size - pos
                if sz < hdr:
                    return None
                if typ == b'moov':
                    data = f.read(min(sz - hdr, 64 * 1024 * 1024))
                    i = data.find(b'mvhd')
                    if i < 0:
                        return None
                    v = data[i + 4]
                    if v == 1:
                        ts, dur = struct.unpack('>IQ', data[i + 24:i + 36])
                    else:
                        ts, dur = struct.unpack('>II', data[i + 16:i + 24])
                    return dur / ts if ts else None
                pos += sz
    except Exception:
        return None
    return None

# 01.01.2027 (решение Евгения): в Threads, X и Bluesky роликов больше нет, вместо каждого идёт выжимка текстом
# (пишет tools/vyzhimka.py на GitHub, отправляет schedule_text). Видео там почти не смотрели: от 1000 просмотров 2 из 358, в X медиана 3.
TEKST_S = '2027-01-02'
TEKST_SETI = ('threads', 'twitter', 'bluesky')
def _bez_rolikov(s):
    """Ролики, которые уже стояли в эти сети до решения: помечаю закрытыми, чтобы их не ждали и не ставили заново."""
    for n, e in s.items():
        if n.startswith('_') or not isinstance(e, dict):
            continue
        if ((e.get('posts') or {}).get('linkedin') or {}).get('status') in ('запланирован', 'очередь полна') and str(e.get('at', ''))[:16] >= LI_STOP:
            e['posts']['linkedin'] = {'status': 'вышел', 'propusk': 'LinkedIn отключён от Blotato'}
        if str(e.get('fb', ''))[:10] < TEKST_S:
            continue
        for p in TEKST_SETI:
            x = (e.get('posts') or {}).get(p)
            if x and not x.get('propusk') and x.get('status') not in ('вышел', 'вышел?'):
                e['posts'][p] = {'status': 'вышел', 'propusk': 'вместо ролика выжимка текстом'}

# 29.12.2026 (решение Евгения): вторник и пятница — пост «один отель, две цены» (ставит otel.yml) ВМЕСТО одного видео
OTEL_START = '2027-01-01'
OTEL_HIT = re.compile(r'внж|гражданств|прописк|налог|залог|пенси|защит|хит', re.I)   # сильные темы не пропускаем
def _otel_den(date):
    return date >= OTEL_START and datetime.date.fromisoformat(date).weekday() in (1, 4)

# 01.01.2027: ролики со сравнением цен — наша прямая реклама (решение Евгения 31.12.2026), их тоже не пропускаем
OTEL_REKLAMA = re.compile(r'booking|expedia|airbnb|букинг|отел|авиабилет', re.I)
def _otel_kandidaty(name, date, s, fb):
    """Ролики дня, которые ещё можно пропустить: [(папка, подпись)] по времени выхода."""
    out = []
    for n, v in sorted((fb or {}).items(), key=lambda kv: kv[1].get('time', '')):
        if v.get('platform', 'fb') != 'fb' or v.get('date') != date or OTEL_HIT.search(n) or OTEL_REKLAMA.search(n) or (n != name and n in s):
            continue
        if n != name and not any(f.name.startswith('!!!') for f in (PUB / n).glob('*.mp4')):
            continue                                   # без видео он никуда не встанет, место отелю не освободит
        out.append((n, read_pack(PUB / n)))
    return out

def _otel_vmesto(name, date, s, fb=None):
    """Threads: в день отеля один ролик без сильной темы не ставим, с 01.01.2027 самый слабый по теме. True — пропустить этот."""
    if not _otel_den(date) or OTEL_HIT.search(name) or OTEL_REKLAMA.search(name):
        return False
    if any(isinstance(v, dict) and str(v.get('fb', ''))[:10] == date and (v.get('posts') or {}).get('threads', {}).get('propusk') for v in s.values()):
        return False
    if not fb:
        return True
    try:
        import threads_temy
        kto, t = threads_temy.slabyj(_otel_kandidaty(name, date, s, fb), _load(HERE / 'threads_temy.json', {}))
    except Exception as ex:                            # модуль не доехал или сломан — старое правило, публикацию не держим
        log(f"blotato: слабую тему для Threads не посчитал ({str(ex)[:100]}), беру первый ролик дня")
        return True
    if kto == name and t:
        log(f"BLOTATO threads — {name}: самая слабая тема дня, {t}")
    return kto == name

def _x_per_day(date, start=None, plan=None):
    start, plan = start or X_START, plan or X_PLAN
    if date < start or date >= TEKST_S:               # 01.01.2027: в X и Bluesky теперь тексты
        return 0
    for until, n in plan:
        if date <= until:
            return n - 1 if n > 1 and _otel_den(date) else n
    return 0

def _x_text(pack, folder, limit=None):
    """Первая строка упаковки + 1–2 хэштега, без ссылок, до 280 знаков (Bluesky — 300)."""
    limit = limit or X_MAX_TEXT
    lines = [l.strip() for l in (pack or '').splitlines() if l.strip()]
    title = lines[0] if lines else re.sub(r'^\d+\s+', '', folder)
    title = re.sub(r'https?://\S+|www\.\S+|t\.me/\S+', '', title)
    title = re.sub(r'#\w+', '', title).strip()
    tags = [t for t in re.findall(r'#\w+', pack or '') if t.lower() != '#shorts']
    seen = []
    for t in tags:
        if t.lower() not in [x.lower() for x in seen]:
            seen.append(t)
    tail = ' '.join(seen[:2])
    room = limit - (len(tail) + 2 if tail else 0)
    if len(title) > room:
        title = title[:room - 1].rsplit(' ', 1)[0] + '…'
    return f"{title}\n\n{tail}" if tail else title

def schedule_x(key, s):
    _ramp(key, s, 'twitter', '_x', 'X', X_START, X_PLAN, X_MAX_SEC, X_MAX_TEXT)

def schedule_bs(key, s):
    _ramp(key, s, 'bluesky', '_bs', 'Bluesky', BS_START, BS_PLAN, BS_MAX_SEC, BS_MAX_TEXT)

def _ramp(key, s, plat, skey, label, start, plan, max_sec, max_text):
    """Каждый день выбирает ролики для X/Bluesky: сначала вечерний, потом обеденный, потом утренний; только короткие."""
    fb = _load(FBPLAN, {})
    acc = s.get('_accounts') or {}
    if plat not in acc:
        if any(v.get('date', '') >= start for v in fb.values()):
            acc = _accounts(key, s)
        if plat not in acc:
            return
    now = datetime.datetime.now()
    xs = s.setdefault(skey, {})
    days = {}
    for name, v in fb.items():
        if v.get('platform', 'fb') == 'fb' and v.get('date'):
            days.setdefault(v['date'], []).append((v.get('time', ''), name))
    for date, items in sorted(days.items()):
        n = _x_per_day(date, start, plan)
        if not n or date < now.date().isoformat() or date > _side_limit():
            continue
        if date in xs:                                 # день уже разобран: дотянуть то, что не встало из-за полной очереди
            if any(isinstance(s.get(nm), dict) and not _has(s[nm], plat) and not s[nm].get('moved') for nm in xs[date]):
                _side_post(key, s, plat, label, xs[date], acc, max_text)
            continue
        items.sort()
        first = datetime.datetime.fromisoformat(f"{date} {items[0][0]}")
        # решаем, когда день уже разложен (3 ролика) или до первого ролика меньше 3 часов
        if len(items) < 4 and now < first - datetime.timedelta(hours=3):   # 4 ролика в день с 27.10.2026
            continue
        entries = [(t, nm) for t, nm in items if s.get(nm, {}).get('at') and s[nm].get('video')]
        if not entries or (len(entries) < len(items) and now < first - datetime.timedelta(hours=3)):
            continue                                   # кто-то ещё не загружен в Blotato — ждём
        picked, skipped = [], []
        for t, nm in reversed(entries):                # вечер → обед → утро
            if len(picked) >= n:
                break
            video = next((f for f in (PUB / nm).glob('*.mp4') if f.name.startswith('!!!')), None) \
                if (PUB / nm).exists() else None
            d = _duration(video) if video else None
            lim = X_TRIM_MAX if plat == 'twitter' else max_sec   # 21.11.2026: X — до 3:00, лишнее обрежет _x_video
            if d is None or d > lim:
                skipped.append(f"{nm} ({'?' if d is None else int(d)} с)")
                continue
            picked.append(nm)
        xs[date] = picked
        _save(s)
        if skipped:
            lim = X_TRIM_MAX if plat == 'twitter' else max_sec
            log(f"{label} {date}: пропущены (длиннее {lim // 60}:{lim % 60:02d} или не прочитал длину): {', '.join(skipped)}")
        if not picked:
            log(f"{label} {date}: подходящих роликов нет, в {label} сегодня ничего")
            continue
        _side_post(key, s, plat, label, picked, acc, max_text)

def _side_post(key, s, plat, label, picked, acc, max_text):
    for nm in picked:
        e = s.get(nm)
        if not e or not e.get('video') or not e.get('at') or e.get('moved') or _has(e, plat):
            continue
        at = datetime.datetime.fromisoformat(e['at'])
        if at < datetime.datetime.now() + datetime.timedelta(minutes=10):
            at = datetime.datetime.now() + datetime.timedelta(minutes=random.randint(20, 30))
        text = _x_text(read_pack(PUB / nm), nm, max_text)
        vurl = e['video']
        if plat == 'bluesky':                          # 19.11.2026: Bluesky — не больше 100 МБ
            if not e.get('video_bs'):
                try:
                    bsv = _bs_video(nm)
                    if bsv:
                        e['video_bs'] = _upload(bsv, key); _save(s)
                except Exception as ex:
                    log(f"BLOTATO Bluesky — {nm}: копию загрузить не вышло ({str(ex)[:150]})")
            vurl = e.get('video_bs') or vurl
        if plat == 'twitter':                          # 21.11.2026: X — длиннее 2:19 режем до 2:19
            if not e.get('video_x'):
                try:
                    xv = _x_video(nm)
                    if xv:
                        e['video_x'] = _upload(xv, key); _save(s)
                except Exception as ex:
                    log(f"BLOTATO X — {nm}: копию загрузить не вышло ({str(ex)[:150]})")
            vurl = e.get('video_x') or vurl
        body = {'post': {'accountId': acc[plat],
                         'content': {'text': text, 'mediaUrls': [vurl], 'platform': plat},
                         'target': {'targetType': plat}},
                'scheduledTime': at.astimezone().isoformat(timespec='seconds')}
        try:
            r = _req('POST', '/posts', body, key)
            e['posts'][plat] = {'id': r.get('postSubmissionId'), 'status': 'запланирован'}
            if e.get('status') == 'проверено':
                e['status'] = 'запланирован'
            log(f"BLOTATO {label} {at:%Y-%m-%d %H:%M} — {nm}")
        except Exception as ex:
            if _full(ex):
                e['posts'][plat] = {'status': 'очередь полна', 'error': str(ex)[:300]}
                _full_log(s, f"{label} {nm}"); _save(s); return
            e['posts'][plat] = {'status': 'ошибка', 'error': str(ex)[:300]}
            log(f"ОШИБКА blotato {label} — {nm}: {str(ex)[:200]}")
        _save(s)
        time.sleep(2)

# Threads (разбор 27.10.2026): хештеги и строки про ссылки/видео/личку режут охват — убираем ТОЛЬКО для Threads.
_TH_DROP = re.compile(r'(Полное видео|Монтаж делал|в шапке профиля|ссылка в шапке|Пишите в личку|youtu\.be|https?://|www\.|t\.me/)', re.I)
def _threads_clean(text):
    out = []
    for line in (text or '').splitlines():
        s = line.strip()
        if _TH_DROP.search(s):
            continue
        words = s.split()
        if '#' in s and words and sum(w.startswith('#') for w in words) >= len(words) - 1:
            continue                                   # строка хештегов (бывает первый без «#»)
        s = re.sub(r'(\s*#[\w\-]+)+\s*$', '', s)        # хвост из хештегов в конце строки
        s = re.sub(r'#(?=\w)', '', s).strip()            # хештег внутри фразы — оставляем слово
        out.append(s)
    txt = '\n'.join(out)
    txt = re.sub(r'(\n\s*⠀?\s*){3,}', '\n\n', txt)
    txt = re.sub(r'(\n[\s⠀]*)+$', '', txt).strip()
    return txt or (text or '').strip()

def _th_len(t):
    """27.12.2026: Threads считает эмодзи по байтам UTF-8 (💶 = 4 знака): 498 знаков у нас были 501 у них, ошибка 422."""
    return sum(4 if ord(c) > 0xFFFF else 1 for c in t)

def _threads_fit(text, lim=500, zapas=450):
    """Влезает в 500 по счёту Threads — не трогаем. Не влезает — режем до 450 по концу фразы, нет такого — по слову."""
    if _th_len(text) <= lim:
        return text
    out = ''
    for c in text:
        if _th_len(out + c) > zapas:
            break
        out += c
    ends = [m.end() for m in re.finditer(r'[.!?…](?=\s)', out)]
    if ends and ends[-1] > zapas // 2:
        return out[:ends[-1]].strip()
    return out[:-1].rsplit(' ', 1)[0] + '…'

def _no_links(text):
    return re.sub(r'[ \t]*(https?://\S+|www\.\S+|t\.me/\S+)', '', text or '').strip()

def schedule_li(key, s):
    """LinkedIn: вт, чт, сб — 1 ролик (вечер → обед → утро), путешествия пропускаем."""
    if LI_STOP:
        return
    fb = _load(FBPLAN, {})
    acc = s.get('_accounts') or {}
    if 'linkedin' not in acc:
        acc = _accounts(key, s)
        if 'linkedin' not in acc:
            return
    now = datetime.datetime.now()
    ls = s.setdefault('_li', {})
    days = {}
    for name, v in fb.items():
        if v.get('platform', 'fb') == 'fb' and v.get('date'):
            days.setdefault(v['date'], []).append((v.get('time', ''), name))
    for date, items in sorted(days.items()):
        if date < LI_START or date < now.date().isoformat() or date > _side_limit():
            continue
        if date in ls:                                 # дотянуть не вставшее из-за полной очереди
            if any(isinstance(s.get(nm), dict) and not _has(s[nm], 'linkedin') and not s[nm].get('moved') for nm in ls[date]):
                _li_post(key, s, ls[date], acc)
            continue
        if date < LI_DAILY and datetime.date.fromisoformat(date).weekday() not in LI_DAYS:
            continue
        per_day = 2 if date >= LI_TWO else LI_PER_DAY
        if per_day > 1 and _otel_den(date):
            per_day -= 1
        items.sort()
        first = datetime.datetime.fromisoformat(f"{date} {items[0][0]}")
        if len(items) < 4 and now < first - datetime.timedelta(hours=3):   # 4 ролика в день с 27.10.2026
            continue
        entries = [(t, nm) for t, nm in items if s.get(nm, {}).get('at') and s[nm].get('video')]
        if not entries or (len(entries) < len(items) and now < first - datetime.timedelta(hours=3)):
            continue
        picked = []
        for t, nm in reversed(entries):
            if len(picked) >= per_day:
                break
            if any(w in nm.upper().split() for w in LI_SKIP):
                continue
            try: head = (read_pack(PUB / nm) or '')[:400]
            except Exception: head = ''
            if not LI_TOPIC.search(nm + ' ' + head):
                continue                               # жизненные темы в LinkedIn не ставим
            picked.append(nm)
        ls[date] = picked
        _save(s)
        if not picked:
            log(f"LinkedIn {date}: деловых роликов нет (недвижимость, аренда, налоги, документы), в LinkedIn ничего")
            continue
        _li_post(key, s, picked, acc)

def _li_post(key, s, picked, acc):
    for nm in picked:
        e = s.get(nm)
        if not e or not e.get('video') or not e.get('at') or e.get('moved') or _has(e, 'linkedin'):
            continue
        at = datetime.datetime.fromisoformat(e['at'])
        if at < datetime.datetime.now() + datetime.timedelta(minutes=10):
            at = datetime.datetime.now() + datetime.timedelta(minutes=random.randint(20, 30))
        text = _no_links(read_pack(PUB / nm)) or re.sub(r'^\d+\s+', '', nm)
        if len(text) > LI_MAX_TEXT:
            text = text[:LI_MAX_TEXT - 1].rsplit(' ', 1)[0] + '…'
        body = {'post': {'accountId': acc['linkedin'],
                         'content': {'text': text, 'mediaUrls': [e['video']], 'platform': 'linkedin'},
                         'target': {'targetType': 'linkedin'}},
                'scheduledTime': at.astimezone().isoformat(timespec='seconds')}
        try:
            r = _req('POST', '/posts', body, key)
            e['posts']['linkedin'] = {'id': r.get('postSubmissionId'), 'status': 'запланирован'}
            if e.get('status') == 'проверено':
                e['status'] = 'запланирован'
            log(f"BLOTATO LinkedIn {at:%Y-%m-%d %H:%M} — {nm}")
        except Exception as ex:
            if _full(ex):
                e['posts']['linkedin'] = {'status': 'очередь полна', 'error': str(ex)[:300]}
                _full_log(s, f"LinkedIn {nm}"); _save(s); return
            e['posts']['linkedin'] = {'status': 'ошибка', 'error': str(ex)[:300]}
            log(f"ОШИБКА blotato LinkedIn — {nm}: {str(ex)[:200]}")
        _save(s)
        time.sleep(2)

CHECK_LOG_EVERY = 60               # минут: «ещё не ясно» пишем в журнал не чаще раза в час на ролик
CHECK_ALERT_AFTER = 120           # минут после выхода: всё ещё не ясно — журнал + Telegram (один раз)

def _plat(name):
    name = str(name or '').lower()
    return 'twitter' if name in ('x', 'twitter') else name

def _list_posts(key, at):
    """Все посты Blotato за сутки вокруг времени выхода (GET /v2/posts) — запасной путь, когда старый id молчит."""
    since = (at - datetime.timedelta(days=1)).astimezone().isoformat(timespec='seconds')
    until = (at + datetime.timedelta(days=1)).astimezone().isoformat(timespec='seconds')
    q = urllib.parse.urlencode({'since': since, 'until': until, 'limit': 250})
    items, cursor = [], None
    for _ in range(10):
        r = _req('GET', '/posts?' + q + (f'&cursor={urllib.parse.quote(str(cursor))}' if cursor else ''), key=key)
        items += r.get('items', [])
        cursor = r.get('cursor')
        if not cursor:
            break
    return items

def _nazv(t):
    """Название ролика (первая строка подписи) для сверки: без хэштегов, знаков и регистра."""
    t = re.sub(r'#\S+', '', (t or '').replace('\u2800', ' ')).strip()
    return re.sub(r'\W+', '', t.splitlines()[0]).lower() if t else ''

def _find(items, p, e, text):
    """Ищем пост ролика в списке: та же сеть и то же видео, или тот же текст, или то же название и время выхода."""
    for it in items:
        if _plat(it.get('platform') or (it.get('account') or {}).get('platform')) != p:
            continue
        if any(v and v in (it.get('mediaUrls') or []) for v in (e.get('video'), e.get('video_tt'), e.get('video_bs'))):
            return it
    head = (text or '').strip()[:60]
    for it in items:
        if _plat(it.get('platform') or (it.get('account') or {}).get('platform')) == p and head \
                and (it.get('text') or '').strip()[:60] == head:
            return it
    # 29.12.2026: после замены файла и при другой поисковой фразе («жизнь в Испании» из облака, «ВНЖ в Испании» на компьютере)
    # не совпадали ни видео, ни текст, и была ложная тревога (№ 345). Название целиком и время выхода ±3 часа, ближайший пост.
    nz, best = _nazv(text), None
    try:
        at = datetime.datetime.fromisoformat(e['at']).astimezone()
    except Exception:
        return None
    if len(nz) < 10:
        return None
    for it in items:
        if _plat(it.get('platform') or (it.get('account') or {}).get('platform')) != p or _nazv(it.get('text')) != nz:
            continue
        if p == 'youtube' and str((it.get('account') or {}).get('id') or YT_SPAIN) != YT_SPAIN:
            continue
        try:
            d = abs((datetime.datetime.fromisoformat(str(it.get('postTime')).replace('Z', '+00:00')) - at).total_seconds())
        except Exception:
            continue
        if d <= 3 * 3600 and (best is None or d < best[0]):
            best = (d, it)
    return best[1] if best else None

BS_HANDLE = 'kalmykov-valencia.bsky.social'

def _bsky_find(since, head=None, video=None, back=30):
    """Bluesky напрямую (открытый API, без ключа): пост, вышедший после since (минус 30 мин).
    video=True — только с видео, False — только без видео. head — начало текста для сверки."""
    q = urllib.parse.urlencode({'actor': BS_HANDLE, 'limit': 30, 'filter': 'posts_no_replies'})
    url = 'https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed?' + q
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'publikator'}), timeout=30) as r:
        feed = json.loads(r.read()).get('feed') or []
    norm = lambda t: re.sub(r'\W+', '', (t or '').lower())[:30]
    h = norm((head or '').strip().split('\n')[0])
    cands = []
    for it in feed:
        post = it.get('post') or {}
        rec = post.get('record') or {}
        try:
            c = datetime.datetime.fromisoformat(rec['createdAt'].replace('Z', '+00:00')).astimezone().replace(tzinfo=None)
        except Exception:
            continue
        if c < since - datetime.timedelta(minutes=back):
            continue
        has_v = 'video' in json.dumps(rec.get('embed') or {})
        if video is not None and has_v != video:
            continue
        link = f"https://bsky.app/profile/{BS_HANDLE}/post/{post.get('uri', '').rsplit('/', 1)[-1]}"
        if h and norm(rec.get('text')) [:len(h)] == h:
            return link
        cands.append((abs((c - since).total_seconds()), link))
    if not h and cands:
        return min(cands)[1]
    return None

TH_HANDLE = 'kalmykov.rieltor.valencia'

def _threads_find(head):
    """Threads напрямую (07.12.2026): открытая страница профиля, ищем начало текста поста.
    Blotato часто оставляет Threads в «scheduled», хотя пост вышел. True — нашли, None — не смогли проверить."""
    if not (head or '').strip():
        return None
    url = f'https://www.threads.com/@{TH_HANDLE}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                                 '(KHTML, like Gecko) Chrome/131.0 Safari/537.36', 'Accept-Language': 'ru,en;q=0.8'})
    with urllib.request.urlopen(req, timeout=30) as r:
        html = r.read().decode('utf-8', 'ignore')
    try:
        html = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), html)
    except Exception:
        pass
    norm = lambda t: re.sub(r'\W+', '', (t or '').lower())
    h = norm(_threads_clean(head).strip().split('\n')[0])[:25]
    return True if h and h in norm(html) else None

def _th_fatal_ok(head):
    """07.12.2026 вечер: Blotato пишет «Could not publish on Threads: Fatal», а пост вышел («Пляж ничей»).
    Перед ОШИБКОЙ по Threads смотрим профиль: пост есть — вышел, без тревоги."""
    try:
        return bool(_threads_find(head))
    except Exception:
        return False

REPOSTS = QUEUE / '_blotato_повторы.json'   # пишет облачный сторож (07.11.2026), компьютер только читает

def _adopt_reposts(s):
    """Перевыкладку упавших сетей делает ТОЛЬКО облачный сторож (GitHub karusel-storozh.yml, решение Евгения 07.11.2026).
    Компьютер сам не перевыкладывает: берёт из _blotato_повторы.json новый id и дальше проверяет его как обычно,
    чтобы папка уехала в опубликованные."""
    rep = _load(REPOSTS, {})
    for name, nets in rep.items():
        e = s.get(name)
        if not isinstance(e, dict) or not isinstance(nets, dict):
            continue
        for p, r in nets.items():
            x = (e.get('posts') or {}).get(p)
            if not x or not r.get('id') or r['id'] == x.get('id') or x.get('status') == 'вышел':
                continue
            x['id_old'], x['id'], x['status'] = x.get('id'), r['id'], 'запланирован'
            e['status'] = 'запланирован'; e.pop('check_alert', None)
            log(f"BLOTATO {p} — {name}: облако перевыложило, проверяю новый id")
    return s

def check(key, s):
    """После времени выхода спрашиваем у Blotato, вышло ли.
    Сначала по id (GET /posts/{id}); если ответа нет или статус не «вышел/ошибка» — ищем в списке постов
    (после переноса времени старый id отвечает «in-progress» вечно). Не ясно — журнал раз в час,
    через 2 часа после выхода — журнал + Telegram. Ошибка публикации — журнал + Telegram сразу."""
    now = datetime.datetime.now()
    _adopt_reposts(s)
    for name, e in s.items():
        if name.startswith('_') or not isinstance(e, dict) or not e.get('at') or e.get('status') == 'проверено':
            continue
        at = datetime.datetime.fromisoformat(e['at'])
        if now < at + datetime.timedelta(minutes=15):
            continue
        done, unclear, listed = True, [], None
        for p, x in e.get('posts', {}).items():
            if x.get('status') != 'запланирован' or not x.get('id'):
                continue
            st, why = None, ''
            try:
                r = _req('GET', f"/posts/{x['id']}", key=key)
                st = r.get('status')
                why = f"по id: {st or json.dumps(r, ensure_ascii=False)[:120]}"
            except Exception as ex:
                r, why = {}, f"по id: {str(ex)[:120]}"
            if st == 'published':
                x['status'] = 'вышел'; x['url'] = r.get('publicUrl')
                continue
            if st == 'failed':
                if p == 'threads' and _th_fatal_ok(read_pack(PUB / name)):
                    x['status'] = 'вышел'; x['url'] = f'https://www.threads.com/@{TH_HANDLE}'
                    log(f"BLOTATO threads — {name}: Blotato пишет ошибку ({(r.get('errorMessage') or '')[:80]}), но пост в Threads есть")
                    continue
                x['status'] = 'ошибка'; x['error'] = (r.get('errorMessage') or '')[:300]
                log(f"ОШИБКА blotato {p} не вышел — {name}: {x['error'][:200]}")
                continue
            # запасной путь: список постов
            try:
                if listed is None:
                    listed = _list_posts(key, at)
                it = _find(listed, p, e, read_pack(PUB / name))
            except Exception as ex:
                it = None; why += f"; список: {str(ex)[:120]}"
            if it:
                state = it.get('state') or {}
                t = state.get('type')
                if t == 'published':
                    x['status'] = 'вышел'; x['url'] = state.get('postUrl') or it.get('postUrl')
                    if it.get('id') and it['id'] != x['id']:
                        x['id_old'], x['id'] = x['id'], it['id']
                    continue
                if t == 'failed' and p == 'threads' and _th_fatal_ok(read_pack(PUB / name)):
                    x['status'] = 'вышел'; x['url'] = f'https://www.threads.com/@{TH_HANDLE}'
                    log(f"BLOTATO threads — {name}: Blotato пишет ошибку, но пост в Threads есть")
                    continue
                if t == 'failed':
                    x['status'] = 'ошибка'; x['error'] = (state.get('errorMessage') or '')[:300]
                    log(f"ОШИБКА blotato {p} не вышел — {name}: {x['error'][:200]}")
                    continue
                why += f"; в списке: {t or '?'}"
            elif listed is not None:
                why += "; в списке не найден"
            mins_p = int((now - at).total_seconds() // 60)
            if p == 'bluesky':
                try:
                    u = _bsky_find(at, read_pack(PUB / name), True)
                except Exception as ex:
                    u = None; why += f"; bsky напрямую: {str(ex)[:80]}"
                if u:
                    x['status'] = 'вышел'; x['url'] = u
                    log(f"BLOTATO bluesky — {name}: Blotato молчит, но пост в Bluesky есть: {u}")
                    continue
            if p == 'threads':
                try:
                    found = _threads_find(read_pack(PUB / name))
                except Exception as ex:
                    found = None; why += f"; threads напрямую: {str(ex)[:80]}"
                if found:
                    x['status'] = 'вышел'; x['url'] = f'https://www.threads.com/@{TH_HANDLE}'
                    log(f"BLOTATO threads — {name}: Blotato молчит, но пост в Threads есть")
                    continue
                if mins_p >= CHECK_ALERT_AFTER and 'failed' not in why:
                    x['status'] = 'вышел?'; x['note'] = 'Blotato держит scheduled, ошибки нет'
                    log(f"BLOTATO threads — {name}: статус от Blotato так и не пришёл, ошибки нет — считаю вышедшим")
                    continue
            if p == 'twitter' and mins_p >= CHECK_ALERT_AFTER:
                x['status'] = 'вышел?'; x['note'] = 'Blotato не дал статус, ошибки нет'
                log(f"BLOTATO twitter — {name}: статус от Blotato так и не пришёл, ошибки нет — считаю вышедшим")
                continue
            done = False
            unclear.append(f"{p} ({why})")
        if done:
            e['status'] = 'проверено'
            log(f"BLOTATO проверка — {name}: " + ', '.join(f"{p} {x['status']}" for p, x in e['posts'].items()))
        elif unclear:
            mins = int((now - at).total_seconds() // 60)
            last = e.get('check_log')
            if mins >= CHECK_ALERT_AFTER and not e.get('check_alert'):
                e['check_alert'] = True; e['check_log'] = f"{now:%Y-%m-%d %H:%M}"
                log(f"ОШИБКА blotato проверка — {name}: через {mins // 60} ч {mins % 60} мин после выхода "
                    f"статус не ясен: {'; '.join(unclear)[:600]}")
            elif not last or now - datetime.datetime.fromisoformat(last) >= datetime.timedelta(minutes=CHECK_LOG_EVERY):
                e['check_log'] = f"{now:%Y-%m-%d %H:%M}"
                log(f"BLOTATO проверка — {name}: ещё не ясно ({mins} мин после выхода): {'; '.join(unclear)[:600]}")
        _save(s)

def move(key, s):
    """Перенос времени: файл _blotato_перенос.json {"папка": "ГГГГ-ММ-ДД ЧЧ:ММ"}. Выполнил — файл удаляю."""
    want = _load(MOVE, None)
    if not want:
        return
    items, cursor = [], None
    while True:
        r = _req('GET', '/schedules?limit=50' + (f'&cursor={cursor}' if cursor else ''), key=key)
        items += r.get('items', [])
        cursor = r.get('cursor')
        if not cursor:
            break
    left = {}
    for name, when in want.items():
        e = s.get(name)
        if not e or e.get('status') == 'загрузка':
            left[name] = when; continue
        text = read_pack(PUB / name)
        at = datetime.datetime.fromisoformat(when)
        n = 0
        nets = []
        # 10.11.2026: у каждой сети в Blotato свой адрес видео, а у Threads/X/Bluesky свой текст — раньше их не находили.
        # Теперь ещё: первая строка текста = название ролика (±2 суток от нового времени) или пост стоит ровно на старое время.
        def _first(t):
            t = re.sub(r'[#⠀]', '', (t or '')).strip()
            return t.splitlines()[0].strip()[:30].lower() if t else ''
        title = _first(text)
        try: old_at = datetime.datetime.fromisoformat(e.get('at')) if e.get('at') else None
        except Exception: old_at = None
        def _when_local(it):
            try:
                w = datetime.datetime.fromisoformat(str(it.get('scheduledAt') or it.get('scheduledTime')).replace('Z', '+00:00'))
                return w.astimezone().replace(tzinfo=None)
            except Exception:
                return None
        for it in items:
            c = (it.get('draft') or {}).get('content') or {}
            same = any(v and v in (c.get('mediaUrls') or []) for v in (e.get('video'), e.get('video_tt'), e.get('video_bs'))) or \
                   (text and (c.get('text') or '').strip() == text.strip())
            if not same:
                w = _when_local(it)
                if w and title and len(title) >= 12 and _first(c.get('text')) == title and abs(w - at) <= datetime.timedelta(days=2):
                    same = True
                elif w and old_at and old_at != at and abs(w - old_at) <= datetime.timedelta(minutes=3) and not (c.get('text') or '').strip():
                    same = True                    # пустой текст, но ровно на старом времени этого ролика
            if same:
                nets.append(((it.get('draft') or {}).get('target') or {}).get('targetType') or c.get('platform') or '?')
                patch = {'scheduledTime': at.astimezone().isoformat(timespec='seconds')}
                tg = (it.get('draft') or {}).get('target') or {}
                if tg.get('targetType') == 'youtube' and tg.get('title') and '#shorts' not in tg['title'].lower():
                    d = json.loads(json.dumps(it['draft'])); d['target']['title'] = _yt_title(tg['title'])
                    patch['draft'] = d
                _req('PATCH', f"/schedules/{it['id']}", {'patch': patch}, key)
                n += 1
        want_nets = [p for p, x in e.get('posts', {}).items() if x.get('status') == 'запланирован']
        miss = [p for p in want_nets if p not in nets]
        if miss:                                   # 10.11.2026: отладка — какие сети перенос не нашёл
            try:
                dbg = [{'id': it.get('id'), 'when': it.get('scheduledTime') or it.get('scheduledAt'),
                        'target': ((it.get('draft') or {}).get('target') or {}).get('targetType'),
                        'media': [str(u)[-50:] for u in (((it.get('draft') or {}).get('content') or {}).get('mediaUrls') or [])],
                        'text': str((((it.get('draft') or {}).get('content') or {}).get('text') or ''))[:60],
                        'keys': sorted(it.keys())}
                       for it in items if ((it.get('draft') or {}).get('target') or {}).get('targetType') in miss]
                (QUEUE / '_blotato_отладка.json').write_text(json.dumps({'name': name, 'video': str(e.get('video'))[-50:],
                    'miss': miss, 'items': dbg}, ensure_ascii=False, indent=1), encoding='utf-8')
            except Exception:
                pass
        if n:
            e['at'] = f"{at:%Y-%m-%d %H:%M}"
            e['status'] = 'запланирован'
            log(f"BLOTATO перенос {name} → {e['at']} ({n} сети: {', '.join(nets)}{'; НЕ нашёл: ' + ', '.join(miss) if miss else ''})")
        else:
            log(f"ОШИБКА blotato перенос {name}: в расписании Blotato не найден")
    _save(s)
    if left:
        MOVE.write_text(json.dumps(left, ensure_ascii=False), encoding='utf-8')
    else:
        MOVE.unlink(missing_ok=True)

MONTHS = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь',
          'Октябрь', 'Ноябрь', 'Декабрь']

def _month_dir(date_str):
    """«!!!ШОРТЫ ОПУБЛИКОВАННЫЕ\Октябрь 2026» — по дате выхода (решение Евгения 23.10.2026)."""
    try: d = datetime.date.fromisoformat(date_str[:10])
    except Exception: d = datetime.date.today()
    return DONE_DIR / f"{MONTHS[d.month - 1]} {d.year}"

def _tidy_done():
    """Папки роликов, лежащие прямо в «!!!ШОРТЫ ОПУБЛИКОВАННЫЕ», раскладываю по месяцам (дата — из списка роликов)."""
    if not DONE_DIR.exists():
        return
    dates = {}
    lst = DONE_DIR / '_список роликов.txt'
    if lst.exists():
        for line in lst.read_text(encoding='utf-8-sig').splitlines():
            parts = [x.strip() for x in line.split('|')]
            if len(parts) >= 2:
                dates[parts[1]] = parts[0]
    for d in DONE_DIR.iterdir():
        if not d.is_dir() or d.name.startswith('_') or any(d.name.startswith(m + ' ') for m in MONTHS):
            continue
        date = dates.get(d.name) or datetime.date.fromtimestamp(d.stat().st_mtime).isoformat()
        dst_dir = _month_dir(date)
        try:
            dst_dir.mkdir(parents=True, exist_ok=True)
            if not (dst_dir / d.name).exists():
                shutil.move(str(d), str(dst_dir / d.name))
        except Exception as ex:
            log(f"раскладка по месяцам {d.name}: {str(ex)[:150]}")

def _nizkaya(d):
    """23.12.2026 (Евгений): YouTube тоже срезает верх обложки. Задачи YouTube берут из «Опубликованные» файл «обложка.jpg»,
    поэтому кладём туда опущенную «обложка инста.jpg», а прежнюю сохраняем как «обложка высокая.jpg»."""
    try:
        n, o, h = d / 'обложка инста.jpg', d / 'обложка.jpg', d / 'обложка высокая.jpg'
        if n.exists() and o.exists() and not h.exists():
            shutil.copy2(str(o), str(h))
            shutil.copyfile(str(n), str(o))
    except Exception as ex:
        log(f"обложка для YouTube {d.name}: {str(ex)[:150]}")

def archive(s):
    """Вышло в Facebook и во всех 4 сетях — папку в «!!!ШОРТЫ ОПУБЛИКОВАННЫЕ»."""
    fb = _load(FBPLAN, {})
    for name, e in s.items():
        if name.startswith('_') or e.get('status') != 'проверено' or e.get('moved'):
            continue
        if fb.get(name, {}).get('status') != 'готово':
            continue
        if any(x.get('status') != 'вышел' for p, x in e.get('posts', {}).items() if p not in ('twitter', 'linkedin', 'bluesky')):
            continue
        src = PUB / name
        if src.exists():
            try:
                mdir = _month_dir(e.get('at', ''))
                mdir.mkdir(parents=True, exist_ok=True)
                dst = mdir / re.sub(r'^\d+\s+', '', name)
                if dst.exists():
                    dst = mdir / f"{dst.name} {datetime.date.today():%d.%m}"
                title = (read_pack(src).splitlines() or [''])[0].strip()
                shutil.move(str(src), str(dst))
                _nizkaya(dst)
                log(f"ОПУБЛИКОВАНО везде — {name} → «{DONE_DIR.name}\\{mdir.name}»")
                links = ' '.join(f"{p}: {x['url']}" for p, x in e.get('posts', {}).items() if x.get('url'))
                with open(DONE_DIR / '_список роликов.txt', 'a', encoding='utf-8') as f:
                    f.write(f"{e.get('at', '')[:10]} | {dst.name} | {title} | {links}\n")
            except Exception as ex:
                log(f"перенос папки {name}: {str(ex)[:150]}"); continue
        e['moved'] = True
        _save(s)

# ---------------- Текстовые посты (24.10.2026) ----------------
# Папка «Посты!\Соцсети»: задание = .json {"name": "...", "image": "карточка.jpg" (необязательно, рядом с заданием),
#   "texts": {"threads": "...", "twitter": "...", "bluesky": "...", "instagram": "...", "linkedin": "..."},
#   "at": "ГГГГ-ММ-ДД ЧЧ:ММ" (необязательно — иначе сразу)}.
# Отправляет в каждую сеть из texts, учёт — «_blotato.json» → «_text». До 3 попыток на сеть.
# Всё отправлено (или попытки кончились) — задание и картинка уезжают в «Соцсети\отправлено».
# Через 5+ минут проверяет выход; итог — в журнал и в Telegram (со ссылками).
TEXT_DIR = ROOT / 'Брокер' / 'Посты' / 'Соцсети'
TEXT_LIMITS = {'threads': 500, 'twitter': 280, 'bluesky': 300, 'instagram': 2200, 'linkedin': 3000, 'tiktok': 2200}
TEXT_TRIES = 3

def _text_target(p, text=''):
    if p == 'threads':
        return {'targetType': 'threads', 'replyControl': 'everyone'}
    if p == 'tiktok':                      # 09.11.2026: фото-пост в TikTok (картинка обязательна)
        return {'targetType': 'tiktok', 'privacyLevel': 'PUBLIC_TO_EVERYONE', 'disabledComments': False,
                'disabledDuet': False, 'disabledStitch': False, 'isBrandedContent': False,   # 30.12.2026: своя реклама — с пометкой «Ваш бренд»
                'isYourBrand': bool(re.search(r'kalmykovgroup|мо[её]м сайте|шапк[еи] профиля|whatsapp|код объекта', text, re.I)), 'isAiGenerated': False, 'isDraft': False}
    return {'targetType': p}

def _img_size(img):
    try:
        from PIL import Image
        with Image.open(img) as im:
            return im.size
    except Exception:
        pass
    ff = _ffmpeg()
    if not ff:
        return None
    try:
        r = subprocess.run([ff, '-hide_banner', '-i', str(img)], capture_output=True, text=True, errors='replace', timeout=60)
        m = re.search(r', (\d{2,5})x(\d{2,5})', r.stderr)
        return (int(m.group(1)), int(m.group(2))) if m else None
    except Exception:
        return None

def _ig_image(img):
    """27.11.2026: Instagram берёт фото в ленту только с пропорциями от 4:5 до 1.91:1. Вертикальное 9:16 (1080x1920)
    падает «The media could not be fetched from this URI». Копия только для Instagram: 1080x1350, картинка целиком
    по центру, по краям размытый фон (текст на фото не обрезается). Пропорции и так подходят или не вышло — None."""
    wh = _img_size(img)
    if not wh:
        return None
    w, h = wh
    if 0.8 <= w / h <= 1.91:
        return None
    out = __import__('pathlib').Path(tempfile.gettempdir()) / f"ig45_{img.stem}.jpg"
    try:
        from PIL import Image, ImageFilter
        with Image.open(img) as im:
            im = im.convert('RGB')
            W, H = (1080, 1350) if w / h < 0.8 else (1080, 566)
            k = max(W / w, H / h)
            bg = im.resize((int(w * k) + 1, int(h * k) + 1)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(40))
            k = min(W / w, H / h)
            fg = im.resize((int(w * k), int(h * k)))
            bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
            bg.save(out, 'JPEG', quality=92)
        return out
    except Exception:
        pass
    ff = _ffmpeg()
    if not ff:
        return None
    W, H = (1080, 1350) if w / h < 0.8 else (1080, 566)
    vf = (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30[bg];"
          f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    try:
        subprocess.run([ff, '-y', '-hide_banner', '-loglevel', 'error', '-i', str(img), '-vf', vf, '-q:v', '2', str(out)],
                       capture_output=True, timeout=120)
        return out if out.exists() and out.stat().st_size > 0 else None
    except Exception:
        return None

TEXT_WAIT = 3                # часов ждём выжимку от GitHub, потом уходит запасной текст
TEXT_ROLIK_GAP = 40          # минут между выжимкой ролика и любым другим текстом в Threads
TEXT_ROLIK_LATE = 8          # компьютер был выключен: выжимку ролика старше 8 ч не догоняем, чтобы не выпалить пачкой

def _zapasnye(s, now):
    """«Соцсети/_ждёт»: пост вышел в Facebook, а выжимки нет больше 3 часов — ставлю запасной текст (первые абзацы)."""
    d = TEXT_DIR / '_ждёт'
    for f in (sorted(d.glob('*.json')) if d.exists() else []):
        try:
            j = json.loads(f.read_text(encoding='utf-8-sig'))
            if now - datetime.datetime.fromisoformat(j['sozdan']) < datetime.timedelta(hours=TEXT_WAIT):
                continue
            (d / 'готово').mkdir(exist_ok=True)
            shutil.move(str(f), str(d / 'готово' / f.name))      # сначала убрать, потом ставить: вторая выжимка уже не придёт
            if f.stem in s.get('_text', {}) or (TEXT_DIR / f.name).exists():
                continue
            (TEXT_DIR / f.name).write_text(json.dumps({'name': j['name'], 'texts': j['zapas']}, ensure_ascii=False, indent=1), encoding='utf-8')
            log(f"СОЦСЕТИ: выжимки для «{j['name'][:40]}» нет {TEXT_WAIT} ч, отправляю запасной текст")
        except Exception as ex:
            log(f"соцсети: запасной текст {f.name[:40]}: {str(ex)[:120]}")

def _rolik_zhdet(ts, at, now):
    """Выжимка ролика: 'поздно' — не догонять, 'пауза' — недавно был другой текст, '' — можно."""
    if now - at > datetime.timedelta(hours=TEXT_ROLIK_LATE):
        return 'поздно'
    for e in ts.values():
        a = ((e.get('posts') or {}).get('threads') or {}).get('at')
        if a and abs(now - datetime.datetime.fromisoformat(a)) < datetime.timedelta(minutes=TEXT_ROLIK_GAP):
            return 'пауза'
    return ''

def schedule_text(key, s):
    if not TEXT_DIR.exists():
        return
    _zapasnye(s, datetime.datetime.now())
    tasks = sorted(f for f in TEXT_DIR.glob('*.json') if not f.name.startswith('_'))
    if not tasks:
        return
    acc = _accounts(key, s)
    ts = s.setdefault('_text', {})
    now = datetime.datetime.now()
    for f in tasks:
        try:
            j = json.loads(f.read_text(encoding='utf-8-sig'))
        except Exception as ex:
            log(f"ОШИБКА текст-пост {f.name}: не читается ({str(ex)[:120]})"); f.rename(f.with_suffix('.bad')); continue
        if j.get('at') and datetime.datetime.fromisoformat(j['at']) > now:
            continue
        if j.get('rolik') and f.stem not in ts:
            z = _rolik_zhdet(ts, datetime.datetime.fromisoformat(j['at']), now)
            if z == 'пауза':
                continue
            if z:
                (TEXT_DIR / 'отправлено').mkdir(exist_ok=True)
                shutil.move(str(f), str(TEXT_DIR / 'отправлено' / f"не вышло {f.name}"))
                log(f"СОЦСЕТИ: «{j.get('name', '')[:40]}» опоздал больше чем на {TEXT_ROLIK_LATE} ч, не догоняю")
                continue
        e = ts.setdefault(f.stem, {'posts': {}, 'sent': f"{now:%Y-%m-%d %H:%M}"})
        img_url = e.get('image_url')
        img = TEXT_DIR / j['image'] if j.get('image') else None
        for p, text in (j.get('texts') or {}).items():
            p = _plat(p)
            x = e['posts'].setdefault(p, {'tries': 0})
            if x.get('id') or x['tries'] >= TEXT_TRIES:
                continue
            if p not in acc:
                x['tries'] = TEXT_TRIES; x['status'] = 'нет аккаунта'; continue
            text = (text or '').strip()
            if p == 'threads':
                text = _threads_fit(_threads_clean(text))
            lim = TEXT_LIMITS.get(p, 500)
            if len(text) > lim:
                text = text[:lim - 1].rsplit(' ', 1)[0] + '…'
            media = []
            if img and img.exists() and p in ('instagram', 'threads', 'twitter', 'bluesky', 'linkedin', 'tiktok') \
                    and (p in ('instagram', 'tiktok') or j.get('image_all')):
                if p == 'instagram' and not e.get('image_url_ig'):   # 27.11.2026: своя копия 4:5 для Instagram
                    ig = _ig_image(img)
                    if ig:
                        try:
                            e['image_url_ig'] = _upload(ig, key)
                            log(f"текст-пост instagram — {f.stem}: фото переделано под 4:5")
                        except Exception as ex:
                            log(f"текст-пост instagram — {f.stem}: копия 4:5 не загрузилась {str(ex)[:150]}")
                if p == 'instagram' and e.get('image_url_ig'):
                    media = [e['image_url_ig']]
                else:
                    if not img_url:
                        try:
                            img_url = e['image_url'] = _upload(img, key)
                        except Exception as ex:
                            x['tries'] += 1; x['status'] = 'ошибка'; x['error'] = f"картинка: {str(ex)[:250]}"
                            log(f"ОШИБКА текст-пост {p} — {f.stem}: картинка не загрузилась {str(ex)[:150]}")
                            continue
                    media = [img_url]
            if p in ('instagram', 'tiktok') and not media:
                x['tries'] = TEXT_TRIES; x['status'] = 'ошибка'; x['error'] = 'Instagram без картинки не принимает'
                log(f"ОШИБКА текст-пост instagram — {f.stem}: нет картинки"); continue
            at = datetime.datetime.now() + datetime.timedelta(minutes=2)
            if caption_problems(text):                 # 18.11.2026: служебные строки в тексте — не ставим
                x['tries'] = TEXT_TRIES; x['status'] = 'ошибка'; x['error'] = 'служебные строки в тексте'
                log(f"ОШИБКА текст-пост {p} — {f.stem}: служебные строки ({' | '.join(caption_problems(text))}), не ставлю"); continue
            body = {'post': {'accountId': acc[p], 'content': {'text': text, 'mediaUrls': media, 'platform': p},
                             'target': _text_target(p, text)},
                    'scheduledTime': at.astimezone().isoformat(timespec='seconds')}
            x['tries'] += 1
            rekl = None
            if x['tries'] == 1 and not re.search(r'kalmykovgroup|t\.me/|whatsapp', text, re.I):      # своя ссылка в посте — вторую не ставим; повтор после ошибки без рекламы
                try:
                    rekl = _rekl_otvet(s, p, text, now)
                except Exception as ex:
                    log(f"реклама ответом {p}: {str(ex)[:120]}")
            if rekl:
                body['post']['content']['additionalPosts'] = [{'text': rekl[1], 'mediaUrls': []}]
            try:
                r = _req('POST', '/posts', body, key)
                x.update(id=r.get('postSubmissionId'), status='отправлен', at=f"{at:%Y-%m-%d %H:%M}")
                if rekl:
                    x['reklama'] = rekl[0]
                    log(f"BLOTATO реклама ответом {p} — {f.stem}: {rekl[0]}")
                if p == 'threads':
                    x['head'] = text[:200]      # 07.12.2026: для проверки профиля при «Fatal»
                x.pop('error', None)
                log(f"BLOTATO текст {p} — {f.stem}: отправлен")
            except Exception as ex:
                x['status'] = 'ошибка'; x['error'] = str(ex)[:300]
                log(f"ОШИБКА текст-пост {p} — {f.stem} (попытка {x['tries']} из {TEXT_TRIES}): {str(ex)[:200]}")
            _save(s)
            time.sleep(2)
        _save(s)
        if all(x.get('id') or x.get('tries', 0) >= TEXT_TRIES for x in e['posts'].values()):
            dst = TEXT_DIR / 'отправлено'
            dst.mkdir(exist_ok=True)
            try:
                shutil.move(str(f), str(dst / f.name))
                if img and img.exists() and not any(
                        (TEXT_DIR / g.name).exists() and g != f and json.loads(g.read_text(encoding='utf-8-sig')).get('image') == j['image']
                        for g in TEXT_DIR.glob('*.json')):
                    shutil.move(str(img), str(dst / img.name))
            except Exception as ex:
                log(f"текст-пост перенос {f.name}: {str(ex)[:150]}")

def _safe_bsky(at):
    try:
        return _bsky_find(at, None, False, back=5)
    except Exception:
        return None

def _text_head(name):
    """Текст Threads из задания (папка «отправлено»), если в учёте нет head."""
    for f in (TEXT_DIR / 'отправлено' / f'{name}.json', TEXT_DIR / f'{name}.json'):
        try:
            t = (json.loads(f.read_text(encoding='utf-8-sig')).get('texts') or {})
            return t.get('threads') or next(iter(t.values()), '')
        except Exception:
            continue
    return ''

def check_text(key, s):
    from common import tg
    now = datetime.datetime.now()
    for name, e in (s.get('_text') or {}).items():
        if e.get('status') == 'проверено':
            continue
        waiting = False
        for p, x in e.get('posts', {}).items():
            if x.get('status') != 'отправлен' or not x.get('id'):
                continue
            if now < datetime.datetime.fromisoformat(x['at']) + datetime.timedelta(minutes=3):
                waiting = True; continue
            try:
                r = _req('GET', f"/posts/{x['id']}", key=key)
            except Exception as ex:
                r = {'status': '?', 'errorMessage': str(ex)[:150]}
            st = r.get('status')
            if st == 'published':
                x['status'] = 'вышел'; x['url'] = r.get('publicUrl')
            elif st == 'failed' and p == 'threads' and _th_fatal_ok(x.get('head') or _text_head(name)):
                x['status'] = 'вышел'; x['url'] = f'https://www.threads.com/@{TH_HANDLE}'
                log(f"BLOTATO текст-пост threads — {name}: Blotato пишет ошибку ({(r.get('errorMessage') or '')[:80]}), но пост в Threads есть")
            elif st == 'failed':
                x['status'] = 'ошибка'; x['error'] = (r.get('errorMessage') or '')[:300]
                log(f"ОШИБКА текст-пост {p} не вышел — {name}: {x['error'][:200]}")
            elif p == 'bluesky' and (u := _safe_bsky(datetime.datetime.fromisoformat(x['at']))):
                x['status'] = 'вышел'; x['url'] = u
            elif p in ('twitter', 'threads') and now - datetime.datetime.fromisoformat(x['at']) > datetime.timedelta(hours=2):
                x['status'] = 'вышел?'
                log(f"BLOTATO текст-пост {p} — {name}: статус от Blotato не пришёл, ошибки нет — считаю вышедшим")
            elif now - datetime.datetime.fromisoformat(x['at']) > datetime.timedelta(hours=2):
                x['status'] = 'не ясно'
                log(f"ОШИБКА текст-пост {p} — {name}: через 2 часа статус не ясен ({st})")
            else:
                waiting = True
        if not waiting and all(x.get('status') != 'отправлен' for x in e.get('posts', {}).values()):
            e['status'] = 'проверено'
            res = ', '.join(f"{p} {x.get('status')}" + (f" {x['url']}" if x.get('url') else '') +
                            (f" ({x.get('error', '')[:120]})" if x.get('status') == 'ошибка' else '')
                            for p, x in e['posts'].items())
            log(f"BLOTATO текст проверка — {name}: {res}")
            # 12.12.2026 (Евгений): в Telegram только если что-то не вышло, «вышел» — молча в журнал
            if any(x.get('status') in ('ошибка', 'не ясно') for x in e['posts'].values()):
                tg(f"Текстовый пост «{name}»: {res}")
        _save(s)

CLOUD = QUEUE / '_blotato_облако.json'           # пишет облако (GitHub blotato-oblako.yml), компьютер только читает
CLOUD_SW = QUEUE / '_blotato_облако_вкл.txt'      # рубильник: есть — новые ролики в Blotato ставит облако
CLOUD_ACK = QUEUE / '_blotato_облако_принял.txt'  # компьютер подтверждает, что увидел рубильник и сам больше не ставит

def _adopt_cloud(s):
    """11.11.2026 (решение Евгения): ролики в Blotato ставит облако. Компьютер забирает его записи к себе,
    чтобы проверять, ставить X/Bluesky/LinkedIn и переносить папки как раньше. Сам облачный файл не пишет."""
    cloud = _load(CLOUD, {})
    for name, e in cloud.items():
        if not isinstance(e, dict):
            continue
        cur = s.get(name)
        if cur is None or (cur.get('_облако') and cur.get('status') == 'загрузка' and e.get('status') != 'загрузка'):
            e = json.loads(json.dumps(e)); jr = e.pop('_журнал', [])
            s[name] = e
            ok = [p for p, x in e.get('posts', {}).items() if x.get('status') == 'запланирован']
            log(f"BLOTATO (облако) {e.get('at', '')} — {name}: {', '.join(ok) or e.get('status', '')}")
    return cloud

def _cloud_on():
    """Рубильник включён — подтверждаю облаку и сам новые ролики не ставлю."""
    try:
        sw = CLOUD_SW.read_text(encoding='utf-8-sig').strip()
    except Exception:
        return False
    if not sw:
        return False
    try:
        if CLOUD_ACK.read_text(encoding='utf-8-sig').strip() != sw:
            CLOUD_ACK.write_text(sw, encoding='utf-8')
            log("BLOTATO: новые ролики теперь ставит облако, компьютер только проверяет")
    except Exception:
        CLOUD_ACK.write_text(sw, encoding='utf-8')
    return True

def _retry_full(key, s):
    """16.11.2026: основные 4 сети, не вставшие из-за полной очереди (в т.ч. старые записи «ошибка» с кодом 20010),
    ставим заново, как только в очереди есть место. Работает на компьютере, пишет в _blotato.json."""
    todo = [(n, e) for n, e in s.items() if isinstance(e, dict) and not n.startswith('_') and e.get('at') and e.get('video')
            and not e.get('moved') and any(_full((e.get('posts') or {}).get(p)) for p in PLATFORMS)]
    if not todo:
        return
    acc = _accounts(key, s)
    for name, e in sorted(todo, key=lambda kv: kv[1]['at']):
        folder = PUB / name
        if not folder.exists():
            continue
        text = read_pack(folder)
        title = text.splitlines()[0].strip() if text else re.sub(r'^\d+\s+', '', name)
        at = datetime.datetime.fromisoformat(e['at'])
        if at < datetime.datetime.now() + datetime.timedelta(minutes=10):
            at = datetime.datetime.now() + datetime.timedelta(minutes=random.randint(20, 30))
        curl = e.get('cover')
        if not curl and (folder / 'обложка.jpg').exists():
            try:
                curl = e['cover'] = _upload(folder / 'обложка.jpg', key)
            except Exception as ex:
                log(f"blotato повтор {name}: обложка не загрузилась ({str(ex)[:100]})")
        for p in PLATFORMS:
            if p not in acc or not _full((e.get('posts') or {}).get(p)):
                continue
            ptext = read_pack(folder, raw=True) if p == 'youtube' else text
            if p == 'instagram':
                ptext = _ig_tags(ptext)
            if p == 'threads':
                ptext = _threads_clean(ptext)
                if len(ptext) > 500:
                    ptext = ptext[:497].rsplit(' ', 1)[0] + '…'
            if caption_problems(ptext):                # 18.11.2026: служебные строки в подписи — не ставим
                log(f"ОШИБКА в подписи {p} служебные строки ({' | '.join(caption_problems(ptext))}) — {name}, не ставлю")
                e['posts'][p] = {'status': 'ошибка', 'error': 'служебные строки в подписи'}
                continue
            body = {'post': {'accountId': acc[p],
                             'content': {'text': ptext, 'mediaUrls': [e.get('video_tt') or e['video'] if p == 'tiktok' else e['video']], 'platform': p},
                             'target': _target(p, title, _ig_cover(name, curl, key) if p == 'instagram' else curl, acc, name)},
                    'scheduledTime': at.astimezone().isoformat(timespec='seconds')}
            try:
                r = _req('POST', '/posts', body, key)
                e['posts'][p] = {'id': r.get('postSubmissionId'), 'status': 'запланирован'}
                log(f"BLOTATO {at:%Y-%m-%d %H:%M} — {name}: {p} поставлен (раньше не влез — очередь была полна)")
            except Exception as ex:
                if _full(ex):
                    _full_log(s, f"ждут {len(todo)} ролик(ов), первый — {name}"); _save(s); return
                e['posts'][p] = {'status': 'ошибка', 'error': str(ex)[:300]}
                log(f"ОШИБКА blotato {p} — {name}: {str(ex)[:200]}")
            _save(s)
            time.sleep(2)
        if e.get('status') == 'проверено':
            e['status'] = 'запланирован'
        _save(s)

SIDE_SW = QUEUE / '_blotato_облако_бок_вкл.txt'      # 21.11.2026: рубильник — X, Bluesky, LinkedIn ставит облако
SIDE_ACK = QUEUE / '_blotato_облако_бок_принял.txt'
SIDE_CLOUD = QUEUE / '_blotato_облако_бок.json'

def _side_cloud_on():
    """Рубильник X/Bluesky/LinkedIn включён — подтверждаю облаку и сам эти сети не ставлю."""
    try:
        sw = SIDE_SW.read_text(encoding='utf-8-sig').strip()
    except Exception:
        return False
    if not sw:
        return False
    try:
        cur = SIDE_ACK.read_text(encoding='utf-8-sig').strip()
    except Exception:
        cur = ''
    if cur != sw:
        SIDE_ACK.write_text(sw, encoding='utf-8')
        log("BLOTATO: X, Bluesky и LinkedIn теперь ставит облако, компьютер только проверяет")
    return True

def _adopt_side(s):
    """Забираю у облака, что оно поставило в X/Bluesky/LinkedIn (scripts/blotato_oblako/oblako_bok.py). Файл облака не пишу."""
    c = _load(SIDE_CLOUD, {})
    for k in ('_x', '_bs', '_li'):
        for d, picked in (c.get(k) or {}).items():
            s.setdefault(k, {}).setdefault(d, picked)
    for name, posts in (c.get('posts') or {}).items():
        e = s.get(name)
        if not isinstance(e, dict):
            continue
        for p, x in posts.items():
            cur = e.setdefault('posts', {}).get(p)
            if not cur or (_full(cur) and not _full(x)):
                e['posts'][p] = x
                if x.get('status') == 'запланирован':
                    log(f"BLOTATO (облако) {p} — {name}")

def run():
    key = _key()
    if not key:
        return
    if LOCK.exists() and time.time() - LOCK.stat().st_mtime < 2 * 3600:
        return
    LOCK.write_text('1')
    try:
        s = _load(STATE, {})
        try: cloud = _adopt_cloud(s)
        except Exception as ex: cloud = {}; log(f"blotato облако: {str(ex)[:150]}")
        if _cloud_on():
            _bez_rolikov(s)
            _save(s)                                   # постановку делает облако (11.11.2026)
        else:
            try:
                for n in cloud: s.setdefault(n, cloud[n])
                schedule(key, s)
            except Exception as ex: log(f"ОШИБКА blotato постановка: {str(ex)[:200]}")
        try: _retry_full(key, s)
        except Exception as ex: log(f"ОШИБКА blotato повтор после полной очереди: {str(ex)[:200]}")
        try: _adopt_side(s)
        except Exception as ex: log(f"blotato облако X/Bluesky/LinkedIn: {str(ex)[:150]}")
        _bez_rolikov(s)
        if not _side_cloud_on():                       # 21.11.2026: X/Bluesky/LinkedIn может ставить облако
            try: schedule_x(key, s)
            except Exception as ex: log(f"ОШИБКА blotato X: {str(ex)[:200]}")
            try: schedule_bs(key, s)
            except Exception as ex: log(f"ОШИБКА blotato Bluesky: {str(ex)[:200]}")
            try: schedule_li(key, s)
            except Exception as ex: log(f"ОШИБКА blotato LinkedIn: {str(ex)[:200]}")
        else:
            _save(s)
        try: bs_retry(key, s)                          # разовые повторы Bluesky — всегда на компьютере
        except Exception as ex: log(f"ОШИБКА blotato Bluesky повтор: {str(ex)[:200]}")
        try: side_retry(key, s)                        # 23.11.2026: разовая выкладка в X / Bluesky / LinkedIn
        except Exception as ex: log(f"ОШИБКА blotato повтор соцсетей: {str(ex)[:200]}")
        try: schedule_text(key, s)
        except Exception as ex: log(f"ОШИБКА blotato текст-посты: {str(ex)[:200]}")
        try: check_text(key, s)
        except Exception as ex: log(f"blotato проверка текст-постов: {str(ex)[:150]}")
        try: move(key, s)
        except Exception as ex: log(f"ОШИБКА blotato перенос: {str(ex)[:200]}")
        try: check(key, s)
        except Exception as ex: log(f"blotato проверка: {str(ex)[:150]}")
        try: archive(s)
        except Exception as ex: log(f"blotato архив: {str(ex)[:150]}")
        try: _tidy_done()
        except Exception as ex: log(f"blotato раскладка по месяцам: {str(ex)[:150]}")
    finally:
        LOCK.unlink(missing_ok=True)

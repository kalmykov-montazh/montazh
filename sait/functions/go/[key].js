import { hotelSearchUrl } from '../../_kg/hotel-link.js'; // 20.12.2026
import { chistaya } from '../../_kg/zashchita.js';
import { bump } from '../../_kg/count.js'; // 11.12.2026: считаем только живых людей
// /go/<ключ> — «скачать без Telegram»: считаем и отдаём PDF.
const GUIDES = {
  chek:     { slug: 'chek-list-arenda' },
  chekua:   { slug: 'chek-list-arenda-ua' },
  shtrafy:  { slug: 'shtrafy-v-ispanii', title: 'Штрафы в Испании: 15 самых частых для приезжих', rent: false },
  vnzh:     { slug: 'vnzh-posle-vremennoy-zashchity', title: 'Временная защита → ВНЖ на 4 года', rent: false },
  oshibki:  { slug: 'oshibki-perehod-s-zashchity-na-vnzh' },
  oshibkiua: { slug: 'oshibki-perehod-s-zashchity-na-vnzh-ua' },
  // 22.12.2026: украинские шпаргалки и чек-лист на английском и испанском (sait/gaidy, tools/shpargalki_pdf.py)
  shtrafyua: { slug: 'shtrafy-v-ispanii-ua' },
  vnzhua: { slug: 'vnzh-posle-vremennoy-zashchity-ua' },
  lovushkiua: { slug: 'lovushki-arendy-v-ispanii-ua' },
  otkazyua: { slug: 'pochemu-slozhno-snyat-kvartiru-v-ispanii-ua' },
  klimatua: { slug: 'gde-zhit-v-ispanii-klimat-i-arenda-ua' },
  cheken: { slug: 'rental-checklist-spain-en' },
  chekes: { slug: 'checklist-alquiler-es' },
  lovushki: { slug: 'lovushki-arendy-v-ispanii', title: 'Аренда в Испании: 17 ловушек и мошенничеств', rent: true },
  otkazy:   { slug: 'pochemu-slozhno-snyat-kvartiru-v-ispanii', title: 'Как снять квартиру в Испании: 7 причин отказов', rent: true },
  klimat:   { slug: 'gde-zhit-v-ispanii-klimat-i-arenda', title: 'Где жить в Испании: климат и аренда по регионам', rent: true },
};
chistaya(GUIDES); // без служебных имён JavaScript
// 22.11.2026: короткие ссылки на услуги для постов и каналов — kalmykovgroup.com/go/<услуга>. Партнёра меняем здесь, старые посты не трогаем
// WhatsApp Евгения с подставленным текстом
const WA = t => 'https://wa.me/34624916605?text=' + encodeURIComponent(t);
// 22.12.2026: снятые партнёры. Пишет reklama/reklama.py snyat: ключ → на что вести старые ссылки ('' — каталог специалистов)
const SNYATO = {
  'vpechatleniya': 'podarok', // снято 24.12.2026
};
chistaya(SNYATO); // без служебных имён JavaScript
const SERVICES = {
  'nubbon': 'https://addrevenue.io/t?a=988812&c=3472925', // 31.12.2026 reklama.py
  'delonghi': 'https://clk.tradedoubler.com/click?p=305877&a=3512101', // 29.12.2026 reklama.py
  osushitel: 'https://clk.tradedoubler.com/click?p=305877&a=3512101&url=https%3A%2F%2Fwww.delonghi.com%2Fes-es%2Fc%2Fmas-electrodomesticos%2Fconfort%2Ftratamiento-del-aire%2Fdeshumidificadores', // 29.12.2026 De'Longhi ES, раздел осушителей (Tradedoubler)
  avto: 'https://www.discovercars.com/?a_aid=kalmykovgroup',
  bilety: 'https://kalmykovgroup.com/go/tp/aviasales/Y9TqwkLa?erid=2VtzqvviSsy',
  oteli: 'https://hotels.kalmykovgroup.com/?language=ru&currency=EUR',   // 17.12.2026: наш сайт бронирования; было Trip.com. Обработка с меткой — выше в onRequestGet
  esim: 'https://kalmykovgroup.com/go/tp/yesim/PINKVK34?erid=2VtzqvYUdeo',
  // 29.12.2026 (Евгений): главный по компенсациям теперь AirHelp, язык ставит naYazyke; Compensair второй карточкой на страницах и по /go/compensair
  // С 01.04.2027 ставка AirHelp снова ниже, тогда сравнить ещё раз
  kompensaciya: 'https://tp.media/r?campaign_id=120&marker=809770&p=9139&trs=604874&u=https%3A%2F%2Fwww.airhelp.com.ru%2F&erid=2VtzqvkLXuZ',
  compensair: 'https://kalmykovgroup.com/go/tp/compensair/lAi8i3Do?erid=2VtzqvygRSf',
  // 02.12.2026 (Евгений): автобусы НЕ ставим нигде (Unitiki открывает Москву), пока не договоримся с нормальным европейским перевозчиком (KLR Bus, FlixBus) — тогда вернуть. Старые посты со ссылкой /go/avtobus пока ведут на авиабилеты; был Unitiki: https://kalmykovgroup.com/go/tp/unitiki/AsxlAvk3?erid=2VtzqvWzeNT
  avtobus: 'https://kalmykovgroup.com/go/tp/aviasales/Y9TqwkLa?erid=2VtzqvviSsy',
  transfer: 'https://kalmykovgroup.com/go/tp/kiwitaxi/MxN3zjHJ?erid=2VtzqvZxcw9',
  ekskursii: 'https://kalmykovgroup.com/go/tp/tripster/tejFlUxc?erid=2Vtzqw2eQ1M',
  bagazh: 'https://kalmykovgroup.com/go/tp/radicalstorage/fQvALFGI?erid=2VtzqvuETbd',
  muzei: 'https://kalmykovgroup.com/go/tp/getyourguide/uFPhTm0U?erid=2VtzqwNw26b',
  strahovka: 'https://kalmykovgroup.com/strahovka/',
  amazon: 'https://www.amazon.es/shop/kalmykov.rieltor.valencia',
  amazones: 'https://www.amazon.es/?tag=kalmykovgroup-21',          // 10.12.2026: просто Amazon Испании (плашка на главной, Евгений)
  amazonofertas: 'https://www.amazon.es/deals?tag=kalmykovgroup-21', // 10.12.2026: скидки дня на Amazon   // 06.12.2026: витрина Amazon Influencer
  v16: 'https://www.amazon.es/s?k=baliza+v16+homologada+dgt&tag=kalmykovgroup-21', // 08.12.2026: балисы V16 под роликами про маячок (Евгений)
  yuristy: 'https://kalmykovgroup.com/yuristy/',   // 26.11.2026: юристы-партнёры (Алина, ProSpain)
  // 01.01.2027 (Евгений: перелив из Threads, X и Bluesky в Telegram): каналы через сайт, чтобы видеть нажатия по ?src=th|x|bs
  novosti: 'https://t.me/ispaniya_zakony',
  ekonomika: 'https://t.me/ispaniya_ekonomika',
  osushitelamz: 'https://www.amazon.es/s?k=deshumidificador+casa+silencioso&tag=kalmykovgroup-21', // 01.01.2027: Amazon по сезону под текстами (robot/blotato.py, _AMAZON_SEZON)
  ventilyator: 'https://www.amazon.es/s?k=ventilador+silencioso+dormitorio&tag=kalmykovgroup-21',
  pauerbank: 'https://www.amazon.es/s?k=bateria+externa+carga+rapida&tag=kalmykovgroup-21',
  sait: 'https://kalmykovgroup.com/', // 28.12.2026: сторис «Открыть сайт», метка ig-s11
  poezdki: 'https://kalmykovgroup.com/poezdki/',
  // 28.11.2026: Simbye eSIM через Awin (20%, промокод KALMYKOV −15%, засчитывается и без клика), HelloSafe — страховка в поездку (Awin)
  // 06.12.2026: Addrevenue (канал сайта 3472925, работают на всех языках): питомцы, страховка в поездку, eSIM, английский онлайн, музей восковых фигур Барселоны
  petplan: 'https://addrevenue.io/t?a=986089&c=3472925&l=561',
  petgood: 'https://addrevenue.io/t?a=985509&c=3472925',
  fit2trip: 'https://addrevenue.io/t?a=987640&c=3472925',
  amigo: 'https://addrevenue.io/t?a=987928&c=3472925',
  talkual: 'https://addrevenue.io/t?a=987553&c=3472925',
  vosk: 'https://addrevenue.io/t?a=987700&c=3472925',
  // 07.12.2026: Addrevenue, одобрены сразу — подарки к праздникам, поездки, пароли
  vino: 'https://addrevenue.io/t?a=987247&c=3472925',
  chay: 'https://addrevenue.io/t?a=988574&c=3472925',
  podarok: 'https://addrevenue.io/t?a=988661&c=3472925',
  vpechatleniya: 'https://addrevenue.io/t?a=985583&c=3472925',
  kemping: 'https://addrevenue.io/t?a=986005&c=3472925',
  nordpass: 'https://addrevenue.io/t?a=984738&c=3472925',
  // 18.12.2026: Blotato (автопостинг). Одобрен 18.12 21:01, наша партнёрская ссылка из кабинета blotato.tolt.io (вход hola@). Только статья на сайте, в круг рекламы НЕ ставить
  blotato: 'https://blotato.com/?ref=ievgen',
  // 07.12.2026 вечер: Vixxar (Addrevenue, одобрен на всех 6 площадках) — веганская косметика и подарочные наборы, доставка по Европе
  kosmetika: 'https://addrevenue.io/t?a=988331&c=3472925',
  // 09.12.2026: Addrevenue одобрил сразу. Gshopper — техника Xiaomi, OPPO, гаджеты, 5 %, с 02.01.2027 только 2 %, поэтому на сайте последний; Newchic — одежда, обувь, дом, 20 %, кука 45 дней, рынок ES
  tehnika: 'https://addrevenue.io/t?a=988135&c=3472925',
  odezhda: 'https://addrevenue.io/t?a=984764&c=3472925',
  // 08.12.2026: AliExpress через CJ (CID 7711902). Диплинков на любой товар CJ не даёт — только готовые ссылки AliExpress (id после 101952002-).
  // Кука 3 дня: что человек купит за 3 дня после перехода, засчитывается нам. 8 % — аксессуары к телефонам, дом и сад, одежда, детское; 6 % прочее; 2 % техника
  // 10.12.2026: Tradedoubler (site 3512101) одобрил. Direct Ferries ES 0,5–4 % (паромы: Балеары, Марокко, Италия, Канары);
  // Minspira 8 % (лампы и свет для дома); Resuinsa Home 10 % (постельное, полотенца, текстиль для дома)
  paromy: 'https://clk.tradedoubler.com/click?p=327261&a=3512101&g=25884648',
  lampy: 'https://clk.tradedoubler.com/click?p=392618&a=3512101&g=26093538',
  tekstil: 'https://clk.tradedoubler.com/click?p=402671&a=3512101&g=26197174',
  // 10.12.2026: Awin одобрил ALLPOWERS ES — зарядные станции, пауэрбанки, солнечные панели; 5 %, кука 30 дней (проверено в Chrome Евгения → iallpowers.es)
  zaryad: 'https://www.awin1.com/cread.php?awinmid=107468&awinaffid=3169689&clickref=go',
  honor: 'https://www.awin1.com/cread.php?awinmid=28527&awinaffid=3169689&clickref=go', // 21.12.2026 HONOR ES (Awin), одобрен: 5 % с продажи, кука 30 дней. Нельзя: платная реклама по слову Honor, менять тексты их акций
  // 10.12.2026 вечер: Tradedoubler (site 3512101) одобрил пачку, ссылки p+a без баннера (проверено в Chrome Евгения, Avast пропускает)
  axa: 'https://clk.tradedoubler.com/click?p=343758&a=3512101',          // AXA — страховка в поездку
  iati: 'https://clk.tradedoubler.com/click?p=403039&a=3512101',         // IATI Seguros — страховка в поездку (ES)
  iatiglobal: 'https://clk.tradedoubler.com/click?p=403043&a=3512101',   // IATI Insurance — то же на английском
  destinia: 'https://clk.tradedoubler.com/click?p=17509&a=3512101',      // Destinia — отели, перелёты, пакеты
  ferryhopper: 'https://clk.tradedoubler.com/click?p=377714&a=3512101',  // Ferryhopper — паромы
  gocity: 'https://clk.tradedoubler.com/click?p=383652&a=3512101',       // Go City — городские карты музеев
  trainline: 'https://clk.tradedoubler.com/click?p=374691&a=3512101',    // Trainline — поезда по Европе
  saily: 'https://clk.tradedoubler.com/click?p=391440&a=3512101',        // Saily — eSIM от Nord
  uphone: 'https://addrevenue.io/t?a=988815&c=3472925',                   // 17.12.2026 uPhone — eSIM для 200+ стран (Addrevenue, одобрен на всех 6 площадках), 10 % с покупки
  ecoflow: 'https://clk.tradedoubler.com/click?p=361163&a=3512101',      // EcoFlow — зарядные станции
  electrolux: 'https://clk.tradedoubler.com/click?p=396967&a=3512101',   // Electrolux — бытовая техника
  philips: 'https://clk.tradedoubler.com/click?p=402068&a=3512101',      // Philips — техника для дома, аэрогрили
  rowenta: 'https://clk.tradedoubler.com/click?p=331320&a=3512101',      // Rowenta — пылесосы, утюги
  tefal: 'https://clk.tradedoubler.com/click?p=331322&a=3512101',        // Tefal — сковородки, кухня
  ohgar: 'https://clk.tradedoubler.com/click?p=321024&a=3512101',        // Oh'Gar — посуда и всё для кухни
  tiendanimal: 'https://clk.tradedoubler.com/click?p=306110&a=3512101',  // Tiendanimal — всё для питомцев
  audible: 'https://clk.tradedoubler.com/click?p=364989&a=3512101',      // Audible — аудиокниги
  planb: 'https://www.awin1.com/cread.php?awinmid=131403&awinaffid=3169689&clickref=go', // 11.12.2026 Plan B Rentals (Awin): путешественник пишет поездку и бюджет, хозяева предлагают жильё; 200 $ за хозяина, 5 $ за путешественника, кука 180 дней
  preply: 'https://clk.tradedoubler.com/click?p=409063&a=3512101',       // 11.12.2026 Preply — онлайн-репетиторы, 7 $ за пробный урок, 35 $ за подписку
  moulinex: 'https://clk.tradedoubler.com/click?p=331314&a=3512101',     // 11.12.2026 Moulinex ES (Tradedoubler) — кухонная техника, кофеварки, аэрогрили
  // 14.12.2026 Webgains (сеть одобрила 14.12, площадка 1753132; домен ikhnaie.me — их обход блокировщиков, проверено в Chrome Евгения)
  tui: 'https://assets.ikhnaie.me/click.html?wgcampaignid=1753132&wgprogramid=307403', // TUI Musement ES — экскурсии, билеты, активности по всему миру, 7,5–16 %, кука 30 дней
  wattcycle: 'https://assets.ikhnaie.me/click.html?wgcampaignid=1753132&wgprogramid=310492', // WattCycle — аккумуляторы LiFePO4 для дома (свет при отключениях), автодома, лодки, солнечные панели; 6 %, кука 30 дней, средний чек ~580 €
  expondo: 'https://assets.ikhnaie.me/click.html?wgcampaignid=1753132&wgprogramid=301530', // 28.12.2026 Expondo ES — оборудование для кафе, мастерских, салонов; 7 %, кука 30 дней. Нельзя: платная реклама на их сайт, сравнение цен (CSS), ремаркетинг
  corsica: 'https://assets.ikhnaie.me/click.html?wgcampaignid=1753132&wgprogramid=309954', // 28.12.2026 Corsica Ferries ES — паромы Балеары, Корсика, Сардиния, Тулон; 2–5 %, кука 3 дня. Нельзя: платная реклама по их имени
  aliwg: 'https://assets.ikhnaie.me/click.html?wgcampaignid=1753132&wgprogramid=9289', // AliExpress через Webgains: 5 %, кука 30 дней (в CJ кука 3 дня) — главная AliExpress
  // 16.12.2026: Amazon — коды для аудитории до 20.12.2026 23:59 (ANKER10 −10 % Anker, ESMEDICUBE15 −15 % Medicube), код подставляется по ?src=
  anker: 'https://www.amazon.es/b?node=225232787031&tag=kalmykovgroup-21',
  medicube: 'https://www.amazon.es/b?node=225007700031&tag=kalmykovgroup-21',
  amazonpodarki: 'https://www.amazon.es/events/lmg/2?tag=kalmykovgroup-21',
  // 16.12.2026: Iberdrola (Tradedoubler 405543, одобрен 15.12) — свет и газ, 70 € за договор, кука 45 дней, отмен 3 %, платный поиск запрещён
  iberdrola: 'https://clk.tradedoubler.com/click?p=405543&a=3512101',
  // 16.12.2026: Fortuna Digital (Addrevenue 988265, одобрены все 6 площадок 16.12) — ключи к играм Steam/Epic/GOG, 5 %, кука 45 дней
  igry: 'https://addrevenue.io/t?a=988265&c=3472925',
  maikai: 'https://addrevenue.io/t?a=988851&c=3472925', // 14.12.2026 Maikai Pets (Addrevenue, одобрен 14.12): лакомства, добавки, уход для собак и кошек, 10 %; реклама по бренду в Google/Bing НЕЛЬЗЯ
  dropply: 'https://addrevenue.io/t?a=988855&c=3472925', // 13.12.2026 Dropply (Addrevenue, одобрен сразу): протеин, креатин, витамины, 8 %, кука 45 дней, промокоды и скидки от их имени НЕЛЬЗЯ
  soll: 'https://addrevenue.io/t?a=988722&c=3472925', // 12.12.2026 Söll (Addrevenue, одобрен сразу): одежда для лыж и сноуборда, 7 %, кука 45 дней
  sailo: 'https://www.awin1.com/cread.php?awinmid=92667&awinaffid=3169689&clickref=go', // 11.12.2026 SAILO (Awin, приглашение принято): аренда лодок и яхт в 50+ странах, до 5 %, кука 60 дней, средний чек ~1600 $
  raisin: 'https://clk.tradedoubler.com/click?p=282479&a=3512101',       // 11.12.2026 Raisin — вклады в банках ЕС, 80 € за счёт от 5000 €
  // 10.12.2026 вечер: Addrevenue — Sangean (радиоприёмники, в том числе на батарейках и с ручной зарядкой)
  radio: 'https://addrevenue.io/t?a=988315&c=3472925',
  // 10.12.2026 вечер: CJ — NOTINO.es (духи и косметика), диплинк CJ (проверено в Chrome: notino.es с cjevent)
  notino: 'https://www.anrdoezrs.net/links/101952002/type/dlg/https://www.notino.es/',
  ali: 'https://assets.ikhnaie.me/click.html?wgcampaignid=1753132&wgprogramid=9289', // 14.12.2026: главная AliExpress теперь через Webgains (кука 30 дней вместо 3 в CJ); было CJ click-101952002-17242061
  alinovym: 'https://www.anrdoezrs.net/click-101952002-17242065',       // скидки новичкам до 70 % (без срока)
  alisklad: 'https://www.anrdoezrs.net/click-101952002-17242118',       // со склада в Испании (Local Shipping), быстрая доставка
  alidom: 'https://www.anrdoezrs.net/click-101952002-17242063',         // дом и мебель
  aliavto: 'https://www.anrdoezrs.net/click-101952002-17242069',        // автотовары
  alitech: 'https://www.anrdoezrs.net/click-101952002-17242082',        // телефоны, аксессуары, электроника
  alirasprodazha: 'https://assets.ikhnaie.me/click.html?wgcampaignid=1753132&wgprogramid=9289', // 28.12.2026: через Webgains, кука 30 дней (в CJ было 3 дня, click-101952002-17242131)
  // 07.12.2026: Rentcarla (Addrevenue, 12 % частичная оплата / 5 % полная) — только в статьи-сравнения проката, главный прокат остаётся DiscoverCars (/go/avto)
  rentcarla: 'https://addrevenue.io/t?a=988475&c=3472925',
  // 07.12.2026: English Army — духи, украшения и одежда известных марок (10 %), это не английский язык, только в товарные статьи
  englisharmy: 'https://addrevenue.io/t?a=987903&c=3472925',
  // 06.12.2026: VPN через CJ (одобрены сразу): NordVPN 40%, Surfshark 40%, HideMy.name 25% с продажи. /go/vpn — основной (NordVPN)
  vpn: 'https://www.tkqlhce.com/click-101952002-15545954',
  nordvpn: 'https://www.tkqlhce.com/click-101952002-15545954',
  surfshark: 'https://www.dpbolvw.net/click-101952002-15438560',
  hidemy: 'https://www.tkqlhce.com/click-101952002-15618461',
  simbye: 'https://www.awin1.com/cread.php?awinmid=107814&awinaffid=3169689&clickref=go&ued=https%3A%2F%2Fsimbye.com%2Fdiscount%2FKALMYKOV',
  // 01.01.2027 (Евгений): временно IATI, сайт AXA блокирует Avast (URL:Blacklist). Разблокируют — вернуть p=343758
  'strahovka-poezdka': 'https://clk.tradedoubler.com/click?p=403039&a=3512101', // 11.12.2026 02:00 Евгений: главная страховка в поездку — AXA (10 %, кука 30 дней; у IATI кука 7 дней), IATI вторая кнопка
  // 02.12.2026 (решение Евгения): весь большой круг рекламы под постами каналов (sait/_kg/ads.js). Поездки — партнёрские ссылки Travelpayouts.
  tiqets: 'https://kalmykovgroup.com/go/tp/tiqets/jCDU7hSV?erid=2VtzqvcvbVq',
  audiogid: 'https://kalmykovgroup.com/go/tp/wegotrip/c3P0dkTd?erid=2VtzqvrGV2w',
  sputnik: 'https://kalmykovgroup.com/go/tp/sputnik8/Ynxcbe82?erid=2Vtzqw76MrP',
  vio: 'https://hotels.kalmykovgroup.com/?language=ru&currency=EUR',   // 17.12.2026: Vio убран, старые посты ведут на наш сайт бронирования
  airalo: 'https://kalmykovgroup.com/go/tp/airalo/VEBEeOcy?erid=2VtzqveQanB',
  economybookings: 'https://kalmykovgroup.com/go/tp/economybookings/P0O35S8l',
  qeeq: 'https://kalmykovgroup.com/go/tp/qeeq/0lb2IDVw?erid=2VtzqvpnVkb',
  autoeurope: 'https://kalmykovgroup.com/go/tp/autoeurope/JZXJeunA?erid=2VtzqvskUKH',
  getrentacar: 'https://kalmykovgroup.com/go/tp/getrentacar/Dqsx6PVW?erid=2VtzqvirYdD',
  welcome: 'https://kalmykovgroup.com/go/tp/_/JMVdf3FU?erid=2VtzqvbScDV',
  aviaapp: 'https://kalmykovgroup.com/go/tp/aviasales/A5JgFzoU?erid=2VtzqvviSsy',
  // Партнёры, у которых ещё нет своей кнопки, — пока WhatsApp Евгения с готовым текстом (он передаёт вручную).
  // Появится контакт партнёра — заменить адрес здесь, все старые посты сами поведут к нему
  ipoteka: 'https://kalmykovgroup.com/ipoteka/',   // 02.12.2026: форма Максима (Harbor One), заявки в его таблицу и бот
  rastamozhka: 'https://kalmykovgroup.com/rastamozhka/', // 03.12.2026: форма Дмитрия Поплавского, заявки АВТ-N в его таблицу и бот
  investory: WA('Здравствуйте! Интересуют квартиры с жильцами и с торгов для инвестиций'), // Макс Белявский
  oae: 'https://kalmykovgroup.com/oae/', // 13.12.2026: форма Яны, заявки ОАЭ-N в её таблицу и бот
  mebel: 'https://kalmykovgroup.com/mebel/', // 13.12.2026: форма Владимира Гоя, заявки МЕБ-N в его таблицу и бот
  remont: WA('Здравствуйте! Интересует ремонт под ключ'),
  kondicionery: 'https://kalmykovgroup.com/kondicionery/', // 16.12.2026: форма Антона (AIR-SERVICE), заявки КОН-N в его таблицу и бот; раньше — прямой wa.me с «Kalmykov Group» в тексте
  legalizaciya: 'https://kalmykovgroup.com/perevod-deneg/', // 13.12.2026: форма Даниила, заявки ДЕН-N в его таблицу и бот
  perevod: 'https://kalmykovgroup.com/perevod-deneg/',
  zhile: 'https://kalmykovgroup.com/zhile/', // 21.12.2026: снять, сдать, купить, продать — Сергей, заявки АР-N
  'arenda-s': 'https://kalmykovgroup.com/zhile/?src=lichka', // s = Сергей, ссылка для лички. Позже 'arenda-t' — Толик (Анатолий): своя запись в partners.js, свой номер и таблица
  arenda: 'https://kalmykovgroup.com/zhile/?src=lichka', // первая ссылка на Сергея, уже разослана людям — не убирать
  avtotur: 'https://kalmykovgroup.com/avtotur/', // 28.12.2026: автотуры за машинами, Александр (Малага), заявки ТУР-N
  perevodchik: 'https://kalmykovgroup.com/perevodchik/', // 28.12.2026: перевод и сопровождение, Анастасия, заявки ПЕР-N
  diplom: 'https://kalmykovgroup.com/diplom/', // 28.12.2026: помощь с омологацией диплома, Анастасия, заявки ДИП-N
  upravlenie: 'https://kalmykovgroup.com/upravlenie/', // 13.12.2026: форма Сергея и Кристины, заявки УПР-N в их таблицу и бот
  razbor: WA('Здравствуйте! Нужен разбор договора'),
  bbva: 'https://kalmykovgroup.com/specialisty/', // 13.12.2026: BBVA снят с главной, код в каталоге
  montazh: 'https://kalmykovgroup.com/montazh/',   // приложение для монтажа (Accio), реферальный код на странице
  // 06.12.2026: языковые школы — у каждой своя страница с формой; метка ?src= уходит в заявку школы (столбец «Откуда»)
  espanole: 'https://kalmykovgroup.com/shkoly/espanole/',
  aip: 'https://kalmykovgroup.com/shkoly/aip/',
  euroace: 'https://kalmykovgroup.com/shkoly/euroace/',
  shkoly: 'https://kalmykovgroup.com/shkoly/',
  god: 'https://kalmykovgroup.com/god-v-ispanii/', // 01.01.2027: «Год в Испании», расчёт и заявка в школу
  cheklist: 'https://t.me/kalmykov_spain_bot?start=chek_kanal',
  // 04.12.2026: вебинар ProSpain 15.12.2026 (налоги и ВНЖ), реферальная ссылка Евгения
  vebinar: 'https://prospainconsult.com/tax?utm_source=kalmykov-realty&utm_term=webinar_15.12.2026_tax',
  // 22.11.2026: платные гайды — своя ссылка на каждый язык, счётчик переходов go:gaid-<язык> в KV.
  // Пока гайды не продаются (до автономо) — ведут на страницы «скоро». Со страницей оплаты — заменить адрес здесь;
  // в платёжке тоже держать отдельный товар/цену на каждый язык, чтобы продажи считались по языкам.
  'gaid-ru': 'https://kalmykovgroup.com/gaidy/',
  'gaid-ua': 'https://kalmykovgroup.com/gaidy/',
  'gaid-es': 'https://kalmykovgroup.com/es/guias/nacionalidad-espanola-2-anos-latinoamericanos',
  'gaid-en': 'https://kalmykovgroup.com/en/guides/',
};
chistaya(SERVICES); // без служебных имён JavaScript
const SITE = 'https://kalmykovgroup.com';
// 29.11.2026 (решение Евгения): откуда клик — ?src=<метка> (nov — канал новостей, ek — канал экономики и т. п.).
// Общий счётчик go:<ключ> как был, плюс отдельный go:<ключ>:<метка>
// 18.12.2026 («да» Евгения): наш поиск отелей и на EN/ES — язык по концу метки: siteen → en, sitees → es, stua → uk
export function otelUrl(id, ymd, n, lang = 'ru', now = new Date()) {
  const iso = d => d.toISOString().slice(0, 10), day = 864e5;
  let d = new Date(`20${ymd.slice(0, 2)}-${ymd.slice(2, 4)}-${ymd.slice(4)}T12:00:00Z`);
  if (isNaN(d) || iso(d) <= iso(now)) d = new Date(now.getTime() + 14 * day);
  n = n >= 1 && n <= 30 ? n : 2;
  return `https://hotels.kalmykovgroup.com/hotels/${id}?` + new URLSearchParams({ checkin: iso(d), checkout: iso(new Date(d.getTime() + n * day)), rooms: '1', adults: '2',
    occupancies: btoa(JSON.stringify([{ adults: 2, children: [] }])), language: lang, currency: 'EUR' });
}
const hotelLang = src => /ua$/.test(src) ? 'uk' : /en$/.test(src) ? 'en' : /es$/.test(src) ? 'es' : 'ru';
// 20.12.2026 (Евгений: «чтобы язык и ссылки соответствовали»): язык человека — по странице, с которой пришёл, иначе по концу метки (…ua, siteen, sitees).
// Наши страницы услуг открываем на этом языке, если такая версия есть; DiscoverCars — по-русски для RU/UA (украинской нет), /es для испанцев
function pageLang(request, src) {
  let p = ''; try { const u = new URL(request.headers.get('Referer') || ''); if (/(^|\.)kalmykovgroup\.(com|pages\.dev)$/.test(u.hostname)) p = u.pathname; } catch (e) {}
  if (/^\/en(\/|$)/.test(p)) return 'en';
  if (/^\/es(\/|$)/.test(p)) return 'es';
  if (/(^|\/)ua(\/|\.html|$)|-ua(\.html)?$/.test(p)) return 'uk';
  if (p) return 'ru';
  return /ua$/.test(src) ? 'uk' : /^(site|home|tick|katalog|page|main)_?en$/.test(src) ? 'en' : /^(site|home|tick|katalog|page|main)_?es$/.test(src) ? 'es' : 'ru';
}
const PAGE_LANG = {
  '/yuristy/': { uk: '/yuristy/ua', en: '/en/lawyers/', es: '/es/abogados/' }, '/ipoteka/': { uk: '/ipoteka/ua', en: '/en/mortgage/', es: '/es/hipoteca/' },
  '/strahovka/': { uk: '/strahovka/ua', en: '/en/insurance/', es: '/es/seguros/' }, '/poezdki/': { uk: '/poezdki/ua', en: '/en/travel/', es: '/es/viajes/' },
  '/god-v-ispanii/': { uk: '/god-v-ispanii/ua', en: '/en/year-in-spain/', es: '/es/un-ano-en-espana/' },
  '/shkoly/': { uk: '/shkoly/ua', en: '/en/schools/', es: '/es/escuelas/' },
  '/shkoly/espanole/': { uk: '/shkoly/espanole/ua', en: '/en/schools/espanole/', es: '/es/escuelas/espanole/' },
  '/shkoly/aip/': { uk: '/shkoly/aip/ua', en: '/en/schools/aip/', es: '/es/escuelas/aip/' },
  '/shkoly/euroace/': { uk: '/shkoly/euroace/ua', en: '/en/schools/euroace/', es: '/es/escuelas/euroace/' },
  '/rastamozhka/': { uk: '/rastamozhka/ua' }, '/oae/': { uk: '/oae/ua' }, '/mebel/': { uk: '/mebel/ua' }, '/kondicionery/': { uk: '/kondicionery/ua' },
  '/perevod-deneg/': { uk: '/perevod-deneg/ua' }, '/upravlenie/': { uk: '/upravlenie/ua' }, '/zhile/': { uk: '/zhile/ua' }, '/perevodchik/': { uk: '/perevodchik/ua' }, '/diplom/': { uk: '/diplom/ua' }, '/avtotur/': { uk: '/avtotur/ua' }, '/specialisty/': { uk: '/specialisty/ua' },
};
const WA_UA = { razbor: 'Добрий день! Потрібен розбір договору', remont: 'Добрий день! Цікавить ремонт під ключ', investory: 'Добрий день! Цікавлять квартири з мешканцями та з торгів для інвестицій' };
// Свой проект Travelpayouts у каждого языка: UA — русский проект 604874, EN 605856, ES 605857. Проверено в Chrome 29.12.2026
const AIRHELP = Object.assign(Object.create(null), {
  uk: 'https://tp.media/r?campaign_id=120&marker=809770&p=9139&trs=604874&u=https%3A%2F%2Fwww.airhelp.com%2Fua%2F&erid=2VtzqvkLXuZ',
  en: 'https://tp.media/r?campaign_id=120&marker=809770&p=9139&trs=605856&u=https%3A%2F%2Fwww.airhelp.com%2Fen%2F',
  es: 'https://tp.media/r?campaign_id=120&marker=809770&p=9139&trs=605857&u=https%3A%2F%2Fwww.airhelp.com%2Fes%2F' });
export function naYazyke(key, url, lang) {
  if (key === 'kompensaciya' && AIRHELP[lang]) return AIRHELP[lang];
  if (key === 'avto') return 'https://www.discovercars.com' + ({ en: '/', es: '/es/' }[lang] || '/ru') + '?a_aid=kalmykovgroup';
  if (lang === 'uk' && WA_UA[key]) return WA(WA_UA[key]);
  if (url.startsWith(SITE + '/')) { const t = PAGE_LANG[url.slice(SITE.length)]; if (t && t[lang]) return SITE + t[lang]; }
  return url;
}
export async function onRequestGet({ params, env, request, waitUntil }) {
  request = storisSet(request);
  if (Object.hasOwn(SNYATO, params.key)) {
    const src = (new URL(request.url).searchParams.get('src') || 'go').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 20) || 'go';
    return Response.redirect(SITE + (SNYATO[params.key] ? '/go/' + SNYATO[params.key] : '/specialisty/') + '?src=' + src, 302);
  }
  // 04.12.2026: платные гайды — в бот с меткой источника (?src=nov → start=buy-pervye_nov), счётчик go:<ключ> и go:<ключ>:<метка>
  const BUY = { priehal: 'pervye', 'arendagaid': 'arenda', videogaid: 'video', fallasgaid: 'fallas', pokupkagaid: 'pokupka', poiskgaid: 'poisk', hozyaingaid: 'hozyain', ispanskiygaid: 'ispanskiy', delegaid: 'dele', valenciagaid: 'valencia' }; chistaya(BUY); // 10.12.2026: +5 гайдов
  // 13.12.2026 (Евгений): шпаргалка «5 ошибок при переходе с защиты» — клик из рекламы ведёт НА САЙТ, на страницу шпаргалки (там бот, PDF и юристы)
  const FREE = { oshibki: '/gaidy/oshibki-perehod-s-zashchity-na-vnzh', oshibkiua: '/gaidy/oshibki-perehod-s-zashchity-na-vnzh-ua' }; chistaya(FREE);
  if (FREE[params.key]) {
    const src = (new URL(request.url).searchParams.get('src') || 'go').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 20) || 'go';
    waitUntil(bump(env, request, ['go:' + params.key, 'go:' + params.key + ':' + src]));
    const fk = pageLang(request, src) === 'uk' ? 'oshibkiua' : params.key; // 22.12.2026: с украинской страницы — украинская шпаргалка
    return Response.redirect(SITE + FREE[fk] + '?src=' + src, 302);
  }
  if (params.key === 'oshibki-pdf') { waitUntil(bump(env, request, ['dl:oshibki'])); return Response.redirect(SITE + '/gaidy/oshibki-perehod-s-zashchity-na-vnzh.pdf', 302); }
  if (BUY[params.key]) {
    const src = (new URL(request.url).searchParams.get('src') || 'go').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 20) || 'go';
    waitUntil(bump(env, request, ['go:' + params.key, 'go:' + params.key + ':' + src]));
    const us = pageLang(request, src) === 'uk' && !/ua$/.test(src) ? src + 'ua' : src; // 22.12.2026: с украинской страницы бот отвечает по-украински
    return Response.redirect(`https://t.me/kalmykov_spain_bot?start=buy-${BUY[params.key]}_${us}`, 302);
  }
  // 17.12.2026 (Евгений): отели везде ведут к нам — наш сайт бронирования hotels.kalmykovgroup.com (наценка 5 %) или подборка в боте.
  // Trip.com и Vio в каналах, постах и боте больше не ставим; старые посты с /go/oteli и /go/vio сами ведут сюда.
  // Каналы и соцсети → подборка 3 отелей в боте (метка hotel_<сеть>), бот, сайт и без метки → сразу поиск на нашем сайте.
  // 18.12.2026: «Мои сроки» в боте (5 лет для ПМЖ, TIE, ITV, аренда и напоминания)
  if (params.key === 'sroki' || params.key === 'sroki5') {
    const src = (new URL(request.url).searchParams.get('src') || 'go').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 20) || 'go';
    waitUntil(bump(env, request, ['go:sroki', 'go:sroki:' + src]));
    return Response.redirect('https://t.me/kalmykov_spain_bot?start=sroki' + (pageLang(request, src) === 'uk' ? 'ua' : '') + (params.key === 'sroki5' ? '-z' : '') + '_' + src, 302);
  }
  // 28.12.2026: игра «Правда или миф» в боте
  if (params.key === 'mif') {
    const src = (new URL(request.url).searchParams.get('src') || 'go').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 20) || 'go';
    waitUntil(bump(env, request, ['go:mif', 'go:mif:' + src]));
    return Response.redirect('https://t.me/kalmykov_spain_bot?start=mif' + (pageLang(request, src) === 'uk' ? 'ua' : '') + '_' + src, 302);
  }
  // 18.12.2026 (Евгений: «Фальяс продаём уже сейчас»): /go/falyas — отели в Валенсии сразу на 15–20 марта 2027. Соцсети → подборка в боте, сайт → наш поиск с датами
  if (params.key === 'falyas') {
    const src = (new URL(request.url).searchParams.get('src') || '').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 20);
    waitUntil(bump(env, request, src ? ['go:falyas', 'go:falyas:' + src] : ['go:falyas']));
    const net = netOf(src);
    if (net) return Response.redirect('https://t.me/kalmykov_spain_bot?start=hotel-fallas_' + (src.startsWith('fbp') ? src : net), 302);
    const lang = hotelLang(src);
    return Response.redirect('https://hotels.kalmykovgroup.com/hotels?placeId=ChIJb7Dv8ExPYA0ROR1_HwFRo7Q&name=Valencia&checkin=2027-03-15&checkout=2027-03-20&rooms=1&adults=2&occupancies=W3siYWR1bHRzIjoyLCJjaGlsZHJlbiI6W119XQ%3D%3D&language=' + lang + '&currency=EUR', 302);
  }
  // 29.12.2026 (Евгений: посты «один отель, две цены» 2 раза в неделю): /go/otel-<код отеля>-<ГГММДД заезда>-<ночей>?src=<метка>
  // открывает СРАЗУ этот отель на эти даты, из соцсетей тоже (не бот). Дата прошла — тот же отель через 2 недели. Вписывать сюда ничего не нужно.
  const ot = /^otel-(lp[0-9a-f]{3,12})-(\d{6})-(\d{1,2})$/.exec(params.key);
  if (ot) {
    const src = (new URL(request.url).searchParams.get('src') || '').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 20);
    waitUntil(bump(env, request, src ? ['go:otel', 'go:otel:' + src] : ['go:otel']));
    return Response.redirect(otelUrl(ot[1], ot[2], +ot[3], hotelLang(src)), 302);
  }
  if (params.key === 'oteli' || params.key === 'vio') {
    const src = (new URL(request.url).searchParams.get('src') || '').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 20);
    waitUntil(bump(env, request, src ? ['go:oteli', 'go:oteli:' + src] : ['go:oteli']));
    const net = netOf(src);
    if (net) return Response.redirect('https://t.me/kalmykov_spain_bot?start=hotel_' + (src.startsWith('fbp') ? src : net), 302);
    // 20.12.2026: сразу поиск с городом и датами по теме статьи, а не пустая главная
    const q = new URL(request.url).searchParams;
    return Response.redirect(hotelSearchUrl({ referer: request.headers.get('Referer') || '', lang: hotelLang(src), g: (q.get('g') || '').toLowerCase(), n: parseInt(q.get('n'), 10) || 0 }), 302);
  }
  // 21.12.2026 (Евгений: анонсы лонгов в каналах): /go/yt-<ID ролика>?src=<канал> — считаем переходы из Telegram на YouTube.
  // Метки: nov — канал новостей, ek — экономика, kripto — «Всё о крипте и рынках». Новый ролик сюда вписывать НЕ нужно, берётся ID из ссылки.
  // Счётчики: go:yt-<ID> и go:yt-<ID>:<метка>. Посмотреть — /video в боте @kalmykov_spain_bot
  const yt = /^yt-([A-Za-z0-9_-]{11})$/.exec(params.key);
  if (yt) {
    const src = (new URL(request.url).searchParams.get('src') || '').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 20);
    waitUntil(bump(env, request, src ? ['go:' + params.key, 'go:' + params.key + ':' + src] : ['go:' + params.key]));
    return Response.redirect('https://www.youtube.com/watch?v=' + yt[1], 302);
  }
  if (SERVICES[params.key]) {
    const meta = (new URL(request.url).searchParams.get('src') || '').toLowerCase();
    const adres = naYazyke(params.key, SERVICES[params.key], pageLang(request, meta));
    { const src = (new URL(request.url).searchParams.get('src') || '').toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 20);
      waitUntil(bump(env, request, src ? ['go:' + params.key, 'go:' + params.key + ':' + src] : ['go:' + params.key])); }
    // 06.12.2026: школам передаём метку источника (nov → tgnews, ek → tgeko), чтобы в заявке было видно, откуда человек
    if (/^(espanole|aip|euroace|shkoly)$/.test(params.key)) {
      const raw = (new URL(request.url).searchParams.get('src') || 'go').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 20) || 'go';
      const src = ({ nov: 'tgnews', ek: 'tgeko' })[raw] || raw;
      return Response.redirect(adres + '?src=' + src, 302);
    }
    // 16.12.2026: Amazon — отдельный код отслеживания на каждую соцсеть (созданы в кабинете 16.12), чтобы в отчёте Amazon было видно, откуда покупка.
    // Без метки или с незнакомой — основной kalmykovgroup-21.
    if (SERVICES[params.key].includes('tag=kalmykovgroup-21')) {
      const s2 = (new URL(request.url).searchParams.get('src') || '').toLowerCase();
      const t = amazonTag(s2);
      return Response.redirect(SERVICES[params.key].replace('tag=kalmykovgroup-21', 'tag=' + t), 302);
    }
    // 20.12.2026: билет с живой ценой — сразу поиск этого рейса на эту дату (дата прошла — обычная главная)
    if (params.key === 'bilety') {
      const q = new URL(request.url).searchParams, r = q.get('r') || '', d = q.get('d') || '';
      if (/^[A-Z]{3}\d{4}[A-Z]{3}1$/.test(r) && Date.parse(d) > Date.now()) return Response.redirect(SERVICES.bilety + '&r=' + r, 302);
    }
    return Response.redirect(withTag(adres, (new URL(request.url).searchParams.get('src') || '').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 20)), 302);
  }
  const g = GUIDES[params.key];
  if (!g) return Response.redirect('https://kalmykovgroup.com/gaidy/', 302);
  waitUntil(bump(env, request, ['dl:' + params.key]));
  return Response.redirect(`https://kalmykovgroup.com/gaidy/${g.slug}.pdf`, 302);
}

// 23.12.2026 (да Евгения): сторис из Instagram сама уходит в Facebook с той же ссылкой ?src=ig-s04.
// Где нажали, видно по приложению или Referer. Нажали в Facebook — метка становится fb-s04, дальше всё считается отдельно.
export function storisSet(request) {
  const u = new URL(request.url), src = (u.searchParams.get('src') || '').toLowerCase();
  if (!/^ig-(s\d+|stories)$/.test(src)) return request;
  const ua = request.headers.get('User-Agent') || '';
  let h = ''; try { h = new URL(request.headers.get('Referer') || '').hostname; } catch (e) { /* пусто */ }
  if (/Instagram/i.test(ua) || /(^|\.)instagram\.com$/.test(h)) return request;
  if (!/FBAN|FBAV|FB_IAB|FBIOS/.test(ua) && !/(^|\.)(facebook\.com|fb\.com|messenger\.com)$/.test(h)) return request;
  u.searchParams.set('src', 'fb' + src.slice(2));
  return new Request(u.toString(), request);
}
// 18.12.2026: откуда клик. Посты Facebook несут свою метку fbp<ММДД><буква> (ставит робот textposts.py), старая общая — fbpost
function netOf(src) {
  if (/^fbp/.test(src)) return 'fb';
  const st = /^(ig|fb)(?:s\d+|stories|kanal)$/.exec(src); if (st) return st[1]; // 23.12.2026: сторис и каналы «Третий раз с нуля»
  return { nov: 'tg', ek: 'tg', tgnews: 'tg', tgeko: 'tg', tg: 'tg', fb: 'fb', fbg: 'fb', yt: 'yt', ig: 'ig', tt: 'tt', th: 'th', fbk: 'fb', ytk: 'yt', thk: 'th' }[src]; // …k — наш ответ под комментарием (30.12.2026)
}
// 18.12.2026 («метка у каждого поста» — да Евгения): метка едет дальше, к партнёру и в заявку, чтобы видеть, какой пост дал продажу.
// Наши формы — ?src=; Awin и Webgains — clickref; Tradedoubler — epi; CJ — sid. Где параметр сети не подтверждён (Addrevenue, DiscoverCars), ссылку не трогаем
export function withTag(url, src) {
  if (!src) return url;
  let u; try { u = new URL(url); } catch (e) { return url; }
  const h = u.hostname;
  if (h === 'kalmykovgroup.com' && !u.pathname.startsWith('/go/')) { if (!u.searchParams.has('src')) u.searchParams.set('src', src); return u.toString(); }
  if (h === 'www.awin1.com') return url.includes('clickref=go') ? url.replace('clickref=go', 'clickref=' + src) : url;
  if (h === 'assets.ikhnaie.me') return url + '&clickref=' + src;
  if (h === 'clk.tradedoubler.com') return url + '&epi=' + src;
  if (/^www\.(anrdoezrs|tkqlhce|dpbolvw|jdoqocy|kqzyfj)\./.test(h) && !u.search && !u.pathname.includes('/dlg/')) return url + '?sid=' + src;
  return url;
}
// 16.12.2026: метка источника → код отслеживания Amazon
function amazonTag(src) {
  if (/^fbp/.test(src)) return 'kalmykovfb-21';   // 18.12.2026: метки постов Facebook
  const m = { fb: 'kalmykovfb', fbg: 'kalmykovfbg', yt: 'kalmykovyt', ig: 'kalmykovig', tt: 'kalmykovtt', th: 'kalmykovth',
    nov: 'kalmykovtgn', tgnews: 'kalmykovtgn', ek: 'kalmykovtge', tgeko: 'kalmykovtge', bot: 'kalmykovbot', wa: 'kalmykovbot' };
  const s = src.replace(/^(fb|yt|th)k$/, '$1'); // 30.12.2026: ответы под комментариями
  if (m[s]) return m[s] + '-21';
  if (/^(home|katalog|sait|site|web|statya|polezno|blog|pokupki|compras|shopping|novosti|news)/.test(src)) return 'kalmykovweb-21';
  return 'kalmykovgroup-21';
}

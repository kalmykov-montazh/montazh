<?php
// Спільний вигляд сайту (26.12.2026, дизайн v4): шапка, табло, підвал, свята. Стилі — site.css, скрипт — site.js, іконки — ico.svg
require_once __DIR__ . '/news_lib.php';
// 28.12.2026: чужі скрипти на сторінках не виконаються, навіть якщо хтось підкладе їх у статтю чи новину; сайт не вставити в чужу рамку
if (!headers_sent()) { header("Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-src https://www.openstreetmap.org; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'self'"); header_remove('X-Powered-By'); }
const OG_FEST = 'off'; // святкове оформлення: 'auto' — за датою, 'off' — вимкнено
const OG_TG = 'https://t.me/+osaN6D0LEPBlNzA6';
const OG_TEL1 = '+380503130002';
const OG_TEL2 = '+380684580002';
const OG_WTG = 'https://t.me/+380503130002'; // написати на робочий номер
const OG_WWA = 'https://wa.me/380503130002';
const OG_ROUTE = 'https://www.google.com/maps/dir/?api=1&amp;destination=49.9762605,36.25439733';
const OG_AD = 'Реклама. Партнерські посилання — для вас ціна як на сайті сервісу';
const OG_NAMES = ['USD' => 'Долар', 'EUR' => 'Євро', 'PLN' => 'Злотий', 'EURUSD' => 'Крос-курс'];

function og_t($ua, $ru) { return og_ru() ? $ru : $ua; }

function og_ru() { return defined('NEWS_LANG') && NEWS_LANG === 'ru'; }
function og_v($f) { return '/' . $f . '?v=' . (int)@filemtime(__DIR__ . '/' . $f); }
function og_ico($n, $c = '') { return '<svg class="i' . ($c ? ' ' . $c : '') . '" aria-hidden="true"><use href="' . og_v('ico.svg') . '#' . $n . '"/></svg>'; }
function og_num($v, $k) { return number_format((float)$v, $k === 'EURUSD' ? 3 : 2, '.', ''); }

function og_flag($k) {
    if ($k === 'USD') return '<svg class="fl" viewBox="0 0 30 20" aria-hidden="true"><path fill="#fff" d="M0 0h30v20H0z"/><path stroke="#B22234" stroke-width="1.54" d="M0 .77h30M0 3.85h30M0 6.92h30M0 10h30M0 13.08h30M0 16.15h30M0 19.23h30"/><path fill="#3C3B6E" d="M0 0h12v10.77H0z"/></svg>';
    if ($k === 'PLN') return '<svg class="fl" viewBox="0 0 30 20" aria-hidden="true"><path fill="#fff" d="M0 0h30v10H0z"/><path fill="#DC143C" d="M0 10h30v10H0z"/></svg>';
    if ($k === 'EUR') { $s = ''; for ($i = 0; $i < 12; $i++) { $a = $i * M_PI / 6; $s .= '<circle cx="' . round(15 + 6 * sin($a), 2) . '" cy="' . round(10 - 6 * cos($a), 2) . '" r="1"/>'; }
        return '<svg class="fl" viewBox="0 0 30 20" aria-hidden="true"><path fill="#039" d="M0 0h30v20H0z"/><g fill="#FC0">' . $s . '</g></svg>'; }
    return '<img class="fl veer" src="' . og_v('foto/yevro-dolar.webp') . '" alt="" width="264" height="176">'; // EUR/USD: купюри 100 євро і 100 доларів віялом (вибір Євгена 27.12.2026)
}

// Останній курс попереднього дня — для стрілочок
function og_prev() {
    $h = json_decode((string)@file_get_contents(__DIR__ . '/_data/rates_hist.json'), true);
    if (!is_array($h)) return [];
    $today = date('Y-m-d'); $p = [];
    foreach ($h as $x) { if (empty($x['t']) || substr($x['t'], 0, 10) >= $today) continue;
        foreach (['USD', 'EUR', 'PLN', 'EURUSD'] as $k) if (isset($x[$k][1])) $p[$k] = [(float)$x[$k][0], (float)$x[$k][1]]; }
    return $p;
}

function og_fest() {
    if (OG_FEST === 'off') return null;
    $m = (int)date('n'); $d = (int)date('j'); $k = '';
    if ($m === 12 && $d >= 24 && $d <= 26) $k = 'xm';
    elseif ($m === 12 || ($m === 11 && $d >= 28)) $k = 'ny1';
    elseif ($m === 1 && $d <= 7) $k = 'ny2';
    elseif ($m === 8 && ($d === 23 || $d === 24)) $k = 'ind';
    else { $y = (int)date('Y'); $a = $y % 4; $b = $y % 7; $c = $y % 19; $e1 = (19 * $c + 15) % 30; $f = (2 * $a + 4 * $b - $e1 + 34) % 7;
        $mm = intdiv($e1 + $f + 114, 31); $dd = ($e1 + $f + 114) % 31 + 1; $t = (int)round((strtotime(date('Y-m-d')) - mktime(0, 0, 0, $mm, $dd + 13, $y)) / 86400);
        if ($t >= -1 && $t <= 1) $k = 'ea'; }
    if (isset($_GET['fest']) && in_array($_GET['fest'], ['xm', 'ny1', 'ny2', 'ind', 'ea'], true)) $k = $_GET['fest'];
    $T = ['xm' => ['Щасливого Різдва!', 'Счастливого Рождества!'], 'ny1' => ['З Наступаючим!', 'С Наступающим!'], 'ny2' => ['З Новим Роком!', 'С Новым Годом!'],
          'ind' => ['З Днем Незалежності!', 'С Днём Независимости!'], 'ea' => ['Христос Воскрес!', 'Христос Воскресе!']];
    return $k ? ['k' => $k, 't' => $T[$k][og_ru() ? 1 : 0], 'g' => in_array($k, ['xm', 'ny1', 'ny2'], true)] : null;
}

function og_head() { ?>
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png?v=3">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png?v=3">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=3">
<meta name="theme-color" content="#DFC48C">
<link rel="preload" href="/fonts/inter-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="<?= og_v('site.css') ?>">
<?php }

function og_header() { $f = og_fest(); ?>
<header class="hd"><div class="w hi">
<a class="logo" href="/"><b>ОБМІН</b> <span>ГАГАРІНА</span></a>
<nav class="nav" id="nav"><a href="/kurs-dolara-kharkiv">Курс долара</a><a href="/kurs-yevro-kharkiv">Курс євро</a><a href="/kurs-zlotoho-kharkiv">Курс злотого</a><a href="/novyny">Новини</a><a href="/korysne">Корисне</a><a href="/poyizdky">Поїздки</a><a href="/#kontakty">Контакти</a></nav>
<div class="hbtns"></div>
<button class="burger" type="button" aria-label="Меню" aria-expanded="false" aria-controls="nav"><?= og_ico('menu') ?></button>
</div></header>
<?php if ($f): ?><div class="fest" data-noi18n="1"><p class="w"><?= e($f['t']) ?></p></div>
<?php endif; }

function og_info($h1) { $t = $h1 ? 'h1' : 'p'; ?>
<div class="info"><div class="w">
<<?= $t ?> class="ad"><span class="a1">Обмін валют Харків</span> <a href="<?= OG_ROUTE ?>" target="_blank" rel="noopener"><?= og_ico('map-pin') ?><span class="af">Аерокосмічний просп. (Гагаріна), 41/2</span><span class="as" data-noi18n="1"><?= og_t('Гагаріна, 41/2', 'Гагарина, 41/2') ?></span><span class="lm" data-noi18n="1"><?= og_t('біля скляного переходу', 'возле стеклянного перехода') ?></span></a></<?= $t ?>>
<p class="st"><span class="hr"><span>Щодня</span> 09:00–18:45</span><span id="hours-status" class="stb" data-noi18n="1"></span></p>
</div></div>
<?php }

// Табло курсу. $calc — рядок калькулятора
function og_board($title = 'Курси валют', $wk = 'USD') { $r = current_rates(); $p = og_prev(); ?>
<section class="board" id="kurs">
<div class="bh"><h2><?= $title ?></h2><span class="opt" data-noi18n="1"><?= og_t('курс від $500', 'курс от $500') ?></span><button type="button" class="shr" id="share-btn" aria-label="Поділитися курсом"><?= og_ico('share-2') ?></button></div>
<p class="upd"><?= og_ico('refresh-cw') ?><span id="last-updated"><?= !empty($r['updated']) ? 'Оновлено: ' . e($r['updated']) : '' ?></span></p>
<table class="bt"><thead><tr><th>Валюта</th><th>Купівля</th><th>Продаж</th><th class="sk" data-noi18n="1"><?= og_t('Продаж за 30 днів', 'Продажа за 30 дней') ?></th></tr></thead><tbody>
<?php foreach (OG_NAMES as $k => $nm): ?>
<tr class="r-<?= strtolower($k) ?>"><th scope="row"><?= og_flag($k) ?><span class="cn"><b><?= $k === 'EURUSD' ? 'EUR/USD' : $k ?></b><small<?= $k === 'EURUSD' ? ' data-noi18n="1"><span class="af">' . og_t('Євро на долари', 'Евро на доллары') . '</span><span class="as">€ на $</span>' : '>' . $nm ?></small></span></th>
<?php foreach (['buy', 'sell'] as $i => $s): $v = $r[$k][$s] ?? null; $pv = $p[$k][$i] ?? null; $d = ($v !== null && $pv !== null) ? round($v - $pv, 3) : 0; ?>
<td data-k="<?= $k ?>" data-s="<?= $s ?>"<?= $pv !== null ? ' data-p="' . $pv . '"' : '' ?>><b class="n"><?= $v !== null ? og_num($v, $k) : '—' ?></b><small class="d<?= $d > 0 ? ' up' : ($d < 0 ? ' dn' : '') ?>"><?= $d ? ($d > 0 ? '▲ ' : '▼ ') . og_num(abs($d), $k) : '' ?></small></td>
<?php endforeach; ?><td class="sk" data-noi18n="1"><?= og_spark($k) ?: ($k === 'EURUSD' ? '<small>' . og_t('Обмін євро на долар і долара на євро', 'Обмен евро на доллар и доллара на евро') . '</small>' : '') ?></td></tr>
<?php endforeach; ?>
</tbody></table>
<?= og_week($wk, $r) ?><p class="cond" data-noi18n="1"><?= og_t('Міняєте менше $500? Різниця лише 0,10 грн: купівля дешевше, продаж дорожче', 'Меняете меньше $500? Разница всего 0,10 грн: покупка дешевле, продажа дороже') ?></p>
</section>
<?php }

// Рядок «за тиждень»: продаж зараз проти останнього курсу сім днів тому і раніше. Далі рахує site.js
function og_week($k, $r) {
    $h = json_decode((string)@file_get_contents(__DIR__ . '/_data/rates_hist.json'), true); $to = date('Y-m-d', time() - 7 * 86400); $lo = date('Y-m-d', time() - 12 * 86400); $b = null;
    foreach (is_array($h) ? $h : [] as $x) if (!empty($x['t']) && isset($x[$k][1]) && ($d = substr($x['t'], 0, 10)) <= $to && $d >= $lo) $b = (float)$x[$k][1];
    $v = $r[$k]['sell'] ?? null; if ($b === null || $v === null) return '';
    return '<p class="wk" data-noi18n="1" data-k="' . $k . '" data-w="' . $b . '">' . og_week_text($k, round($v - $b, 2)) . '</p>';
}
function og_week_text($k, $d) {
    $n = ['USD' => ['долар', 'доллар'], 'EUR' => ['євро', 'евро'], 'PLN' => ['злотий', 'злотый']][$k]; $o = $k === 'EUR'; $s = number_format(abs($d), 2, ',', '');
    if (!$d) return og_t('За тиждень ' . $n[0] . ($o ? ' не змінилося' : ' не змінився') . ' в ціні', 'За неделю ' . $n[1] . ($o ? ' не изменилось' : ' не изменился') . ' в цене');
    $w = $d > 0 ? ($o ? ['подорожчало', 'подорожало'] : ['подорожчав', 'подорожал']) : ($o ? ['подешевшало', 'подешевело'] : ['подешевшав', 'подешевел']);
    return '<b class="' . ($d > 0 ? 'up">▲' : 'dn">▼') . '</b> ' . og_t('За тиждень ' . $n[0] . ' ' . $w[0] . ' на ', 'За неделю ' . $n[1] . ' ' . $w[1] . ' на ') . '<b>' . $s . ' грн</b>';
}

// Калькулятор: на телефоні — рядок під табло, на компʼютері — окрема картка
function og_calc($sel = 'USD_buy') { $o = ['USD_buy' => 'USD → грн', 'EUR_buy' => 'EUR → грн', 'PLN_buy' => 'PLN → грн', 'USD_sell' => 'грн → USD', 'EUR_sell' => 'грн → EUR', 'PLN_sell' => 'грн → PLN', 'EURUSD_sell' => 'USD → EUR', 'EURUSD_buy' => 'EUR → USD']; $l = og_ru() ? '&amp;l=ru' : ''; ?>
<section class="calcb"><h2 data-noi18n="1"><?= og_t('Порахувати суму', 'Посчитать сумму') ?></h2>
<div class="calc"><input id="ca" type="text" inputmode="decimal" value="1000" aria-label="Сума"><select id="cf" aria-label="Напрямок обміну"><?php foreach ($o as $k => $v) echo '<option value="' . $k . '"' . ($k === $sel ? ' selected' : '') . '>' . $v . '</option>'; ?></select><output id="cr" for="ca cf" data-noi18n="1">—</output></div>
<div class="yd" data-noi18n="1"><p><?= og_t('Їдете за кордон?', 'Едете за границу?') ?></p><a href="/nash.php?k=hotel<?= $l ?>" target="_blank" rel="sponsored noopener"><?= og_ico('bed-double') ?><?= og_t('Готелі', 'Отели') ?></a><a href="/orenda-avto"><?= og_ico('car') ?><?= og_t('Авто', 'Авто') ?></a><a href="/nash.php?k=avia<?= $l ?>" target="_blank" rel="sponsored noopener"><?= og_ico('plane') ?><?= og_t('Квитки', 'Билеты') ?></a><a href="/t.php?s=airalo&amp;c=hpwIoKAX&amp;erid=2VtzqveQanB<?= $l ?>" target="_blank" rel="sponsored noopener"><?= og_ico('smartphone') ?>eSIM</a></div>
</section>
<?php }

// Мініграфік у рядку табло: останній курс продажу за кожен день, 30 днів
function og_spark($k) {
    static $D = null;
    if ($D === null) { $D = []; $h = json_decode((string)@file_get_contents(__DIR__ . '/_data/rates_hist.json'), true); $from = date('Y-m-d', time() - 30 * 86400);
        foreach (is_array($h) ? $h : [] as $x) if (!empty($x['t']) && ($d = substr($x['t'], 0, 10)) >= $from) foreach (['USD', 'EUR', 'PLN', 'EURUSD'] as $c) if (isset($x[$c][1])) $D[$c][$d] = (float)$x[$c][1]; }
    $v = array_values($D[$k] ?? []); $n = count($v); if ($n < 4) return '';
    $a = min($v); $z = max($v) - $a ?: 1; $p = [];
    foreach ($v as $i => $y) $p[] = round(4 + $i * 132 / ($n - 1), 1) . ' ' . round(34 - ($y - $a) / $z * 28, 1);
    return '<svg class="spk" viewBox="0 0 144 40" aria-hidden="true"><path class="sf" d="M' . implode('L', $p) . 'V40H4Z"/><path class="sl" d="M' . implode('L', $p) . '"/><circle cx="136" cy="' . explode(' ', end($p))[1] . '" r="3.5"/></svg>';
}

// Написати на робочий номер: Telegram і WhatsApp
function og_write() { ?>
<div class="wr" data-noi18n="1"><p><?= og_t('Або напишіть нам, зафіксуємо курс у листуванні', 'Или напишите нам, зафиксируем курс в переписке') ?></p><a class="btn line" href="<?= OG_WTG ?>" target="_blank" rel="noopener"><?= og_ico('tg') ?><span><?= og_t('Написати в Telegram', 'Написать в Telegram') ?></span></a><a class="btn line" href="<?= OG_WWA ?>" target="_blank" rel="noopener"><?= og_ico('wa') ?><span><?= og_t('Написати у WhatsApp', 'Написать в WhatsApp') ?></span></a></div>
<?php }

function og_call() { ?>
<aside class="side">
<div class="fix"><?= og_ico('lock') ?><p><b>Зафіксуємо курс на 1 годину</b><span data-noi18n="1"><?= og_t('Зателефонуйте або напишіть і приїжджайте за цей час', 'Позвоните или напишите и приезжайте за это время') ?></span></p></div>
<ol class="fxs"><li>Подивіться курс у табло</li><li data-noi18n="1"><?= og_t('Зателефонуйте або напишіть суму', 'Позвоните или напишите сумму') ?></li><li>Уточніть, чи є потрібна валюта</li><li>Приїжджайте протягом години</li></ol>
<a class="btn gold" href="tel:<?= OG_TEL1 ?>"><?= og_ico('phone') ?><span>Зателефонувати</span> 050 313 00 02</a>
<a class="tel2" href="tel:<?= OG_TEL2 ?>"><span>Другий номер:</span> 068 458 00 02</a>
<?php og_write(); ?>
</aside>
<?php }

// Канал: окремо від кнопок звʼязку, щоб не плутали з робочим Telegram
function og_channel() { ?>
<section class="card chan" data-noi18n="1"><?= og_ico('tg') ?><p><b><?= og_t('Наш Telegram-канал', 'Наш Telegram-канал') ?></b><span><?= og_t('Курс протягом дня, новини та підсумки тижня', 'Курс в течение дня, новости и итоги недели') ?></span></p><a class="btn line" href="<?= OG_TG ?>" target="_blank" rel="noopener"><?= og_t('Відкрити канал', 'Открыть канал') ?></a></section>
<?php }

// Фото й адреса праворуч від табло, тільки на широкому моніторі
function og_vis() { ?>
<aside class="vis"><img src="/foto/fasad.jpg" alt="" width="960" height="540">
<div class="vb"><p class="vh"><?= og_ico('map-pin') ?><b>Аерокосмічний просп. (Гагаріна), 41/2</b></p><p data-noi18n="1"><?= og_t('Район скляного переходу, поруч Нова пошта, відділення №11', 'Район стеклянного перехода, рядом Новая почта, отделение №11') ?></p><p class="vh"><?= og_ico('clock') ?><b>Щодня 09:00–18:45</b></p><p>Без вихідних, зачинено лише 1 січня</p>
<a class="btn line" href="<?= OG_ROUTE ?>" target="_blank" rel="noopener"><?= og_ico('navigation') ?><span>Прокласти маршрут</span></a></div></aside>
<?php }

// Смуга фактів під табло
function og_facts($h) { ?>
<section class="facts"><<?= $h ?> class="h">Обмін валют у Харкові на Гагаріна</<?= $h ?>><ul>
<li><?= og_ico('door-open') ?><p><b>Окрема кімната</b><span>Окремий простір для обміну</span></p></li>
<li><?= og_ico('scan-search') ?><p><b>Перевірка купюр</b><span>Лічильник банкнот і детектор валют</span></p></li>
<li><?= og_ico('banknote') ?><p><b>Зношені купюри</b><span>Приймаємо, комісія залежить від стану купюри</span></p></li>
<li><?= og_ico('car') ?><p><b>Паркування поруч</b><span>Велика парковка біля входу</span></p></li></ul></section>
<?php }

function og_chart($k = 'USD') { ?>
<section class="card chart" id="chart" data-c="<?= $k ?>" hidden>
<div class="sh"><h2>Як змінювався курс</h2><div class="tabs" id="ch-ccy"><button type="button" data-v="USD">Долар</button><button type="button" data-v="EUR">Євро</button><button type="button" data-v="PLN">Злотий</button></div><div class="tabs" id="ch-per"><button type="button" data-v="7">Тиждень</button><button type="button" data-v="31" class="on">Місяць</button><button type="button" data-v="366">Рік</button></div></div>
<div class="cv" id="ch-box" data-noi18n="1"></div>
<div class="lg" data-noi18n="1" id="ch-lg"></div>
</section>
<?php }

function og_footer($ad = '') { ?>
<footer class="ft"><div class="w">
<div class="fc"><p class="logo"><b>ОБМІН</b> <span>ГАГАРІНА</span></p><p>Харків, Аерокосмічний просп. (Гагаріна), 41/2</p><p><a href="tel:<?= OG_TEL1 ?>">+380 50 313 00 02</a><br><a href="tel:<?= OG_TEL2 ?>">+380 68 458 00 02</a></p></div>
<div class="fc"><p class="fh">Курс у Харкові сьогодні</p><a href="/kurs-dolara-kharkiv">Курс долара</a><a href="/kurs-yevro-kharkiv">Курс євро</a><a href="/kurs-zlotoho-kharkiv">Курс злотого</a><a href="/obmin-dolariv-na-yevro" data-noi18n="1"><?= og_t('Долари на євро', 'Доллары на евро') ?></a></div>
<div class="fc"><p class="fh">Корисне</p><a href="/novyny">Новини про курс</a><a href="/korysne">Усі статті</a><a href="/poyizdky">Сервіси для поїздок</a><a href="/orenda-avto" data-noi18n="1"><?= og_t('Оренда авто за кордоном', 'Аренда авто за границей') ?></a></div>
<div class="fc"><p class="fh">Ми в соцмережах</p><a href="<?= OG_TG ?>" target="_blank" rel="noopener"><?= og_ico('tg') ?><span data-noi18n="1">Telegram-канал</span></a><a href="https://www.instagram.com/obmen_gagarina/" target="_blank" rel="noopener"><?= og_ico('ig') ?>Instagram</a><a href="https://www.facebook.com/obmengagarina" target="_blank" rel="noopener"><?= og_ico('fb') ?>Facebook</a></div>
<p class="fl2"><span>© <?= date('Y') ?></span> <span>Обмін Валют на Гагаріна</span>. <span>Всі курси носять інформаційний характер</span>. <span>Працюємо лише з готівковою валютою. Операції з криптовалютою не здійснюємо</span></p>
<?php if ($ad): ?><p class="adn"><?= e($ad) ?></p><?php endif; ?>
</div></footer>
<div class="bar" data-noi18n="1"><a class="btn gold" href="tel:<?= OG_TEL1 ?>"><?= og_ico('phone') ?><span><?= og_t('Дзвонити', 'Позвонить') ?></span></a><a class="btn tgb" href="<?= OG_WTG ?>" target="_blank" rel="noopener"><?= og_ico('tg') ?><span><small><?= og_t('Написати', 'Написать') ?></small>Telegram</span></a><a class="btn tgb" href="<?= OG_WWA ?>" target="_blank" rel="noopener"><?= og_ico('wa') ?><span><small><?= og_t('Написати', 'Написать') ?></small>WhatsApp</span></a><a class="btn tgb" href="<?= OG_ROUTE ?>" target="_blank" rel="noopener"><?= og_ico('navigation') ?><span><?= og_t('Як пройти', 'Как пройти') ?></span></a></div>
<script src="/track.js?v=5" defer></script>
<script src="/i18n.js?v=5" defer></script>
<script src="<?= og_v('site.js') ?>" defer></script>
<?php }

// Новина: окремий заголовок за рухом курсу, щоб у списку не було трьох однакових
function og_news_head($n) {
    if (preg_match('/(Долар|Євро|Злотий|Доллар|Евро|Злотый):\s*([\d.,]+)\/([\d.,]+)\s*→\s*([\d.,]+)\/([\d.,]+)/u', $n['text'], $m)) {
        $a = (float)str_replace(',', '.', $m[2]); $b = (float)str_replace(',', '.', $m[4]);
        if ($a !== $b) { $neu = in_array($m[1], ['Євро', 'Евро'], true); $dn = $b < $a;
            $w = og_ru() ? ($dn ? ($neu ? 'подешевело' : 'подешевел') : ($neu ? 'подорожало' : 'подорожал')) : ($dn ? ($neu ? 'подешевшало' : 'подешевшав') : ($neu ? 'подорожчало' : 'подорожчав'));
            return $m[1] . ' ' . $w . (og_ru() ? ' с ' : ' з ') . $m[2] . ' до ' . $m[4] . ' грн'; }
    }
    return $n['title'];
}
function og_news_text($n, $len = 130) {
    $t = preg_replace('/^[^\p{L}]*(Долар|Євро|Злотий|Доллар|Евро|Злотый):[^\n]*?(у нашому обміннику|в нашем обменнике)\s*/u', '', trim($n['text']));
    return news_desc($t, $len);
}
function og_news_cards($list) { foreach ($list as $n) echo '<a class="nc" href="/novyny/' . e($n['slug']) . '"><small>' . e(news_date_ua($n['date'])) . '</small><b data-noi18n="1">' . e(og_news_head($n)) . '</b><span>' . e(og_news_text($n)) . '</span></a>'; }

// Партнерська картка
function og_partner($img, $brand, $what, $txt, $url, $track) { if (og_ru() && strpos($url, '/t.php?') === 0) $url .= '&l=ru'; ?>
<a class="pc" href="<?= e($url) ?>" target="_blank" rel="sponsored noopener" data-trip="<?= $track ?>"><img src="/foto/<?= $img ?>" alt="" width="480" height="270" loading="lazy"><span class="pb"><small><?= e($brand) ?></small><b><?= e($what) ?></b><span><?= e($txt) ?></span></span></a>
<?php }

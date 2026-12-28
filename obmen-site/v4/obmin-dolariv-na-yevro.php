<?php
// Сторінка «Обмін доларів на євро в Харкові» (27.12.2026, «так» Євгена). Українська — /obmin-dolariv-na-yevro, російська — /ru/… через ru.php.
// EURUSD у rates.json: buy — скільки доларів даємо за 1 євро, sell — скільки доларів коштує 1 євро
require_once __DIR__ . '/shell.php';
$r = current_rates(); $c = $r['EURUSD'] ?? null; $today = news_date_ua(date('Y-m-d'));
$b = $c ? og_num($c['buy'], 'EURUSD') : ''; $s = $c ? og_num($c['sell'], 'EURUSD') : '';
$title = og_t('Обмін доларів на євро в Харкові: курс сьогодні, на Гагаріна', 'Обмен долларов на евро в Харькове: курс сегодня, на Гагарина');
$desc = og_t('Поміняти долари на євро і євро на долари в Харкові одразу, без гривні' . ($c ? ". Сьогодні 1 євро: купівля $b, продаж $s долара" : '') . '. Гагаріна, 41/2, щодня 09:00–18:45',
             'Поменять доллары на евро и евро на доллары в Харькове сразу, без гривны' . ($c ? ". Сегодня 1 евро: покупка $b, продажа $s доллара" : '') . '. Гагарина, 41/2, ежедневно 09:00–18:45');
$canon = SITE_URL . '/obmin-dolariv-na-yevro';
$faq = [
 [og_t('Скільки євро я отримаю за 1000 доларів?', 'Сколько евро я получу за 1000 долларов?'), $c ? og_t('За курсом на зараз приблизно ' . number_format(1000 / $c['sell'], 0, '.', ' ') . ' євро. Курс змінюється протягом дня, точну суму скажемо телефоном', 'По курсу на сейчас примерно ' . number_format(1000 / $c['sell'], 0, '.', ' ') . ' евро. Курс меняется в течение дня, точную сумму скажем по телефону') : og_t('Зателефонуйте, порахуємо за курсом на цю хвилину', 'Позвоните, посчитаем по курсу на эту минуту')],
 [og_t('Чи треба спочатку міняти долари на гривню?', 'Нужно ли сначала менять доллары на гривну?'), og_t('Ні. Ви віддаєте долари й одразу отримуєте євро, або навпаки', 'Нет. Вы отдаёте доллары и сразу получаете евро, или наоборот')],
 [og_t('Що означають цифри EUR/USD у табло?', 'Что означают цифры EUR/USD в табло?'), og_t('Це ціна одного євро в доларах. Маєте євро, дивіться на купівлю: стільки доларів дамо за 1 євро. Потрібні євро, дивіться на продаж: стільки доларів коштує 1 євро', 'Это цена одного евро в долларах. У вас евро, смотрите на покупку: столько долларов дадим за 1 евро. Нужны евро, смотрите на продажу: столько долларов стоит 1 евро')],
 [og_t('Чи буде в наявності моя сума?', 'Будет ли в наличии моя сумма?'), og_t('Зателефонуйте перед поїздкою: +380 50 313 00 02 або +380 68 458 00 02. Уточнимо суму, які у вас купюри, і триматимемо курс 1 годину', 'Позвоните перед поездкой: +380 50 313 00 02 или +380 68 458 00 02. Уточним сумму, какие у вас купюры, и будем держать курс 1 час')],
 [og_t('Чи приймаєте зношені купюри?', 'Принимаете ли изношенные купюры?'), og_t('Так, комісія залежить від стану купюри, домовляємося індивідуально', 'Да, комиссия зависит от состояния купюры, договариваемся индивидуально')],
];
?><!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><?= e($title) ?></title>
<meta name="description" content="<?= e($desc) ?>">
<link rel="canonical" href="<?= e($canon) ?>">
<link rel="alternate" hreflang="uk" href="<?= e($canon) ?>">
<link rel="alternate" hreflang="ru" href="<?= e(SITE_URL . '/ru/obmin-dolariv-na-yevro') ?>">
<link rel="alternate" hreflang="x-default" href="<?= e($canon) ?>">
<meta property="og:type" content="website">
<meta property="og:title" content="<?= e($title) ?>">
<meta property="og:description" content="<?= e($desc) ?>">
<meta property="og:url" content="<?= e($canon) ?>">
<meta property="og:locale" content="uk_UA">
<meta property="og:image" content="https://obmen-gagarina.site/og.php?v=<?= (int)@filemtime(__DIR__ . '/rates.json') ?>">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json"><?= json_encode(['@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(function ($q) { return ['@type' => 'Question', 'name' => $q[0], 'acceptedAnswer' => ['@type' => 'Answer', 'text' => $q[1]]]; }, $faq)], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG) ?></script>
<?php og_head(); ?>
</head>
<body class="in">
<?php og_info(false); og_header(); ?>
<main class="w">
<div class="crumbs"><a href="/">Головна</a> <span data-noi18n="1">› <?= og_t('Долари на євро', 'Доллары на евро') ?></span></div>
<h1 data-noi18n="1"><?= og_t('Обмін доларів на євро в Харкові', 'Обмен долларов на евро в Харькове') ?></h1>
<p class="date"><?= e($today) ?></p>
<p class="t" data-noi18n="1"><?= og_t('Міняємо долари на євро і євро на долари одразу, без гривні посередині. Курс у рядку EUR/USD', 'Меняем доллары на евро и евро на доллары сразу, без гривны посередине. Курс в строке EUR/USD') ?></p>
<div class="top"><?php og_board('Курси валют', 'EUR'); og_calc('EURUSD_sell'); og_call(); ?></div>
<?php if ($c): ?><div data-noi18n="1"><h2 class="s"><?= og_t('Скільки вийде за сьогоднішнім курсом', 'Сколько получится по сегодняшнему курсу') ?></h2>
<table class="rt"><thead><tr><th><?= og_t('Віддаєте', 'Отдаёте') ?></th><th><?= og_t('Доларами, отримаєте євро', 'Долларами, получите евро') ?></th><th><?= og_t('Євро, отримаєте долари', 'Евро, получите доллары') ?></th></tr></thead><tbody>
<?php foreach ([500, 1000, 2000, 5000] as $x) echo '<tr><td>' . number_format($x, 0, '.', ' ') . '</td><td>≈ ' . number_format($x / $c['sell'], 0, '.', ' ') . ' €</td><td>≈ ' . number_format($x * $c['buy'], 0, '.', ' ') . ' $</td></tr>'; ?>
</tbody></table>
<p class="t" style="margin-top:12px"><?= og_t('Розрахунок за курсом для суми від $500. Маєте менше, зателефонуйте, скажемо точно', 'Расчёт по курсу для суммы от $500. У вас меньше, позвоните, скажем точно') ?></p></div><?php endif; ?>
<div data-noi18n="1">
<h2 class="s"><?= og_t('Як поміняти долари на євро', 'Как поменять доллары на евро') ?></h2>
<ol class="nl"><li><?= og_t('Подивіться курс EUR/USD у табло', 'Посмотрите курс EUR/USD в табло') ?></li>
<li><?= og_t('Зателефонуйте', 'Позвоните') ?>: <a href="tel:<?= OG_TEL1 ?>">+380 50 313 00 02</a> <?= og_t('або', 'или') ?> <a href="tel:<?= OG_TEL2 ?>">+380 68 458 00 02</a></li>
<li><?= og_t('Скажіть суму, які у вас купюри і коли будете', 'Скажите сумму, какие у вас купюры и когда будете') ?></li>
<li><?= og_t('Курс тримаємо 1 годину, за цей час приїжджайте', 'Курс держим 1 час, за это время приезжайте') ?></li></ol>
<h2 class="s"><?= og_t('Де це в Харкові', 'Где это в Харькове') ?></h2>
<p class="t"><?= og_t('Аерокосмічний проспект (Гагаріна), 41/2, біля скляного переходу, поруч Нова пошта, відділення №11. Працюємо щодня з 09:00 до 18:45, поруч велика парковка. Купюри перевіряємо на лічильнику і детекторі', 'Аэрокосмический проспект (Гагарина), 41/2, возле стеклянного перехода, рядом Новая почта, отделение №11. Работаем ежедневно с 09:00 до 18:45, рядом большая парковка. Купюры проверяем на счётчике и детекторе') ?></p>
</div>
<div class="pills"><a class="btn line" href="/kurs-dolara-kharkiv">Курс долара</a><a class="btn line" href="/kurs-yevro-kharkiv">Курс євро</a><a class="btn line" href="/korysne/yak-pereviryty-yevro-na-spravzhnist">Як перевірити євро на справжність</a></div>
<h2 class="s">Часті питання</h2>
<div class="card fq" data-noi18n="1"><?php foreach ($faq as $q) echo '<details><summary>' . e($q[0]) . '</summary><p>' . e($q[1]) . '</p></details>'; ?></div>
</main>
<?php og_footer(OG_AD); ?>
</body>
</html>

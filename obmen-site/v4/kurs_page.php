<?php
// Спільна сторінка курсу: kurs-dolara-kharkiv.php, kurs-yevro-kharkiv.php, kurs-zlotoho-kharkiv.php задають $K (26.12.2026)
require_once __DIR__ . '/shell.php';
$C = ['USD' => ['kurs-dolara-kharkiv', 'долара', 'долари', 'долар'], 'EUR' => ['kurs-yevro-kharkiv', 'євро', 'євро', 'євро'], 'PLN' => ['kurs-zlotoho-kharkiv', 'злотого', 'злоті', 'злоті']][$K];
$r = current_rates(); $c = $r[$K] ?? null; $today = news_date_ua(date('Y-m-d'));
$h1 = 'Курс ' . $C[1] . ' в Харкові сьогодні';
$title = $h1 . ', ' . $today . ' — обмін валют на Гагаріна';
$desc = 'Курс ' . $C[1] . ' в Харкові на сьогодні' . ($c ? ': купівля ' . og_num($c['buy'], $K) . ', продаж ' . og_num($c['sell'], $K) : '') . '. Обмін валют на Гагаріна, 41/2 — курс долара і євро, щодня 09:00–18:45';
$canon = SITE_URL . '/' . $C[0];
$faq = [
  ['Який курс ' . $C[1] . ' в Харкові сьогодні?', $c ? 'У нашому обміннику на Гагаріна зараз купівля ' . $C[1] . ' ' . og_num($c['buy'], $K) . ' грн, продаж ' . og_num($c['sell'], $K) . ' грн (для суми від $500). Курс змінюється протягом дня — актуальний завжди в таблиці вгорі та в нашому Telegram-каналі.' : 'Актуальний курс завжди в таблиці вгорі та в нашому Telegram-каналі.'],
  ['Де обміняти ' . $C[2] . ' в Харкові?', 'Обмін валют на Гагаріна: Харків, Аерокосмічний проспект (Гагаріна), 41/2, район скляного переходу. Працюємо щодня з 09:00 до 18:45, без вихідних.'],
  ['Чому курс на сайті відрізняється від курсу на меншу суму?', 'На сайті вказано курс для обміну від $500. Для меншої суми купівля на 0,10 грн дешевше, продаж на 0,10 грн дорожче.'],
  ['Чи можна заздалегідь замовити суму і зафіксувати курс?', 'Так, зателефонуйте нам: +380 50 313 00 02 або +380 68 458 00 02.'],
  ['Чи приймаєте зношені купюри?', 'Так, практично будь-які зношені й пошкоджені купюри. Комісія залежить від стану купюри, домовляємося індивідуально.'],
];
$news = array_slice(news_all(), 0, 4);
?><!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><?= e($title) ?></title>
<meta name="description" content="<?= e($desc) ?>">
<link rel="canonical" href="<?= e($canon) ?>">
<link rel="alternate" hreflang="uk" href="<?= e($canon) ?>">
<link rel="alternate" hreflang="ru" href="<?= e(SITE_URL . '/ru/' . $C[0]) ?>">
<link rel="alternate" hreflang="x-default" href="<?= e($canon) ?>">
<meta property="og:type" content="website">
<meta property="og:title" content="<?= e($title) ?>">
<meta property="og:description" content="<?= e($desc) ?>">
<meta property="og:url" content="<?= e($canon) ?>">
<meta property="og:locale" content="uk_UA">
<meta property="og:image" content="https://obmen-gagarina.site/og.php?v=<?= (int)@filemtime(__DIR__ . '/rates.json') ?>">
<script type="application/ld+json"><?= json_encode(['@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(function ($q) { return ['@type' => 'Question', 'name' => $q[0], 'acceptedAnswer' => ['@type' => 'Answer', 'text' => $q[1]]]; }, $faq)], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG) ?></script>
<?php og_head(); ?>
</head>
<body class="in">
<?php og_info(false); og_header(); ?>
<main class="w">
<div class="crumbs"><a href="/">Головна</a> <span>› Курс <?= $C[1] ?> в Харкові</span></div>
<h1><?= $h1 ?></h1>
<p class="date"><?= e($today) ?></p>
<div class="top"><?php og_board('Курси валют', $K); og_calc(); og_call(); ?></div>
<div class="pills"><a class="btn line" href="/kurs-dolara-kharkiv">Курс долара</a><a class="btn line" href="/kurs-yevro-kharkiv">Курс євро</a><a class="btn line" href="/kurs-zlotoho-kharkiv">Курс злотого</a><a class="btn line" href="/obmin-dolariv-na-yevro" data-noi18n="1"><?= og_t('Долари на євро', 'Доллары на евро') ?></a></div>
<?php og_chart($K); og_channel(); require_once __DIR__ . '/hist_lib.php'; echo kurs_hist_html($K); ?>
<h2 class="s">Як зафіксувати курс</h2>
<ol class="nl">
<li>Подивіться актуальний курс на сайті — він найточніший і оновлюється в реальному часі</li>
<li>Зателефонуйте: <a href="tel:+380503130002">+380 50 313 00 02</a> або <a href="tel:+380684580002">+380 68 458 00 02</a></li>
<li>Уточніть суму і чи є в наявності потрібна валюта</li>
<li>Ми фіксуємо курс на 1 годину — за цей час приїжджайте й забирайте замовлення</li>
</ol>
<p class="t" style="margin-top:12px">У Telegram-каналі публікуємо курс на момент зміни, новини про те, чому змінюється курс, і підсумки за тиждень, місяць і рік. Курс у повідомленні точний на момент публікації, але за кілька хвилин може змінитися — перед поїздкою звіряйтеся із сайтом.</p>
<h2 class="s">Де обміняти <?= $C[3] ?> у Харкові</h2>
<p class="t">Обмін валют на Гагаріна — Харків, Аерокосмічний проспект (Гагаріна), 41/2, район скляного переходу. Працюємо щодня з 09:00 до 18:45, без вихідних. Окрема кімната для обміну, поруч є де припаркуватися.</p>
<p class="t">Курс долара і євро змінюється протягом дня. Щоб не їхати навмання, зателефонуйте: замовте суму і зафіксуйте курс заздалегідь.</p>
<?php if ($news): ?><h2 class="s">Чому змінюється курс</h2><div class="lst"><?php og_news_cards($news); ?></div><?php endif; ?>
<h2 class="s">Часті питання</h2>
<div class="card fq"><?php foreach ($faq as $q) echo '<details><summary>' . e($q[0]) . '</summary><p>' . e($q[1]) . '</p></details>'; ?></div>
</main>
<?php og_footer(OG_AD); ?>
</body>
</html>

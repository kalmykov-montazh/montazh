<?php
// Розділ «Корисне»: /korysne — список, /korysne/<slug> — стаття. Російська — через ru.php (дизайн v4, 26.12.2026)
require_once __DIR__ . '/shell.php';
require_once __DIR__ . '/korysne_lib.php';
$ru = korysne_ru();
function t($ua, $ru) { return korysne_ru() ? $ru : $ua; }
$slug = preg_replace('/[^a-z0-9\-]/', '', (string)($_GET['n'] ?? ''));
$all = korysne_all();
$item = $slug ? korysne_get($slug) : null;
if ($slug && !$item) http_response_code(404);
if ($item) { $title = $item['title']; $desc = $item['desc']; $canon = SITE_URL . '/korysne/' . $item['slug']; }
else { $title = t('Корисне про валюту: як перевірити купюри, зношені долари, обмін — Харків', 'Полезное о валюте: как проверить купюры, изношенные доллары, обмен — Харьков');
       $desc = t('Короткі відповіді на часті питання про долари, євро і злоті: як перевірити купюру, що робити зі зношеними грошима, як обміняти велику суму', 'Короткие ответы на частые вопросы о долларах, евро и злотых: как проверить купюру, что делать с изношенными деньгами, как обменять крупную сумму');
       $canon = SITE_URL . '/korysne'; }
$adNote = '';
?><!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><?= e($title) ?></title>
<meta name="description" content="<?= e($desc) ?>">
<link rel="canonical" href="<?= e($canon) ?>">
<link rel="alternate" hreflang="uk" href="<?= e($canon) ?>">
<link rel="alternate" hreflang="ru" href="<?= e(preg_replace('~^https://obmen-gagarina\.site/(?!ru/)~', 'https://obmen-gagarina.site/ru/', $canon)) ?>">
<link rel="alternate" hreflang="x-default" href="<?= e($canon) ?>">
<?php if ($slug && !$item) echo '<meta name="robots" content="noindex">'; ?>
<meta property="og:type" content="<?= $item ? 'article' : 'website' ?>">
<meta property="og:title" content="<?= e($item ? $item['title'] : $title) ?>">
<meta property="og:description" content="<?= e($desc) ?>">
<meta property="og:url" content="<?= e($canon) ?>">
<meta property="og:locale" content="uk_UA">
<meta property="og:image" content="https://obmen-gagarina.site/og.php?d=<?= date('Ymd') ?>">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<?php if ($item): ?>
<script type="application/ld+json"><?= json_encode(['@context' => 'https://schema.org', '@type' => 'Article', 'headline' => $item['title'], 'image' => SITE_URL . '/og.php', 'datePublished' => $item['date'], 'dateModified' => ($item['updated'] ?? $item['date']), 'description' => $desc, 'mainEntityOfPage' => korysne_url($item), 'inLanguage' => $ru ? 'ru' : 'uk', 'author' => ['@type' => 'Organization', 'name' => 'Обмін Валют на Гагаріна'], 'publisher' => ['@type' => 'Organization', 'name' => 'Обмін Валют на Гагаріна', 'url' => SITE_URL]], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG) ?></script>
<?php $fq = $ru ? ($item['faq_ru'] ?? null) : ($item['faq'] ?? null); if ($fq): ?><script type="application/ld+json"><?= json_encode($fq, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG) ?></script>
<?php endif; endif; og_head(); ?>
</head>
<body class="in">
<?php og_info(false); og_header(); ?>
<main class="w">
<?php if ($item): ?>
<div class="low" style="margin-top:0"><div class="crumbs"><a href="/">Головна</a> › <a href="/korysne"><?= t('Корисне', 'Полезное') ?></a></div></div>
<article class="art">
<h1><?= e($item['title']) ?></h1>
<div class="date"><?= e(news_date_ua($item['date'])) ?></div>
<?php $h = $item['html']; if (preg_match('~<p>\s*(Реклама\. [^<]*)</p>\s*~u', $h, $mm)) { $adNote = $mm[1]; $h = str_replace($mm[0], '', $h); }
// Партнерські посилання: позначка sponsored для Google, у російській статті сторінка партнера російською (31.12.2026)
echo preg_replace_callback('~<a href="([^"]*(?:/t\.php\?|/krm\.php\?|discovercars\.com/)[^"]*)"([^>]*)>~', function ($m) use ($ru) {
  $u = $m[1] . ($ru && strpos($m[1], '/t.php?') !== false ? '&amp;l=ru' : '');
  $u = preg_replace('~discovercars\.com/(?!ru[/?])~', 'discovercars.com/ru/', $u); $u = str_replace('/ru/?', '/ru?', $u); // української в DiscoverCars немає
  return '<a href="' . $u . '"' . preg_replace('~ rel="[^"]*"~', '', $m[2]) . ' rel="sponsored noopener">'; }, $h); ?>
</article>
<?php $other = array_filter($all, function ($n) use ($item) { return $n['slug'] !== $item['slug']; });
if ($other) { echo '<div class="low"><h2>' . t('Ще корисне', 'Ещё полезное') . '</h2><ul class="card al">';
  $pin = ['yak-pereviryty-dolar-na-spravzhnist', 'znosheni-kupiury-chy-prymut', 'yaku-valyutu-braty-za-kordon', 'yak-pereviryty-yevro-na-spravzhnist']; // 24.12.2026: 4 свіжі + 4 постійні про валюту
  $a1 = array_slice($other, 0, 4); $s1 = array_column($a1, 'slug');
  foreach ($other as $n) if (in_array($n['slug'], $pin, true) && !in_array($n['slug'], $s1, true)) $a1[] = $n;
  foreach ($a1 as $n) echo '<li><a href="/korysne/' . e($n['slug']) . '">' . e($n['title']) . '</a></li>';
  echo '<li><a href="/novyny">' . t('Новини про курс валют', 'Новости о курсе валют') . '</a></li></ul></div>'; } ?>
<?php elseif ($slug): ?>
<h1 style="margin-top:20px"><?= t('Статтю не знайдено', 'Статья не найдена') ?></h1><p class="empty"><a href="/korysne"><?= t('Усі статті', 'Все статьи') ?></a></p>
<?php else: ?>
<div class="crumbs"><a href="/">Головна</a> › <?= t('Корисне', 'Полезное') ?></div>
<h1><?= t('Корисне про валюту', 'Полезное о валюте') ?></h1>
<p class="date"><?= t('Як перевірити купюру, що робити зі зношеними грошима, як обміняти велику суму — коротко і по суті', 'Как проверить купюру, что делать с изношенными деньгами, как обменять крупную сумму — коротко и по делу') ?></p>
<div class="lst"><?php if (!$all) echo '<p class="empty">' . t('Статті скоро з’являться', 'Статьи скоро появятся') . '</p>';
foreach ($all as $n) echo '<a class="nc" href="/korysne/' . e($n['slug']) . '"><b>' . e($n['title']) . '</b><span>' . e($n['desc']) . '</span></a>'; ?></div>
<?php endif; ?>
<?php if (current_rates()): ?><div class="low"><?php og_board('Курс у нашому обміннику зараз'); ?><div class="call2"><a class="btn gold" href="tel:<?= OG_TEL1 ?>"><?= og_ico('phone') ?>+380 50 313 00 02</a><a class="btn line" href="tel:<?= OG_TEL2 ?>"><?= og_ico('phone') ?>+380 68 458 00 02</a></div></div><?php endif; ?>
</main>
<?php og_footer($adNote); ?>
</body>
</html>

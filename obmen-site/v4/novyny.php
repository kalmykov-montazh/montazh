<?php
// Розділ «Новини»: /novyny — список, /novyny/<slug> — окрема новина, ?format=json — останні новини (дизайн v4, 26.12.2026)
require_once __DIR__ . '/shell.php';
$slug = preg_replace('/[^a-z0-9\-]/', '', (string)($_GET['n'] ?? ''));
if (($_GET['format'] ?? '') === 'json') {
    header('Content-Type: application/json; charset=utf-8');
    $out = [];
    foreach (array_slice(news_all(), 0, max(1, min(10, (int)($_GET['limit'] ?? 3)))) as $n)
        $out[] = ['title' => $n['title'], 'url' => '/novyny/' . $n['slug'], 'date' => news_date_ua($n['date']), 'desc' => news_desc($n['text'], 140)];
    echo json_encode($out, JSON_UNESCAPED_UNICODE); exit;
}
$item = $slug ? news_get($slug) : null;
if ($slug && !$item) { http_response_code(404); }
$all = news_all();
if ($item) {
    $title = $item['title'] . ', ' . news_date_ua($item['date']) . ' — Обмін валют на Гагаріна, Харків';
    $desc = news_desc($item['text']);
    $canon = news_url($item);
} else {
    $title = $slug ? 'Новину не знайдено — Обмін валют на Гагаріна' : 'Новини про курс долара і євро — Обмін валют на Гагаріна, Харків';
    $desc = 'Чому зріс або впав курс долара і євро: короткі пояснення без води від обмінника на Гагаріна в Харкові';
    $canon = SITE_URL . '/novyny';
}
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
<script type="application/ld+json"><?= json_encode(['@context' => 'https://schema.org', '@type' => 'NewsArticle', 'headline' => $item['title'], 'datePublished' => date('c', strtotime($item['date'])), 'dateModified' => date('c', strtotime($item['date'])), 'description' => $desc, 'mainEntityOfPage' => news_url($item), 'inLanguage' => 'uk', 'author' => ['@type' => 'Organization', 'name' => 'Обмін Валют на Гагаріна'], 'publisher' => ['@type' => 'Organization', 'name' => 'Обмін Валют на Гагаріна', 'url' => SITE_URL]], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?></script>
<?php endif; og_head(); ?>
</head>
<body class="in">
<?php og_header(); og_info(false); ?>
<main class="w">
<?php if ($item): ?>
<div class="low" style="margin-top:0"><div class="crumbs"><a href="/">Головна</a> › <a href="/novyny">Новини</a></div></div>
<article class="art"><h1><?= e($item['title']) ?></h1><div class="date"><?= e(news_date_ua($item['date'])) ?></div>
<?= news_paragraphs($item['text']) ?></article>
<?php $o = array_slice(array_values(array_filter($all, function ($n) use ($item) { return $n['slug'] !== $item['slug']; })), 0, 4);
if ($o) { echo '<div class="low"><h2>Усі новини</h2><div class="lst" style="margin-top:12px">'; og_news_cards($o); echo '</div></div>'; } ?>
<?php elseif ($slug): ?>
<h1 style="margin-top:20px">Новину не знайдено</h1><p class="empty"><a href="/novyny">Усі новини</a></p>
<?php else: ?>
<div class="crumbs"><a href="/">Головна</a> <span>› Новини</span></div>
<h1>Новини про курс валют</h1>
<p class="date">Чому змінюється курс долара і євро — коротко і по суті</p>
<div class="lst"><?php if (!$all) echo '<p class="empty">Новини скоро з’являться</p>'; og_news_cards($all); ?></div>
<?php endif; ?>
<?php if (current_rates()): ?><div class="low"><?php og_board(false, 'Курс у нашому обміннику зараз'); ?><div class="call2"><a class="btn gold" href="tel:<?= OG_TEL1 ?>"><?= og_ico('phone') ?>+380 50 313 00 02</a><a class="btn line" href="tel:<?= OG_TEL2 ?>"><?= og_ico('phone') ?>+380 68 458 00 02</a></div></div><?php endif; ?>
</main>
<?php og_footer(); ?>
</body>
</html>

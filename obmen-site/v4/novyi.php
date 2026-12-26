<?php
// Прихований перегляд нового дизайну (noindex): /novyi.php?p=, ?p=ru, ?p=kurs-dolara-kharkiv, ?p=ru/korysne/... Файли new_*.php ще не замінили живі сторінки
header('X-Robots-Tag: noindex, nofollow');
$q = trim(preg_replace('/[^a-z0-9\-\/]/', '', (string)($_GET['p'] ?? '')), '/');
define('OG_THEME', in_array($_GET['v'] ?? '', ['a', 'b', 'c'], true) ? $_GET['v'] : 'b');
$ru = $q === 'ru' || strpos($q, 'ru/') === 0; if ($ru) $q = trim(substr($q, 2), '/');
$sl = ''; if (preg_match('#^(korysne|novyny)/([a-z0-9\-]+)$#', $q, $m)) { $_GET['n'] = $m[2]; $q = $m[1]; $sl = '/' . $m[2]; }
$pg = ['' => 'main', 'kurs-dolara-kharkiv' => 'kurs-dolara-kharkiv', 'kurs-yevro-kharkiv' => 'kurs-yevro-kharkiv', 'kurs-zlotoho-kharkiv' => 'kurs-zlotoho-kharkiv', 'novyny' => 'novyny', 'korysne' => 'korysne', 'poyizdky' => 'poyizdky'];
if (!isset($pg[$q])) { http_response_code(404); exit; }
if ($ru) { define('NEWS_LANG', 'ru'); require __DIR__ . '/i18n_lib.php'; }
date_default_timezone_set('Europe/Kiev');
$GLOBALS['PV'] = [$ru, '/' . $q . $sl, '/ru/' . $q . $sl];
ob_start(function ($h) {
  if ($GLOBALS['PV'][0]) $h = i18n_translate_html($h, $GLOBALS['PV'][1], $GLOBALS['PV'][2]);
  $h = preg_replace_callback('~href="/(ru/?)?((?:kurs|novyny|korysne|poyizdky)[a-z0-9\-/]*)?(#[a-z]+)?"~', function ($m) { return 'href="/novyi.php?v=' . OG_THEME . '&p=' . trim(($m[1] ?? '') . ($m[2] ?? ''), '/') . ($m[3] ?? '') . '"'; }, $h);
  $h = str_replace('<script src="/i18n.js?v=4" defer></script>', '<script>(function(){var h=document.querySelector(".hbtns"),r=' . ($GLOBALS['PV'][0] ? 'true' : 'false') . ',b=' . json_encode(ltrim($GLOBALS['PV'][1], '/')) . ';h.innerHTML=\'<div class="lang-sw" style="display:inline-flex"><a class="\'+(r?"":"on")+\'" style="text-decoration:none" href="/novyi.php?v=__V__&p=\'+b+\'">UA</a><a class="\'+(r?"on":"")+\'" style="text-decoration:none" href="/novyi.php?v=__V__&p=ru/\'+b+\'">RU</a></div>\'})()</script>', $h);
  // перемикач варіантів, тільки в попередньому перегляді
  $sw = '<div style="position:fixed;left:10px;bottom:76px;z-index:99;display:flex;gap:4px;background:#fff;border:2px solid #222;border-radius:8px;padding:5px;font:700 14px Inter,Arial;box-shadow:0 4px 14px rgba(0,0,0,.25)">';
  foreach (['a' => ['А', '#215A43', '#fff'], 'b' => ['Б', '#F2C34D', '#171717'], 'c' => ['В', '#7B3145', '#fff']] as $k => $x) $sw .= '<a href="/novyi.php?v=' . $k . '&p=' . htmlspecialchars(ltrim(($GLOBALS['PV'][0] ? $GLOBALS['PV'][2] : $GLOBALS['PV'][1]), '/')) . '" style="display:grid;place-items:center;width:38px;height:34px;border-radius:5px;text-decoration:none;background:' . $x[1] . ';color:' . $x[2] . (OG_THEME === $k ? ';outline:3px solid #000' : '') . '">' . $x[0] . '</a>';
  $h = str_replace('</body>', $sw . '</div></body>', $h);
  $h = str_replace('__V__', OG_THEME, $h);
  return preg_replace('/<\/head>/', '<meta name="robots" content="noindex,nofollow"></head>', $h, 1);
});
include __DIR__ . '/new_' . $pg[$q] . '.php';

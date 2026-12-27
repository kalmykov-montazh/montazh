<?php
// Картинка-превью з поточним курсом (для посилань у Telegram, Viber, Facebook). Кеш до зміни курсу
date_default_timezone_set('Europe/Kyiv');
$r = json_decode(@file_get_contents(__DIR__ . '/rates.json'), true);
$cache = __DIR__ . '/_data/og_cache.jpg';
$key = __DIR__ . '/_data/og_cache.key';
$k = md5(json_encode($r) . '9');
header('Content-Type: image/jpeg');
header('Cache-Control: public, max-age=600');
if (file_exists($cache) && @file_get_contents($key) === $k) { readfile($cache); exit; }
$im = @imagecreatefrompng(__DIR__ . '/og_bg.png');
if (!$im || !$r) { readfile(__DIR__ . '/og.jpg'); exit; }
$f8 = __DIR__ . '/og_i800.otf'; $f6 = __DIR__ . '/og_i600.otf';
$teal = imagecolorallocate($im, 0, 74, 80);
$brown = imagecolorallocate($im, 121, 82, 27);
$ivory = imagecolorallocate($im, 255, 244, 214);
function ctext($im, $size, $x, $y, $col, $font, $t) {
    $b = imagettfbbox($size, 0, $font, $t);
    imagettftext($im, $size, 0, (int)round($x - ($b[2] + $b[0]) / 2), $y, $col, $font, $t);
}
foreach (['USD', 'EUR', 'PLN'] as $i => $c) {
    if (!isset($r[$c])) continue;
    $x = 24 + $i * 390;
    ctext($im, 34, $x + 100, 567, $teal, $f8, number_format($r[$c]['buy'], 2, ',', ''));
    ctext($im, 34, $x + 272, 567, $brown, $f8, number_format($r[$c]['sell'], 2, ',', ''));
}
$upd = !empty($r['updated']) ? 'Станом на ' . substr($r['updated'], 0, 5) . ' ' . substr($r['updated'], 11, 5) : 'Курс сьогодні';
ctext($im, 19, 600, 456, $ivory, $f6, $upd . '  ·  курс від $500');
ob_start(); imagejpeg($im, null, 88); $jpg = ob_get_clean(); imagedestroy($im);
@file_put_contents($cache, $jpg); @file_put_contents($key, $k);
echo $jpg;

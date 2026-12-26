<?php
// obmen-gagarina.site/krm.php?k=likhtar — товари магазинів зі статей (26.12.2026, рішення Євгена). Webgains, AliExpress, мітка obmen.
// Тільки значення зі списку, стороннього адреса підставити не можна. Зникла програма — міняємо тут, статті не чіпаємо
$T = ['likhtar' => 'wholesale-rechargeable-headlamp', 'lampa' => 'wholesale-rechargeable-led-lamp', 'kabel' => 'wholesale-router-12v-usb-cable', 'adapter' => 'wholesale-travel-adapter', 'valiza' => 'wholesale-cabin-bag-40x30x20'];
$k = isset($_GET['k']) && is_string($_GET['k']) ? $_GET['k'] : '';
if (!isset($T[$k])) { http_response_code(404); exit('Not found'); }
$u = 'https://assets.ikhnaie.me/click.html?wgcampaignid=1753132&wgprogramid=9289&clickref=obmen&wgtarget=' . rawurlencode('https://www.aliexpress.com/w/' . $T[$k] . '.html');
header('Cache-Control: no-store'); header('X-Robots-Tag: noindex, nofollow'); header('Location: ' . $u, true, 302);

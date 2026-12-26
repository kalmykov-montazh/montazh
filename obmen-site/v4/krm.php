<?php
// obmen-gagarina.site/krm.php?k=svitlo — AliExpress через CJ (26.12.2026, «так» Євгена). Площадка 101970876 (сайт обмінки), програма 7711902 Global, Україна в списку країн.
// sid = obmen-<стаття>: у звіті CJ видно переходи й замовлення. Тільки готове посилання CJ на головну, саморобні посилання на товари не ставити
$T = ['svitlo', 'dorozhnie'];
$k = isset($_GET['k']) && is_string($_GET['k']) ? $_GET['k'] : '';
if (in_array($k, ['likhtar', 'lampa', 'kabel'], true)) $k = 'svitlo';
if (!in_array($k, $T, true)) { http_response_code(404); exit('Not found'); }
header('Cache-Control: no-store'); header('X-Robots-Tag: noindex, nofollow');
header('Location: https://www.anrdoezrs.net/click-101970876-17242061?sid=obmen-' . $k, true, 302);

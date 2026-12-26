<?php
// Лічильник партнерських кліків по сторінках (27.12.2026). Пише в _data/partner-РРРР-ММ.log: час, сервіс, сторінка, місце, телефон чи компʼютер. Без IP і cookies
date_default_timezone_set('Europe/Kiev'); http_response_code(204);
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') exit;
$o = (string)($_SERVER['HTTP_ORIGIN'] ?? ''); if ($o !== '' && $o !== 'https://obmen-gagarina.site') exit;
$j = json_decode((string)file_get_contents('php://input', false, null, 0, 600), true); if (!is_array($j)) exit;
$g = function ($k) use ($j) { return isset($j[$k]) && is_string($j[$k]) ? $j[$k] : ''; };
$s = $g('s'); $p = $g('p'); $m = $g('m');
if (!preg_match('~^[a-z0-9-]{2,24}$~D', $s) || !preg_match('~^/[a-z0-9/_.-]{0,110}$~D', $p) || !in_array($m, ['calc', 'page'], true)) exit;
$f = __DIR__ . '/_data/partner-' . date('Y-m') . '.log'; if (is_file($f) && filesize($f) > 3000000) exit;
$d = preg_match('/Mobi|Android/i', (string)($_SERVER['HTTP_USER_AGENT'] ?? '')) ? 'mob' : 'pc';
@file_put_contents($f, date('Y-m-d H:i:s') . "\t$s\t$p\t$m\t$d\n", FILE_APPEND | LOCK_EX);

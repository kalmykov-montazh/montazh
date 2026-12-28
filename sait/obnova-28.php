<?php
// Разовая сверка _sync.php с версией из GitHub (28.12.2026). Показывает только отличающиеся строки, длинные слова спрятаны. Удаляет себя
header('Content-Type: text/plain; charset=utf-8');
$a = preg_split('/\r?\n/', (string)@file_get_contents('https://raw.githubusercontent.com/kalmykov-montazh/montazh/dde6cac6/hosting-netx/_sync.php'));
$t = file_get_contents(__DIR__ . '/_sync.php'); $b = preg_split('/\r?\n/', $t);
$m = function ($s) { return preg_replace('/[A-Za-z0-9_\-]{24,}/', '[скрыто]', $s); };
echo 'CRLF ', substr_count($t, "\r\n"), ', строк ', count($a), ' и ', count($b), "\n";
foreach (array_diff($b, $a) as $i => $l) echo 'server ', $i + 1, ': ', $m($l), "\n"; foreach (array_diff($a, $b) as $i => $l) echo 'github ', $i + 1, ': ', $m($l), "\n";
@unlink(__FILE__);

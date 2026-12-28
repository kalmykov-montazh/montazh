<?php
// Разовая замена _sync.php на версию из GitHub (28.12.2026). Берёт только файл с известным отпечатком, потом удаляет себя
$f = __DIR__ . '/_sync.php'; $d = @file_get_contents('https://raw.githubusercontent.com/kalmykov-montazh/montazh/main/hosting-netx/_sync.php');
if (hash('sha256', (string)$d) !== '6b46cdb46cc63afacb54932ccaa6b0388234025e51adb38edb704f40f6ebb5a0') exit('GitHub: ne ta versiya');
$c = hash_file('sha256', $f); if ($c === '6b46cdb46cc63afacb54932ccaa6b0388234025e51adb38edb704f40f6ebb5a0') { @unlink(__FILE__); exit('uzhe stoit'); }
if (strpos($c, '7dda2fb05129') !== 0) exit('na servere drugaya versiya');
@copy($f, __DIR__ . '/_data/_sync-20261228.bak'); file_put_contents("$f.tmp", $d); rename("$f.tmp", $f); @unlink(__FILE__); echo 'gotovo';

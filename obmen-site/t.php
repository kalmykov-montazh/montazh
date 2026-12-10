<?php
// obmen-gagarina.site/t.php?s=<піддомен>&c=<код>&erid=… — партнерські посилання Travelpayouts без домену tpk.ro (10.12.2026).
// Avast/AVG внесли короткий домен Travelpayouts *.tpk.ro у чорний список — у відвідувачів з цим антивірусом кнопки
// «Готелі», «Трансфер», eSIM тощо не відкривались. Сервер сам відкриває коротке посилання, бере повне tp.media/r?…
// з нашим marker і проєктом і веде людину туди. Відповідь tp.media пам'ятаємо 7 днів (_data/tp-cache.json).
$s = strtolower(preg_replace('/[^A-Za-z0-9_-]/', '', $_GET['s'] ?? ''));
$c = preg_replace('/[^A-Za-z0-9]/', '', $_GET['c'] ?? '');
$e = preg_replace('/[^A-Za-z0-9]/', '', $_GET['erid'] ?? '');
if ($s === '' || $c === '' || strlen($s) > 40 || strlen($c) > 24) { http_response_code(404); exit('Not found'); }
$short = 'https://' . ($s === '_' ? '' : $s . '.') . 'tpk.ro/' . $c . ($e !== '' ? '?erid=' . $e : '');
$cf = __DIR__ . '/_data/tp-cache.json';
$cache = is_file($cf) ? (json_decode(@file_get_contents($cf), true) ?: []) : [];
$key = "$s/$c/$e";
if (!empty($cache[$key]) && time() - ($cache[$key]['t'] ?? 0) < 604800) go($cache[$key]['u']);
$loc = ''; $url = $short;
for ($i = 0; $i < 3; $i++) {
  $h = curl_init($url);
  curl_setopt_array($h, [CURLOPT_RETURNTRANSFER => 1, CURLOPT_HEADER => 1, CURLOPT_NOBODY => 0, CURLOPT_FOLLOWLOCATION => 0, CURLOPT_TIMEOUT => 8,
    CURLOPT_USERAGENT => $_SERVER['HTTP_USER_AGENT'] ?? 'Mozilla/5.0']);
  $r = curl_exec($h); $hs = curl_getinfo($h, CURLINFO_HEADER_SIZE); curl_close($h);
  if ($r === false || !preg_match('/^location:\s*(\S+)/im', substr($r, 0, $hs), $m)) break;
  $l = trim($m[1]);
  if (strpos($l, 'http') !== 0) $l = 'https://' . parse_url($url, PHP_URL_HOST) . $l;
  $url = $l;
  if (!preg_match('/(^|\.)tpk\.ro$/i', parse_url($url, PHP_URL_HOST) ?: '')) { $loc = $url; break; }
}
if ($loc === '') go($short);
if (strpos($loc, 'https://tp.media/') === 0) {
  $cache[$key] = ['u' => $loc, 't' => time()];
  @file_put_contents($cf, json_encode($cache, JSON_UNESCAPED_SLASHES));
}
go($loc);
function go($u) { header('Cache-Control: no-store'); header('X-Robots-Tag: noindex, nofollow'); header('Location: ' . $u, true, 302); exit; }

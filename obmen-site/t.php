<?php
// obmen-gagarina.site/t.php?s=<піддомен>&c=<код>&erid=… — партнерські посилання Travelpayouts без домену tpk.ro (10.12.2026).
// Avast/AVG внесли короткий домен Travelpayouts *.tpk.ro у чорний список — у відвідувачів з цим антивірусом кнопки
// «Готелі», «Трансфер», eSIM тощо не відкривались. Сервер сам відкриває коротке посилання, бере повне tp.media/r?…
// з нашим marker і проєктом і веде людину туди. Відповідь tp.media пам'ятаємо 7 днів (_data/tp-cache.json).
// ЗАХИСТ (28.12.2026): erid з адреси НЕ читаємо, його може підставити будь-хто. Свій erid беремо зі списку $ERID,
// нове посилання працює і без рядка в списку. У кеші до 100 записів. Нових запитів до Travelpayouts за годину:
// 15 з однієї адреси, 60 усього. Понад межу сервер не звертається, людину веде на коротке посилання.
$ERID = [
  '_/JL1aw7I4' => '', 'airalo/yewyypFS' => '', 'autoeurope/xafmmmCE' => '2VtzqvskUKH', 'radicalstorage/8vQuy2Yy' => '', 'tiqets/RYnUEmyx' => '', 'yesim/hqDJ19GF' => '',
  '_/3NLcGGnd' => '', 'airalo/NmyLtxze' => '', 'airalo/PgwbtcYW' => '', 'radicalstorage/sGwhMNxa' => '', 'tiqets/PzFHbXTy' => '', 'yesim/BI0dV1Hy' => '', 'yesim/PXE3l8no' => '',
];
// 30.12.2026: у статтях старі коди, які могли бути створені від іншого проєкту. Міняємо на посилання проєкту Obmen-gagarina (605560),
// бо Travelpayouts рахує кожен сайт окремим проєктом. Trip.com і GetYourGuide для цього сайту не схвалені, з сайту прибрані.
$ZAMINA = [
  '_/aOxEJWVl' => 'JL1aw7I4', 'airalo/hpwIoKAX' => 'yewyypFS', 'autoeurope/0rboGHqQ' => 'xafmmmCE',
  'radicalstorage/GETely1E' => '8vQuy2Yy', 'tiqets/a8zFSilw' => 'RYnUEmyx', 'yesim/zUjs2mVk' => 'hqDJ19GF',
];
// 31.12.2026: сторінка партнера мовою нашої сторінки. l=ru у посиланні або людина прийшла з /ru/. Немає у партнера української — ведемо на російську, не на англійську (рішення Євгена 31.12.2026)
$MOVA = [
  'uk' => ['airalo/yewyypFS' => 'NmyLtxze', 'yesim/hqDJ19GF' => 'BI0dV1Hy', 'tiqets/RYnUEmyx' => 'PzFHbXTy', '_/JL1aw7I4' => '3NLcGGnd', 'radicalstorage/8vQuy2Yy' => 'sGwhMNxa'],
  'ru' => ['airalo/yewyypFS' => 'PgwbtcYW', 'yesim/hqDJ19GF' => 'PXE3l8no', 'tiqets/RYnUEmyx' => 'PzFHbXTy', '_/JL1aw7I4' => '3NLcGGnd', 'radicalstorage/8vQuy2Yy' => 'sGwhMNxa'],
];
const TP_KESH = 100, TP_IP = 15, TP_USI = 60;
$s = strtolower(par('s')); $c = par('c');
if (!preg_match('/^(_|[a-z0-9][a-z0-9-]{0,39})$/D', $s) || !preg_match('/^[A-Za-z0-9]{1,24}$/D', $c)) { http_response_code(404); exit('Not found'); }
$c = $ZAMINA["$s/$c"] ?? $c;
$mova = par('l') === 'ru' || preg_match('~^https://obmen-gagarina\.site/ru(/|$)~', (string)($_SERVER['HTTP_REFERER'] ?? '')) ? 'ru' : 'uk';
$c = $MOVA[$mova]["$s/$c"] ?? $c; $key = "$s/$c"; $e = $ERID[$key] ?? '';
$short = 'https://' . ($s === '_' ? '' : $s . '.') . 'tpk.ro/' . $c . ($e !== '' ? '?erid=' . $e : '');
$cf = __DIR__ . '/_data/tp-cache.json';
$cache = is_file($cf) ? (json_decode(@file_get_contents($cf), true) ?: []) : [];
if (!empty($cache[$key]['u']) && time() - ($cache[$key]['t'] ?? 0) < 604800) go($cache[$key]['u']);
if (!mozhna()) go($cache[$key]['u'] ?? $short);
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
  $cache = array_filter($cache, fn($z) => time() - ($z['t'] ?? 0) < 604800);
  if (isset($ERID[$key]) || count($cache) < TP_KESH - count($ERID)) {
    $cache[$key] = ['u' => $loc, 't' => time()];
    @file_put_contents($cf, json_encode($cache, JSON_UNESCAPED_SLASHES), LOCK_EX);
  }
}
go($loc);
function par($n) { $v = $_GET[$n] ?? ''; return is_string($v) ? $v : ''; }
// Лічильник запитів до Travelpayouts за поточну годину. Адреси зберігаємо відбитком, щогодини файл починається заново
function mozhna() {
  $f = @fopen(__DIR__ . '/_data/tp-limit.json', 'c+'); if (!$f || !flock($f, LOCK_EX)) return true;
  $g = intdiv(time(), 3600); $d = json_decode(stream_get_contents($f), true);
  if (!is_array($d) || ($d['g'] ?? 0) !== $g) $d = ['g' => $g, 'n' => 0, 'ip' => []];
  $ip = substr(hash('sha256', $g . '|' . ($_SERVER['REMOTE_ADDR'] ?? '')), 0, 16);
  $ok = $d['n'] < TP_USI && ($d['ip'][$ip] ?? 0) < TP_IP;
  if ($ok) { $d['n']++; $d['ip'][$ip] = ($d['ip'][$ip] ?? 0) + 1; ftruncate($f, 0); rewind($f); fwrite($f, json_encode($d)); }
  fclose($f); return $ok;
}
function go($u) { header('Cache-Control: no-store'); header('X-Robots-Tag: noindex, nofollow'); header('Location: ' . $u, true, 302); exit; }

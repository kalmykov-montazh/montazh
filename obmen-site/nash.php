<?php
// obmen-gagarina.site/nash.php — посилання на наш сайт бронювання hotels.kalmykovgroup.com (26.12.2026, рішення Євгена).
// ?k=avia&z=KRK&d=ROM — рейси з міста в місто; ?k=avia — пошук рейсів; ?k=hotel&m=krakow — готелі міста; ?k=hotel — пошук готелів. l=ru — російською.
// Дати рахуються самі (через 30 днів), тому посилання в статтях не старіють. Тільки значення зі списків, стороннього адреса підставити не можна.
$B = 'https://hotels.kalmykovgroup.com';
$A = ['KRK' => 'Krakow', 'WAW' => 'Warsaw', 'RZE' => 'Rzeszow', 'BER' => 'Berlin', 'BUD' => 'Budapest', 'PRG' => 'Prague', 'ROM' => 'Rome', 'VIE' => 'Vienna', 'VLC' => 'Valencia', 'BCN' => 'Barcelona', 'MAD' => 'Madrid', 'AGP' => 'Malaga', 'ALC' => 'Alicante'];
$H = ['krakow' => ['ChIJ0RhONcBEFkcRv4pHdrW2a7Q', 'Kraków'], 'warsaw' => ['ChIJAZ-GmmbMHkcR_NPqiCq-8HI', 'Warsaw'], 'berlin' => ['ChIJAVkDPzdOqEcRcDteW0YgIQQ', 'Berlin'],
  'budapest' => ['ChIJyc_U0TTDQUcRYBEeDCnEAAQ', 'Budapest'], 'prague' => ['ChIJi3lwCZyTC0cRkEAWZg-vAAQ', 'Prague'], 'rome' => ['ChIJu46S-ZZhLxMROG5lkwZ3D7k', 'Rome'],
  'vienna' => ['ChIJn8o2UZ4HbUcRRluiUYrlwv0', 'Vienna'], 'valencia' => ['ChIJb7Dv8ExPYA0ROR1_HwFRo7Q', 'Valencia'], 'barcelona' => ['ChIJ5TCOcRaYpBIRCmZHTz37sEQ', 'Barcelona'], 'madrid' => ['ChIJgTwKgJcpQg0RaSKMYcHeNsQ', 'Madrid']];
$g = function ($k) { return isset($_GET[$k]) && is_string($_GET[$k]) ? $_GET[$k] : ''; };
$c = ['language' => $g('l') === 'ru' ? 'ru' : 'uk', 'currency' => 'EUR'];
$d1 = gmdate('Y-m-d', time() + 30 * 86400); $d2 = gmdate('Y-m-d', time() + 37 * 86400); $d3 = gmdate('Y-m-d', time() + 33 * 86400);
$z = $g('z'); $d = $g('d'); $m = $g('m');
if ($g('k') === 'hotel') {
  $u = isset($H[$m]) ? '/hotels?' . http_build_query(['placeId' => $H[$m][0], 'name' => $H[$m][1], 'checkin' => $d1, 'checkout' => $d3, 'rooms' => 1, 'adults' => 2, 'occupancies' => base64_encode('[{"adults":2,"children":[]}]')] + $c) : '/?' . http_build_query($c);
} elseif ($g('k') === 'avia') {
  $u = isset($A[$z], $A[$d]) && $z !== $d ? '/flights/journeys?' . http_build_query($c + ['adults' => 1, 'children' => 0, 'infants' => 0, 'maxStops' => -1, 'tripType' => 'round-trip',
    'outOrigin' => $z, 'outOriginName' => $A[$z], 'outDestination' => $d, 'outDestinationName' => $A[$d], 'outDate' => $d1,
    'inOrigin' => $d, 'inOriginName' => $A[$d], 'inDestination' => $z, 'inDestinationName' => $A[$z], 'inDate' => $d2]) : '/flights?' . http_build_query($c + ['outOrigin' => 'KRK', 'outOriginName' => 'Krakow']); // без цього форма ставить звідки Валенсію
} else { http_response_code(404); exit('Not found'); }
header('Cache-Control: no-store'); header('X-Robots-Tag: noindex, nofollow'); header('Location: ' . $B . $u, true, 302);

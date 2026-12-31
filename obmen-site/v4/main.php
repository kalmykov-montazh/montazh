<?php
// Головна сторінка (26.12.2026, дизайн v4). Раніше віддавала index.html, тепер це сама сторінка; старий index.html — у _backup_20261030
require __DIR__ . '/shell.php';
header('Content-Type: text/html; charset=utf-8');
header('Cache-Control: no-cache');
$r = current_rates();
$og = 'https://obmen-gagarina.site/og.php?v=' . (int)@filemtime(__DIR__ . '/rates.json');
$faq = [
 ['Як зафіксувати курс?', 'Подивіться курс на сайті й зателефонуйте: +380 50 313 00 02 або +380 68 458 00 02. Уточнимо суму й наявність валюти, курс тримаємо 1 годину — за цей час приїжджайте.'],
 ['Чому курс на меншу суму інший?', 'На сайті курс для обміну від $500. Якщо сума менша — купівля на 0,10 грн дешевше, продаж на 0,10 грн дорожче.'],
 ['Чи приймаєте зношені купюри?', 'Так, практично будь-які зношені й пошкоджені купюри. Комісія залежить від стану купюри, домовляємося індивідуально.'],
 ['Чи можна заздалегідь дізнатися, чи є потрібна сума?', 'Так, зателефонуйте — підкажемо, чи є потрібна валюта і сума, і відкладемо її для вас.'],
 ['Де ви знаходитесь і чи є де поставити авто?', 'Харків, Аерокосмічний проспект (Гагаріна), 41/2, район скляного переходу. Поруч велика парковка.'],
 ['Ви працюєте у вихідні?', 'Так, щодня з 09:00 до 18:45, без вихідних. Зачинено лише 1 січня.'],
 ['Чи працюєте з криптовалютою?', 'Ні. Працюємо лише з готівковою валютою: долар, євро, злотий.'],
];
$news = array_slice(news_all(), 0, 3);
$J = JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG;
$ny = (int)date('n') === 1 && (int)date('j') === 1 ? (int)date('Y') : (int)date('Y') + 1;
?><!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><?= $r ? '$ ' . og_num($r['USD']['buy'], 'USD') . ' / ' . og_num($r['USD']['sell'], 'USD') . ' — ' : '' ?><?= og_t('Обмін валют Харків на Гагаріна: курс долара, євро, злотого', 'Обмен валют Харьков на Гагарина: курс доллара, евро, злотого') ?></title>
<meta name="description" content="<?= og_t('Обмін валют у Харкові на Гагаріна, 41/2: курс долара, євро і злотого онлайн, вигідніший курс від $500. Щодня 09:00–18:45, окрема кімната, паркування', 'Обмен валют в Харькове на Гагарина, 41/2: курс доллара, евро и злотого онлайн, более выгодный курс от $500. Ежедневно 09:00–18:45, отдельная комната, парковка') ?>">
<link rel="canonical" href="https://obmen-gagarina.site/">
<link rel="alternate" hreflang="uk" href="https://obmen-gagarina.site/">
<link rel="alternate" hreflang="ru" href="https://obmen-gagarina.site/ru/">
<link rel="alternate" hreflang="x-default" href="https://obmen-gagarina.site/">
<meta name="google-site-verification" content="wafhROsnIe6nnw7P6noEa4XRCxk7DatYYnuSHOyoo10" />
<meta property="og:title" content="Обмін валют Харків на Гагаріна: курс долара, євро, злотого">
<meta property="og:description" content="<?= og_t('Курс долара, євро і злотого онлайн. Вигідніший курс від $500. Щодня 09:00–18:45', 'Курс доллара, евро и злотого онлайн. Более выгодный курс от $500. Ежедневно 09:00–18:45') ?>">
<meta property="og:url" content="https://obmen-gagarina.site/">
<meta property="og:type" content="website">
<meta property="og:image" content="<?= $og ?>">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="uk_UA">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="<?= $og ?>">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="Обмін Гагаріна">
<script type="application/ld+json"><?= json_encode(['@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(function ($q) { return ['@type' => 'Question', 'name' => $q[0], 'acceptedAnswer' => ['@type' => 'Answer', 'text' => $q[1]]]; }, $faq)], $J) ?></script>
<script type="application/ld+json"><?= json_encode(['@context' => 'https://schema.org', '@type' => 'FinancialService', 'name' => 'Обмін Валют на Гагаріна', 'url' => 'https://obmen-gagarina.site/', 'image' => 'https://obmen-gagarina.site/foto/fasad.jpg', 'telephone' => [OG_TEL1, OG_TEL2], 'address' => ['@type' => 'PostalAddress', 'streetAddress' => 'Аерокосмічний просп. (Гагаріна), 41/2', 'addressLocality' => 'Харків', 'addressCountry' => 'UA'], 'geo' => ['@type' => 'GeoCoordinates', 'latitude' => 49.9762605, 'longitude' => 36.25439733], 'openingHoursSpecification' => [['@type' => 'OpeningHoursSpecification', 'dayOfWeek' => ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'], 'opens' => '09:00', 'closes' => '18:45']], 'specialOpeningHoursSpecification' => [['@type' => 'OpeningHoursSpecification', 'opens' => '00:00', 'closes' => '00:00', 'validFrom' => $ny . '-01-01', 'validThrough' => $ny . '-01-01']], 'sameAs' => ['https://t.me/obmen_gagarina', 'https://www.instagram.com/obmen_gagarina/', 'https://www.facebook.com/obmengagarina']], $J) ?></script>
<?php og_head(); ?>
</head>
<body class="home">
<?php og_info(true); og_header(); ?>
<main class="w">
<div class="top tri"><?php og_board(); og_calc(); og_call(); og_vis(); ?></div>
<?php og_facts('h2'); ?>

<section class="where" id="kontakty">
<div class="ph"><figure class="p1"><img src="/foto/fasad.jpg" alt="Обмін валют на Гагаріна: фасад і паркування біля входу" width="960" height="540"><figcaption>Фасад. Авто можна поставити прямо біля входу</figcaption></figure>
<figure class="p4"><img src="/foto/nash-vhid.jpg" alt="Вхід до обміну валют на Гагаріна" width="720" height="540" loading="lazy"><figcaption>Вхід до обміну валют на Гагаріна</figcaption></figure>
<figure><img src="/foto/lichylnyk.jpg" alt="Лічильник банкнот" width="720" height="540" loading="lazy"><figcaption>Лічильник банкнот</figcaption></figure>
<figure><img src="/foto/detektor.jpg" alt="Детектор для перевірки купюр" width="720" height="540" loading="lazy"><figcaption>Детектор для перевірки купюр</figcaption></figure></div>
<div class="card cont"><h2>Як нас знайти</h2>
<ul class="cl"><li><?= og_ico('map-pin') ?><p><b>Харків, Аерокосмічний просп. (Гагаріна), 41/2</b><span data-noi18n="1"><?= og_t('Район скляного переходу, поруч Нова пошта, відділення №11', 'Район стеклянного перехода, рядом Новая почта, отделение №11') ?></span></p></li>
<li><?= og_ico('phone') ?><p><a href="tel:<?= OG_TEL1 ?>">+380 50 313 00 02</a><a href="tel:<?= OG_TEL2 ?>">+380 68 458 00 02</a></p></li>
<li><?= og_ico('clock') ?><p><b>Щодня 09:00–18:45</b><span>Без вихідних, зачинено лише 1 січня</span></p></li></ul>
<?php og_write(); ?>
<details class="vid"><summary data-noi18n="1"><?= og_t('Відео: як нас знайти, 10 секунд', 'Видео: как нас найти, 10 секунд') ?></summary><video controls playsinline muted preload="none" width="720" height="1280" poster="/foto/yak-nas-znaity.jpg" src="/foto/yak-nas-znaity.mp4"></video></details>
<div class="map" data-src="https://www.openstreetmap.org/export/embed.html?bbox=36.2494%2C49.9737%2C36.2594%2C49.9787&amp;layer=mapnik&amp;marker=49.9762605%2C36.25439733"></div>
<a class="btn line" href="https://www.google.com/maps/dir/?api=1&amp;destination=49.9762605,36.25439733" target="_blank" rel="noopener"><?= og_ico('navigation') ?><span>Прокласти маршрут</span></a></div>
</section>

<?php og_chart(); og_channel(); ?>

<section class="part sec-alt"><div class="sh"><h2>Корисне для подорожей</h2><a class="all" href="/poyizdky"><span>Усі сервіси для подорожей</span><?= og_ico('arrow-right') ?></a></div>
<div class="pg"><?php
$l = og_ru() ? '&l=ru' : '';
og_partner('p-avia.jpg', 'Kalmykov Group', 'Авіаквитки', 'Сотні авіакомпаній в одному пошуку', '/nash.php?k=avia' . $l, 'nash-avia');
og_partner('p-hotel.jpg', 'Kalmykov Group', 'Готелі та житло', 'Готелі й апартаменти по всьому світу', '/nash.php?k=hotel' . $l, 'nash-hotel');
og_partner('p-esim.jpg', 'Airalo', 'eSIM за кордоном', 'Інтернет без роумінгу', '/t.php?s=airalo&c=hpwIoKAX&erid=2VtzqveQanB', 'airalo');
og_partner('p-transfer.jpg', 'Welcome Pickups', 'Трансфер з аеропорту', 'Ціна відома заздалегідь', '/t.php?s=_&c=aOxEJWVl&erid=2VtzqvbScDV', 'welcomepickups');
og_partner('p-avto.jpg', 'DiscoverCars', 'Оренда авто в Європі', 'Сотні прокатів в одному пошуку', 'https://www.discovercars.com/ru' . (og_ru() ? 'ru' : '') . '?a_aid=kalmykovgroup', 'discovercars');
og_partner('p-muzei.jpg', 'Tiqets', og_t('Квитки в музеї', 'Билеты в музеи'), og_t('Музеї та пам’ятки, квиток у телефоні', 'Музеи и достопримечательности, билет в телефоне'), '/t.php?s=tiqets&c=a8zFSilw&erid=2VtzqvcvbVq', 'tiqets');
?></div></section>

<section class="read"><div class="nw"><div class="sh"><h2>Чому змінюється курс</h2><a class="all" href="/novyny"><span>Усі новини</span><?= og_ico('arrow-right') ?></a></div><?php og_news_cards($news); ?></div>
<div class="ar"><div class="sh"><h2>Корисне про валюту і поїздки</h2><a class="all" href="/korysne"><span>Усі статті</span><?= og_ico('arrow-right') ?></a></div><ul class="card al">
<li><a href="/korysne/yak-pereviryty-dolar-na-spravzhnist">Як перевірити долар на справжність</a></li>
<li><a href="/korysne/znosheni-kupiury-chy-prymut">Зношені та порвані купюри: чи приймуть</a></li>
<li><a href="/korysne/yaku-valyutu-braty-za-kordon">Яку валюту брати за кордон</a></li>
<li><a href="/korysne/yak-pereviryty-yevro-na-spravzhnist">Як перевірити євро на справжність</a></li>
<li><a href="/korysne/yak-pereviryty-zlotyi-na-spravzhnist">Як перевірити злотий на справжність</a></li>
<li><a href="/korysne/yidete-za-kordon-chek-lyst">Чек-лист перед поїздкою за кордон</a></li>
<li><a href="/korysne/poyizdka-do-krakova-z-kharkova">Поїздка до Кракова з Харкова</a></li>
<li><a href="/korysne/skilky-koshtuye-tyzhden-u-polshchi">Скільки коштує тиждень у Польщі</a></li></ul></div></section>

<section class="faq sec-alt"><h2>Питання й відповіді</h2><div class="card fq"><?php foreach ($faq as $q) echo '<details><summary>' . e($q[0]) . '</summary><p>' . e($q[1]) . '</p></details>'; ?></div></section>

</main>
<?php og_footer(OG_AD); ?>
</body>
</html>

<?php
// Сторінка «Сервіси для поїздок» (дизайн v4, 26.12.2026). Українська — /poyizdky, російська — /ru/poyizdky через ru.php.
// Тільки сервіси без російського коріння (правило 26.12.2026). Посилання — через t.php з міткою obmen
require_once __DIR__ . '/shell.php';
function t($ua, $ru) { return og_ru() ? $ru : $ua; }
$slug = ''; $item = null;
$title = t('Сервіси для поїздок за кордон: eSIM, авіаквитки, готелі — Обмін валют на Гагаріна', 'Сервисы для поездок за границу: eSIM, авиабилеты, отели — Обмен валют на Гагарина');
$desc = t('Сервіси для поїздки з Харкова за кордон: авіаквитки, готелі, eSIM без роумінгу, трансфер, оренда авто, компенсація за затримку рейсу', 'Сервисы для поездки из Харькова за границу: авиабилеты, отели, eSIM без роуминга, трансфер, аренда авто, компенсация за задержку рейса');
$canon = SITE_URL . '/poyizdky';
$S = [
 [t('Квитки та житло', 'Билеты и жильё'), [
  ['p-avia.jpg', 'Trip.com', t('Авіаквитки', 'Авиабилеты'), t('Рейси з Варшави, Кракова, Жешува та інших міст', 'Рейсы из Варшавы, Кракова, Жешува и других городов'), '/t.php?s=trip&c=Ja5tTGGB&erid=2Vtzqwjgr3R', 'trip-avia'],
  ['p-hotel.jpg', 'Trip.com', t('Готелі та житло', 'Отели и жильё'), t('Готелі й апартаменти по всьому світу', 'Отели и апартаменты по всему миру'), '/t.php?s=trip&c=1DeF1SSj&erid=2Vtzqwjgr3R', 'tripcom'],
  ['p-basein.jpg', 'Vio.com', t('Порівняння цін на готелі', 'Сравнение цен на отели'), t('Ціни на той самий готель на різних сайтах', 'Цены на один и тот же отель на разных сайтах'), '/t.php?s=vio&c=Kv0gY6yp&erid=2VtzqwWLxWK', 'viocom']]],
 [t('Інтернет і дорога', 'Интернет и дорога'), [
  ['p-esim.jpg', 'Airalo', t('eSIM за кордоном', 'eSIM за границей'), t('Пакет на тиждень чи місяць, по країні або на всю Європу', 'Пакет на неделю или месяц, по стране или на всю Европу'), '/t.php?s=airalo&c=hpwIoKAX&erid=2VtzqveQanB', 'airalo'],
  ['p-esim2.jpg', 'Yesim', t('eSIM для 200+ країн', 'eSIM для 200+ стран'), t('Ставиться через застосунок', 'Ставится через приложение'), '/t.php?s=yesim&c=zUjs2mVk&erid=2VtzqvYUdeo', 'yesim'],
  ['p-transfer.jpg', 'Welcome Pickups', t('Трансфер з аеропорту', 'Трансфер из аэропорта'), t('Водій зустріне, ціна відома заздалегідь', 'Водитель встретит, цена известна заранее'), '/t.php?s=_&c=aOxEJWVl&erid=2VtzqvbScDV', 'welcomepickups']]],
 [t('Оренда авто', 'Аренда авто'), [
  ['p-avto.jpg', 'DiscoverCars', t('Порівняння прокатів', 'Сравнение прокатов'), t('В умовах видно, чи беруть дебетову картку', 'В условиях видно, берут ли дебетовую карту'), 'https://www.discovercars.com/?a_aid=kalmykovgroup', 'discovercars'],
  ['p-kermo.jpg', 'Economybookings', t('Авто в аеропортах і містах', 'Авто в аэропортах и городах'), t('Порівнює ціни прокатників', 'Сравнивает цены прокатчиков'), '/t.php?s=economybookings&c=73XZkSEj', 'economybookings'],
  ['p-doroha.jpg', 'AutoEurope', t('Оренда авто в Європі', 'Аренда авто в Европе'), t('Базова страховка зазвичай уже в ціні', 'Базовая страховка обычно уже в цене'), '/t.php?s=autoeurope&c=0rboGHqQ&erid=2VtzqvskUKH', 'autoeurope']]],
 [t('На місці', 'На месте'), [
  ['p-misto.jpg', 'GetYourGuide', t('Екскурсії та тури', 'Экскурсии и туры'), t('Тури й квитки по всьому світу', 'Туры и билеты по всему миру'), '/t.php?s=getyourguide&c=phs4u9iX&erid=2VtzqwNw26b', 'getyourguide'],
  ['p-muzei.jpg', 'Tiqets', t('Квитки в музеї', 'Билеты в музеи'), t('Музеї та пам’ятки, квиток у телефоні', 'Музеи и достопримечательности, билет в телефоне'), '/t.php?s=tiqets&c=a8zFSilw&erid=2VtzqvcvbVq', 'tiqets'],
  ['p-valiza.jpg', 'Radical Storage', t('Камера схову', 'Камера хранения'), t('Залишити валізу на кілька годин у місті', 'Оставить чемодан на несколько часов в городе'), '/t.php?s=radicalstorage&c=GETely1E&erid=2VtzqvuETbd', 'radicalstorage']]],
 [t('Якщо рейс затримали', 'Если рейс задержали'), [
  ['p-reis.jpg', 'AirHelp', t('Компенсація за рейс', 'Компенсация за рейс'), t('За правилами ЄС може належати компенсація за затримку від 3 годин чи скасування', 'По правилам ЕС может полагаться компенсация за задержку от 3 часов или отмену'), '/t.php?s=airhelp&c=KDGVliyA&erid=2VtzqvkLXuZ', 'airhelp']]],
];
?><!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><?= e($title) ?></title>
<meta name="description" content="<?= e($desc) ?>">
<link rel="canonical" href="<?= e($canon) ?>">
<link rel="alternate" hreflang="uk" href="<?= e($canon) ?>">
<link rel="alternate" hreflang="ru" href="<?= e(preg_replace('~^https://obmen-gagarina\.site/(?!ru/)~', 'https://obmen-gagarina.site/ru/', $canon)) ?>">
<link rel="alternate" hreflang="x-default" href="<?= e($canon) ?>">
<?php if ($slug && !$item) echo '<meta name="robots" content="noindex">'; ?>
<meta property="og:type" content="<?= $item ? 'article' : 'website' ?>">
<meta property="og:title" content="<?= e($item ? $item['title'] : $title) ?>">
<meta property="og:description" content="<?= e($desc) ?>">
<meta property="og:url" content="<?= e($canon) ?>">
<meta property="og:locale" content="uk_UA">
<meta property="og:image" content="https://obmen-gagarina.site/og.php?d=<?= date('Ymd') ?>">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<?php og_head(); ?>
</head>
<body class="in trip">
<?php og_header(); og_info(false); ?>
<main class="w">
<div class="crumbs"><a href="/">Головна</a> › <?= t('Поїздки', 'Поездки') ?></div>
<h1><?= t('Сервіси для поїздок', 'Сервисы для поездок') ?></h1>
<p class="t"><?= t('Те, що знадобиться в дорозі за кордон: квитки, житло, інтернет, трансфер і авто. Ціни такі самі, як на сайтах сервісів', 'То, что пригодится в дороге за границу: билеты, жильё, интернет, трансфер и авто. Цены такие же, как на сайтах сервисов') ?></p>
<?php foreach ($S as $c) { echo '<section class="cat"><h2>' . e($c[0]) . '</h2><div class="pg">'; foreach ($c[1] as $p) og_partner($p[0], $p[1], $p[2], $p[3], $p[4], $p[5]); echo '</div></section>'; } ?>
<h2 class="s"><?= t('Валюта в дорогу', 'Валюта в дорогу') ?></h2>
<p class="t"><?= t('Долари, євро і злоті можна купити в нашому обміннику на Гагаріна щодня з 9:00 до 18:45, після дзвінка тримаємо курс годину', 'Доллары, евро и злотые можно купить в нашем обменнике на Гагарина ежедневно с 9:00 до 18:45, после звонка держим курс час') ?></p>
<div class="pills"><a class="btn line" href="/kurs-yevro-kharkiv">Курс євро</a><a class="btn line" href="/kurs-zlotoho-kharkiv">Курс злотого</a><a class="btn line" href="/korysne/yidete-za-kordon-chek-lyst">Чек-лист перед поїздкою за кордон</a></div>
<?php if (current_rates()): ?><div class="low"><?php og_board(false, 'Курс у нашому обміннику зараз'); ?><div class="call2"><a class="btn gold" href="tel:<?= OG_TEL1 ?>"><?= og_ico('phone') ?>+380 50 313 00 02</a><a class="btn line" href="tel:<?= OG_TEL2 ?>"><?= og_ico('phone') ?>+380 68 458 00 02</a></div></div><?php endif; ?>
</main>
<?php og_footer(t('Реклама. Посилання партнерські: якщо ви щось оформите за ними, сервіс платить невелику комісію, для вас ціна не змінюється', 'Реклама. Ссылки партнёрские: если вы что-то оформите по ним, сервис платит небольшую комиссию, для вас цена не меняется')); ?>
</body>
</html>

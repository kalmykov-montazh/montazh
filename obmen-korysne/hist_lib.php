<?php
// Таблиця «курс за останні дні» на сторінках курсу (24.12.2026). Дані — _data/rates_hist.json, їх пише rates.php
function kurs_hist_html($k) {
    $names = ['USD' => ['долара', 'доллара'], 'EUR' => ['євро', 'евро'], 'PLN' => ['злотого', 'злотого']];
    if (!isset($names[$k])) return '';
    $ru = defined('NEWS_LANG') && NEWS_LANG === 'ru';
    $h = json_decode((string)@file_get_contents(__DIR__ . '/_data/rates_hist.json'), true);
    if (!is_array($h)) return '';
    $days = [];
    foreach ($h as $x) {
        if (empty($x['t']) || empty($x[$k]) || !is_array($x[$k]) || count($x[$k]) < 2) continue;
        $days[substr($x['t'], 0, 10)] = [(float)$x[$k][0], (float)$x[$k][1]];
    }
    ksort($days);
    if (count($days) < 3) return '';
    $f = function ($v) { return number_format($v, 2, '.', ''); };
    $rows = ''; $prev = null; $list = [];
    foreach ($days as $d => $v) { $list[] = [$d, $v, $prev === null ? null : round($v[0] - $prev, 2)]; $prev = $v[0]; }
    foreach (array_reverse(array_slice($list, -10)) as $r) {
        $c = $r[2];
        $ch = !$c ? '—' : ($c > 0 ? '+' . $f($c) : '−' . $f(abs($c)));
        $rows .= '<tr><td>' . date('d.m.Y', strtotime($r[0])) . '</td><td>' . $f($r[1][0]) . '</td><td>' . $f($r[1][1]) . '</td><td>' . $ch . '</td></tr>';
    }
    $from = date('Y-m-d', time() - 30 * 86400);
    $m = array_filter($days, function ($d) use ($from) { return $d >= $from; }, ARRAY_FILTER_USE_KEY);
    $sum = '';
    if (count($m) > 2) {
        $b = array_column($m, 0); $s = array_column($m, 1);
        $sum = '<p class="t">' . ($ru
            ? 'За последние 30 дней покупка ' . $names[$k][1] . ' в нашем обменнике была от ' . $f(min($b)) . ' до ' . $f(max($b)) . ' грн, продажа от ' . $f(min($s)) . ' до ' . $f(max($s)) . ' грн.'
            : 'За останні 30 днів купівля ' . $names[$k][0] . ' в нашому обміннику була від ' . $f(min($b)) . ' до ' . $f(max($b)) . ' грн, продаж від ' . $f(min($s)) . ' до ' . $f(max($s)) . ' грн.') . '</p>';
    }
    return '<h2 class="s">' . ($ru ? 'Курс ' . $names[$k][1] . ' в Харькове за последние дни' : 'Курс ' . $names[$k][0] . ' в Харкові за останні дні') . '</h2>' . $sum
        . '<table class="rt"><tr><th>' . ($ru ? 'Дата' : 'Дата') . '</th><th>' . ($ru ? 'Покупка' : 'Купівля') . '</th><th>' . ($ru ? 'Продажа' : 'Продаж') . '</th><th>' . ($ru ? 'Изменение' : 'Зміна') . '</th></tr>' . $rows . '</table>'
        . '<p class="note">' . ($ru ? 'Последний курс каждого дня, обмен от $500, грн' : 'Останній курс кожного дня, обмін від $500, грн') . '</p>';
}

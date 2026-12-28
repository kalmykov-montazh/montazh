<?php
// Розділ «Корисне» (21.11.2026): статті беремо з GitHub (публічний репозиторій), кеш у _data/korysne.json на 20 хвилин.
// Нові статті кладе задача Claude у obmen-korysne/_src і збирає articles.json — на сайті нічого правити не треба.
require_once __DIR__ . '/news_lib.php';
const KORYSNE_SRC = 'https://raw.githubusercontent.com/kalmykov-montazh/montazh/main/obmen-korysne/articles.json';
function korysne_ru() { return defined('NEWS_LANG') && NEWS_LANG === 'ru'; }
// Статті приходять з відкритого сховища: лишаємо тільки звичайні теги тексту й посилання http(s), решту викидаємо
function korysne_html($h) {
    $h = strip_tags((string)$h, '<p><h2><h3><a><li><ul><ol><b><strong><i><em><br><div><table><thead><tbody><tr><th><td><span>');
    return preg_replace_callback('~<([a-z0-9]+)((?:\s[^>]*)?)>~i', function ($m) {
        $t = strtolower($m[1]); $o = '';
        if (preg_match_all('~\s(href|target|rel|class|id)="([^"]*)"~i', $m[2], $a, PREG_SET_ORDER)) foreach ($a as $x) {
            $k = strtolower($x[1]); if ($k === 'href' && ($t !== 'a' || !preg_match('~^(https://|/(?!/)|#|tel:\+)~', html_entity_decode($x[2], ENT_QUOTES)))) continue;
            $o .= ' ' . $k . '="' . $x[2] . '"'; }
        return '<' . $t . $o . '>'; }, $h);
}
function korysne_clean($a) {
    $o = []; foreach ($a as $n) { if (!is_array($n) || !preg_match('/^[a-z0-9-]{3,120}$/D', (string)($n['slug'] ?? ''))) continue;
        foreach (['title', 'desc', 'date', 'title_ru', 'desc_ru', 'html', 'html_ru'] as $k) if (!isset($n[$k]) || !is_string($n[$k])) continue 2;
        $n['html'] = korysne_html($n['html']); $n['html_ru'] = korysne_html($n['html_ru']); $o[] = $n; }
    return $o;
}
function korysne_all() {
    $f = __DIR__ . '/_data/korysne.json';
    $old = file_exists($f) ? json_decode(file_get_contents($f), true) : null;
    if (!is_array($old) || time() - filemtime($f) > 1200) {
        $ctx = stream_context_create(['http' => ['timeout' => 5, 'header' => "User-Agent: obmen-gagarina\r\n"]]);
        $raw = @file_get_contents(KORYSNE_SRC . '?t=' . floor(time() / 1200), false, $ctx);
        $new = $raw ? json_decode($raw, true) : null;
        $new = is_array($new) ? korysne_clean($new) : null; // 28.12.2026: приймаємо, тільки якщо статей не стало раптом удвічі менше
        if ($new && count($new) * 2 >= count(is_array($old) ? $old : [])) { @file_put_contents($f . '.tmp', json_encode($new, JSON_UNESCAPED_UNICODE)) && @rename($f . '.tmp', $f); $old = $new; }
        elseif (file_exists($f)) @touch($f);
    }
    $a = is_array($old) ? $old : [];
    if (korysne_ru()) foreach ($a as $i => $n) { $a[$i]['title'] = $n['title_ru']; $a[$i]['desc'] = $n['desc_ru']; $a[$i]['html'] = $n['html_ru']; }
    return $a;
}
function korysne_get($slug) { foreach (korysne_all() as $n) if ($n['slug'] === $slug) return $n; return null; }
function korysne_url($n) { return SITE_URL . (korysne_ru() ? '/ru' : '') . '/korysne/' . $n['slug']; }

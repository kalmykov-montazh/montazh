#!/usr/bin/env python3
# 21.12.2026 (решение Евгения после спора с Мус, пункт 2): новости RU/UA про ВНЖ, украинцев, временную защиту, TIE
# и регуляризацию сами дают ссылки на статьи про защиту и ВНЖ, чтобы эти статьи поднимались в Google.
# Новость не по теме блока не получает. Повторный запуск безопасен (метка data-zl).
# Запускается из tools/help_yurist.py (последний шаг любой сборки), можно вручную: python3 tools/zashchita_ssylki.py
import re
from pathlib import Path
SITE = Path(__file__).resolve().parent.parent / 'sait'
SILNO = re.compile(r'[Уу]краин(?:ц|ск)|[Уу]країн(?:ц|ськ)|ременн\w+ защит|имчасов\w+ захист|егуляризац|\bTIE\b')
SLABO = re.compile(r'\bВНЖ\b|посвідк|[Ии]ностранц|[Іі]ноземц')
def tema(x): return bool(SILNO.search(x)) or len(SLABO.findall(x)) > 1   # одно случайное «ВНЖ» в новости про политику не считаем
BLOK = {
 'ru': ('Временная защита и ВНЖ', [
   ('/polezno/vremennaya-zashchita-v-ispanii-chto-dalshe-varianty-vnzh', 'Продление временной защиты в Испании до 2028 года и карты TIE'),
   ('/polezno/vremennaya-zashchita-v-ispanii-gde-podat-2026', 'Временная защита в Испании для украинцев: где подать и какие документы взять'),
   ('/gaidy/vnzh-posle-vremennoy-zashchity', 'Как перейти с временной защиты на ВНЖ на 4 года и ПМЖ')]),
 'uk': ('Тимчасовий захист і ВНЖ', [
   ('/polezno/ua/vremennaya-zashchita-v-ispanii-chto-dalshe-varianty-vnzh', 'Продовження тимчасового захисту в Іспанії до 2028 року і картки TIE'),
   ('/polezno/ua/vremennaya-zashchita-v-ispanii-gde-podat-2026', 'Тимчасовий захист в Іспанії для українців: де подати і які документи взяти'),
   ('/gaidy/vnzh-posle-vremennoy-zashchity-ua', 'Як перейти з тимчасового захисту на ВНЖ на 4 роки і ПМЖ')]),
}
def run():
    n = 0
    for p in list((SITE / 'novosti').glob('20*.html')) + list((SITE / 'novosti' / 'ua').glob('20*.html')):
        s = p.read_text(encoding='utf-8', errors='ignore')
        if 'data-zl="1"' in s: continue
        m = re.search(r'<div class="kga-body">(.*?)<h2>(?:Источники|Джерела)', s, re.S)
        if not m or not tema(re.sub(r'<[^>]+>', ' ', m.group(1))): continue
        h, links = BLOK['uk' if '/ua/' in p.as_posix() else 'ru']
        li = ''.join(f'<li><a href="{u}">{t}</a></li>' for u, t in links)
        i = m.end(1)
        p.write_text(s[:i] + f'<div data-zl="1"><h2>{h}</h2><ul>{li}</ul></div>' + s[i:], encoding='utf-8'); n += 1
    return n
if __name__ == '__main__': print('ссылки на защиту и ВНЖ в новостях:', run())

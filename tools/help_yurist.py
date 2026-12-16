#!/usr/bin/env python3
# 16.12.2026 (Евгений: «на каждом языке нужная реклама, юристы везде»): в карточку «Нужна помощь в Испании?»
# справа в новостях и статьях RU/UA — кнопка прямо на заявку юристам (главный упор — защита → ВНЖ), над WhatsApp.
# Повторный запуск безопасен (метка data-lw). Запускается в конце tools/intl_build.py.
import re
from pathlib import Path
SITE = Path(__file__).resolve().parent.parent / 'sait'
BTN = {'ru': ('/yuristy/zayavka/?src=st-side', 'ВНЖ и документы: заявка юристу →'),
       'uk': ('/yuristy/zayavka/?src=st-side&amp;lang=ua', 'ВНЖ і документи: заявка юристу →')}

def run():
    n = 0
    for p in SITE.rglob('*.html'):
        s = p.read_text(encoding='utf-8', errors='ignore')
        if '<div class="card help">' not in s or 'data-lw="1"' in s: continue
        m = re.search(r'<html lang="(\w+)"', s); L = m.group(1) if m else 'ru'
        if L not in BTN: continue
        href, label = BTN[L]
        btn = f'<a class="btn lwgo" data-lw="1" href="{href}">{label}</a>'
        s2 = re.sub(r'(<div class="card help">.*?</ul>)', lambda mm: mm.group(1) + btn, s, count=1, flags=re.S)
        if s2 != s: p.write_text(s2, encoding='utf-8'); n += 1
    return n

if __name__ == '__main__':
    print('кнопка юристов в «Нужна помощь»:', run())

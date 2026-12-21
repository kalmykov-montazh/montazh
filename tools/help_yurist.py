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
    try:  # 21.12.2026: ссылки на статьи про защиту и ВНЖ в новостях по теме
        import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
        import zashchita_ssylki; print('zashchita_ssylki: новостей', zashchita_ssylki.run())
    except Exception as e: print('zashchita_ssylki:', e)
    try:  # 20.12.2026: ссылки и подписи на языке страницы — всегда последним шагом сборки
        import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ssylki_yazyk; print('ssylki_yazyk: поправлено страниц', ssylki_yazyk.run())
    except Exception as e: print('ssylki_yazyk:', e)
    return n

if __name__ == '__main__':
    print('кнопка юристов в «Нужна помощь»:', run())

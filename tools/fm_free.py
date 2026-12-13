#!/usr/bin/env python3
"""Бесплатные PDF на главной — две карточки с 3D-брошюрами (второй дизайнерский проход 13.12.2026).

Заменяет правую колонку верхнего ряда (чек-лист + шпаргалка «Защита → ВНЖ») между
<div class="tcol"> … <!--/zc--></div> (старый вид) или <!--fm--> … <!--/fm--> (новый вид).
Стили — в sait/kg.css (раздел «v9 бесплатные PDF»). Украинская главная получает перевод через
tools/ua_build.py (строки в _i18n/ua.json, ссылки бота — в списке fix там же).
Запуск: python3 tools/fm_free.py   (повторный запуск ничего не ломает)
"""
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'

TG = ('<svg viewBox="0 0 24 24" width="17" height="17" fill="currentColor" aria-hidden="true"><path d="M21.9 4.3 18.6 20c-.2 1.1-.9 1.4-1.8.9l-5-3.7-2.4 2.3c-.3.3-.5.5-1 .5l.4-5.1 9.2-8.3c.4-.4-.1-.6-.6-.2L6 13.6l-4.9-1.5c-1.1-.3-1.1-1.1.2-1.6L20.5 3c.9-.3 1.7.2 1.4 1.3Z"/></svg>')

BLOCK = '''<!--fm--><div class="tcol fmcol">
<article class="fm fm-a" aria-labelledby="h-check">
<div class="fm-st" aria-hidden="true"><div class="bk bk-a"><div class="bk-c"><span class="bk-e">Чек-лист</span><i class="bk-r"></i><b class="bk-t">10 пунктов до подписи договора аренды</b><span class="bk-ln"><i></i><i></i><i></i></span><span class="bk-f">Kalmykov Group</span></div></div></div>
<div class="fm-tx"><span class="fm-k">Бесплатно · PDF</span>
<h2 id="h-check">Чек-лист: 10 пунктов проверить до подписи договора аренды</h2>
<p>Чтобы не потерять залог и не нарваться на «хозяина», который им не является</p>
<a class="fm-b" id="checkgo" href="https://t.me/kalmykov_spain_bot?start=chek_site" target="_blank" rel="noopener">%(tg)s<span>Получить в Telegram</span></a></div>
</article>
<article class="fm fm-z" aria-labelledby="h-zc">
<div class="fm-st" aria-hidden="true"><div class="bk bk-z"><div class="bk-c"><span class="bk-e">Шпаргалка</span><b class="bk-t">Защита → ВНЖ</b><span class="bk-s">5 ошибок, на которых теряют месяцы</span><span class="bk-n">5</span><span class="bk-f">Kalmykov Group</span></div></div></div>
<div class="fm-tx"><span class="fm-k">Бесплатно · PDF</span>
<h2 id="h-zc"><a href="/gaidy/oshibki-perehod-s-zashchity-na-vnzh?src=glavnaya">Защита → ВНЖ: 5 ошибок, на которых теряют месяцы</a></h2>
<p>Когда отказываться от защиты, сроки TIE, контракт, поездки домой</p>
<a class="fm-b" href="https://t.me/kalmykov_spain_bot?start=oshibki_main" target="_blank" rel="noopener">%(tg)s<span>Получить в Telegram</span></a></div>
</article>
</div><!--/fm-->''' % {'tg': TG}


def main():
    p = SITE / 'index.html'
    s = p.read_text(encoding='utf-8')
    if '<!--fm-->' in s:
        s2 = re.sub(r'<!--fm-->.*?<!--/fm-->', lambda m: BLOCK, s, count=1, flags=re.S)
    else:
        s2 = re.sub(r'<div class="tcol"><section class="checklist cktop".*?<!--/zc--></div>', lambda m: BLOCK, s, count=1, flags=re.S)
    if s2 == s and '<!--fm-->' not in s:
        raise SystemExit('не нашёл блок бесплатных материалов на главной')
    p.write_text(s2, encoding='utf-8')
    print('бесплатные PDF: блок на главной обновлён')


if __name__ == '__main__':
    main()

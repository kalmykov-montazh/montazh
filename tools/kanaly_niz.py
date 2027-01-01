#!/usr/bin/env python3
"""Telegram-каналы на страницах услуг (решение Евгения 01.01.2027): одна карточка внизу под формой, канал по теме страницы,
и строка «Пока ждёте ответа» на экране «Заявка отправлена». Только русские и украинские страницы: каналы на русском, на EN и ES не ставим.
Идёт последним в tools/kg_v2.py run_all, после zayavki_vid и novyy_vid. Повторный запуск ничего не портит (метки nvk и nvz).
Ссылки через /go/novosti и /go/ekonomika: usl — низ страницы, zayavka — после заявки. Нажатия видны в счётчике go:<канал>:<метка>."""
import re
from pathlib import Path
SITE = Path(__file__).resolve().parent.parent / 'sait'
N, E = 'novosti', 'ekonomika'
STR = {'poezdki': N, 'yuristy': N, 'specialisty': N, 'otel': E, 'pokupki': E, 'yuristy/zayavka': N, 'ipoteka': E, 'strahovka': N, 'perevod-deneg': E,
       'rastamozhka': N, 'avtotur': E, 'perevodchik': N, 'diplom': N, 'oae': E, 'zhile': E, 'upravlenie': E, 'kondicionery': E, 'mebel': E,
       'shkoly': N, 'shkoly/aip': N, 'shkoly/euroace': N, 'shkoly/espanole': N, 'god-v-ispanii': N}
T = {'ru': {N: ('Новости и законы Испании', 'Пишу в Telegram, что меняется, кого это касается и с какой даты'),
            E: ('Цены и деньги в Испании', 'Пишу в Telegram, сколько всё стоит на самом деле и что дорожает'),
            'z': {N: 'Пока ждёте ответа, загляните в мой Telegram-канал. Там я пишу, что меняется в законах Испании и с какой даты',
                  E: 'Пока ждёте ответа, загляните в мой Telegram-канал. Там я пишу о реальных ценах в Испании'}, 'b': 'Открыть канал'},
     'uk': {N: ('Новини та закони Іспанії', 'Пишу в Telegram, що змінюється, кого це стосується і з якої дати'),
            E: ('Ціни та гроші в Іспанії', 'Пишу в Telegram, скільки все коштує насправді і що дорожчає'),
            'z': {N: 'Поки чекаєте на відповідь, зазирніть у мій Telegram-канал. Там я пишу, що змінюється в законах Іспанії і з якої дати',
                  E: 'Поки чекаєте на відповідь, зазирніть у мій Telegram-канал. Там я пишу про реальні ціни в Іспанії'}, 'b': 'Відкрити канал'}}
CSS = ('<style>.nvk{box-sizing:border-box;width:min(94%,1180px);margin:30px auto 0;background:#fff;border:1px solid #EADFCD;border-radius:16px;padding:16px 22px;display:flex;align-items:center;gap:18px}'
       '.w>.nvk,.nvk.sh{width:100%}.nvk svg{width:38px;height:38px;flex:none}.nvk p{margin:0;flex:1;min-width:0;font-size:17px;line-height:1.4;color:#5C534A}.nvk b{display:block;font-size:20px;color:#2B2622}'
       '.nvk a,.nvz a{display:inline-block;flex:none;padding:12px 20px;border-radius:11px;border:1.5px solid #EDB52F;color:#2B2622!important;font-weight:700;font-size:16.5px;text-decoration:none!important;background:#fff}.nvk a:hover,.nvz a:hover{background:#FFF9EA}'
       '.nvz{display:block;margin-top:22px;padding-top:20px;border-top:1px solid #EADFCD;font-size:16.5px;line-height:1.45}.nvz a{margin-top:12px}'
       '@media(max-width:700px){.nvk{flex-wrap:wrap;gap:12px 14px;padding:16px}.nvk p{flex:1 1 60%}.nvk a{flex:1 0 100%;text-align:center}}</style>')
SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="#2AABEE"/><path fill="#fff" d="m5.400 11.800 11.500-4.400c.5-.2 1 .1.8.9l-2 9.200c-.1.6-.5.8-1 .5l-3-2.200-1.500 1.400c-.2.2-.3.3-.6.3l.2-3 5.600-5c.2-.2 0-.3-.4-.1l-6.900 4.300-2.900-.9c-.6-.2-.6-.6.2-1z"/></svg>'


def niz(k, l):
    a, b = T[l][k]
    return f'<!--nvk-->{CSS}<aside class="nvk">{SVG}<p><b>{a}</b>{b}</p><a href="/go/{k}?src=usl" target="_blank" rel="nofollow noopener">{T[l]["b"]}</a></aside><!--/nvk-->'


def posle(k, l, tag='div'):
    return f'<!--nvz--><span class="nvz">{T[l]["z"][k]}<br><a href="/go/{k}?src=zayavka" target="_blank" rel="nofollow noopener">{T[l]["b"]}</a></span><!--/nvz-->'


def yazyk(k):
    """Заявка юристу одна на 4 языка: украинцам переводим, на английском и испанском убираем."""
    import json
    a, b = T['uk'][k]; d = json.dumps([a, b, T['uk']['b'], T['uk']['z'][k]], ensure_ascii=False)
    return ('<!--nvj--><script>(function(){var l=new URLSearchParams(location.search).get("lang"),k=document.querySelector(".nvk"),z=document.querySelector(".nvz"),u=' + d +
            ';if(l==="en"||l==="es"){k.remove();z.remove()}else if(l==="ua"){k.querySelector("b").textContent=u[0];k.querySelector("p").lastChild.textContent=u[1];k.querySelector("a").textContent=z.querySelector("a").textContent=u[2];z.firstChild.textContent=u[3]}})()</script><!--/nvj-->')


def snyat(s):
    return re.sub(r'<!--nvk-->.*?<!--/nvk-->|<!--nvz-->.*?<!--/nvz-->|<!--nvj-->.*?<!--/nvj-->', '', s, flags=re.S)


def odet(p, l):
    f = SITE / p / ('index.html' if l == 'ru' else 'ua.html')
    if not f.exists(): return False
    s0 = f.read_text(encoding='utf-8'); s = snyat(s0); k = STR[p]
    import zayavki_vid
    m = re.search(r'<(div|p)\b[^>]*id="dn"[^>]*>', s)
    if m:
        if m[1] == 'div': kus = zayavki_vid.div(s, m.start()); s = s.replace(kus, kus[:-6] + posle(k, l) + '</div>', 1)
        else: e = s.index('</p>', m.end()); s = s[:e] + posle(k, l) + s[e:]
    b = niz(k, l) + (yazyk(k) if p == 'yuristy/zayavka' else '')
    i = s.find('<section class="dr">')
    if i < 0: i = s.find('<a class="zb" id="zb"')
    if i < 0: i = s.find('</main>')
    if i < 0: i = s.index('<!--nvf-->')
    s = s[:i] + b + s[i:]
    if s == s0: return False
    f.write_text(s, encoding='utf-8'); return True


def run_all():
    n = sum(odet(p, l) for p in STR for l in ('ru', 'uk')); print('каналы на страницах услуг, обновлено:', n); return n


if __name__ == '__main__':
    import sys; sys.path.insert(0, str(Path(__file__).resolve().parent)); run_all()

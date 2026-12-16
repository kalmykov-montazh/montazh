#!/usr/bin/env python3
"""v9 главной (RU): бесплатные карточки белые с графитовой подложкой под книгой,
раздел поездок песочный без зелёного, сравнение цен вкладками со скриншотами."""
import re, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'sait/index.html'
s = open(p, encoding='utf-8').read()

H = [
  ('socarrat', 'Casual Socarrat', 121, 151, 302, '20', 'завтрак включён и у нас, и на Booking'),
  ('ruzafa', 'Petit Palace Ruzafa', 125, 152, 304, '18', 'двухместный номер, без завтрака'),
  ('sh', 'SH Valencia Palace', 129, 148.5, 297, '13', 'пять звёзд, двухместный номер'),
]
def f(x):
    return (('%.2f' % x).replace('.', ',') if x != int(x) else str(int(x)))

tabs, panes = [], []
for i, (k, name, our, bk, bk2, pct, note) in enumerate(H):
    chk = ' checked' if i == 0 else ''
    tabs.append(f'<input type="radio" name="v9t" id="v9t{i}"{chk}><label for="v9t{i}"><b>{name}</b><small>{our} € против {f(bk)} €</small></label>')
    panes.append(
      f'<div class="v9p"><div class="v9sum"><div class="v9pr"><span><small>Наш поиск</small><em>{our} €</em></span>'
      f'<span><small>Booking</small><s>{f(bk)} €</s></span></div>'
      f'<div class="v9plq">Дешевле на {f(bk-our)} € за ночь<b>−{pct}%</b></div></div>'
      f'<p class="v9note">{name}: {note}. На Booking {bk2} € за 2 ночи.</p>'
      f'<div class="v9sh"><a href="/img/cmp/nash-{k}.webp" target="_blank" rel="noopener"><img src="/img/cmp/nash-{k}.webp" alt="Цена в нашем поиске отелей, {name}" loading="lazy"><span>Наш поиск Kalmykov Group</span></a>'
      f'<a href="/img/cmp/bk-{k}.webp" target="_blank" rel="noopener"><img src="/img/cmp/bk-{k}.webp" alt="Цена на Booking, {name}, те же даты" loading="lazy"><span>Booking, те же даты</span></a></div></div>')

block = ('<section class="v8cmp v9cmp" aria-labelledby="h-cmp"><div class="v8cmp-h"><h3 id="h-cmp">Сравнили цены на отели в Валенсии</h3><span>Проверено 16.12.2026</span></div>'
  '<p class="v8cmp-c">30 января – 1 февраля 2027, 2 ночи, 2 взрослых, самый дешёвый двухместный номер с налогами. Цены за ночь</p>'
  '<div class="v9tabs">' + ''.join(tabs) + '<div class="v9ps">' + ''.join(panes) + '</div></div>'
  '<p class="v8cmp-n">Цены Booking показаны без входа в аккаунт. Участникам Booking он даёт скидку, но и с ней в этих трёх отелях наша цена ниже. Цены меняются каждый день, поэтому проверьте на свои даты. Нажмите на скриншот, чтобы увеличить</p>'
  '<a class="v8cmp-go" href="#hub">Проверить цены на свои даты</a></section>')

s, n = re.subn(r'<section class="v8cmp[^"]*"[^>]*>.*?</section>', block, s, count=1, flags=re.S)
assert n == 1, 'v8cmp not found'

# бесплатные: наклонные обложки
s = s.replace('/img/d/c-chek.webp" alt="" loading="lazy"></div>\n<div class="fm-tx">', '/img/d/c-chek-t.webp" alt="" loading="lazy"></div>\n<div class="fm-tx">', 1)
s = s.replace('/img/d/c-oshibki.webp" alt="" loading="lazy"></div>\n<div class="fm-tx">', '/img/d/c-oshibki-t.webp" alt="" loading="lazy"></div>\n<div class="fm-tx">', 1)

css = '''<style id="v9">
:root{--sand2:#EDE0C6;--terra2:#A64A2C;--graph:#2A3446;--gold2:#F5CF75}
/* бесплатные */
.v3fm .fm{background:#fff!important;border:1px solid #E6DCCB!important;box-shadow:0 8px 22px rgba(42,52,70,.07)}
.v3fm .fm{display:grid!important;grid-template-columns:40% minmax(0,1fr)!important;gap:16px!important;align-items:center;padding:14px!important}
.v3fm .fm .fm-st.v6fm{background:linear-gradient(160deg,#2A3446,#434D5D)!important;border-radius:14px;display:flex;align-items:center;justify-content:center;padding:14px 10px;height:auto!important;min-height:220px;box-sizing:border-box}
.v3fm .fm .fm-st.v6fm img{max-height:210px!important;max-width:100%;width:auto;height:auto;scale:1!important;object-fit:contain;filter:drop-shadow(0 10px 14px rgba(0,0,0,.35))}
.v3fm .fm .fm-b,.v3fm .fm a.fm-b{background:#A65A3A!important;border-color:#A65A3A!important;color:#fff!important}
.v3fm .fm .fm-k{display:inline-block;background:#F3E7C8;color:#6B4A12!important;border-radius:999px;padding:3px 10px;font-weight:700}
/* поездки без зелёного */
.v4trip{background:var(--sand2)!important;border:1px solid #DCCAA6!important}
.v4trip .hub,.v4trip .kgh,.v4trip .v4go a{background:#fff!important}
.v4trip .kghf button,.v4trip button[type=submit]{background:#D6B15C!important;color:#1E2A3A!important;border-color:#D6B15C!important}
.v4trip .kgh-fl{border-color:#DCCAA6!important;color:#1E2A3A!important;background:#fff!important}
.v4trip .v4all{color:#8A5A1F!important}
/* сравнение */
.v9cmp{background:#fff;border:1px solid #DCCAA6;border-top:3px solid #D6B15C;box-shadow:0 10px 26px rgba(42,52,70,.08)}
.v9tabs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.v9tabs>input{position:absolute;opacity:0;pointer-events:none}
.v9tabs>label{cursor:pointer;padding:10px 12px;border-radius:12px;background:#FBF6EC;border:1px solid #E6D8BC;text-align:center;line-height:1.25}
.v9tabs>label b{display:block;font-size:15px;color:#1E2A3A}.v9tabs>label small{font-size:12.5px;color:#6B6F76}
.v9ps{grid-column:1/-1}.v9p{display:none}
#v9t0:checked~label[for=v9t0],#v9t1:checked~label[for=v9t1],#v9t2:checked~label[for=v9t2]{background:var(--graph);border-color:var(--graph)}
#v9t0:checked~label[for=v9t0] *,#v9t1:checked~label[for=v9t1] *,#v9t2:checked~label[for=v9t2] *{color:#fff}
#v9t0:checked~.v9ps .v9p:nth-child(1),#v9t1:checked~.v9ps .v9p:nth-child(2),#v9t2:checked~.v9ps .v9p:nth-child(3){display:block}
.v9tabs>input:focus-visible+label{outline:2px solid #D6B15C;outline-offset:2px}
.v9sum{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin:14px 0 6px}
.v9pr{display:flex;gap:26px;align-items:flex-end}
.v9pr span{display:flex;flex-direction:column}.v9pr small{font-size:13px;color:#6B6F76}
.v9pr em{font-style:normal;font-weight:800;font-size:40px;line-height:1;color:var(--terra2)}
.v9pr s{font-size:28px;font-weight:700;color:#8C9097;line-height:1.1}
.v9plq{display:flex;align-items:center;gap:12px;background:var(--graph);color:var(--gold2);border-radius:14px;padding:12px 16px;font-weight:800;font-size:17px}
.v9plq b{font-size:26px;color:var(--gold2)}
.v9note{margin:4px 0 10px;font-size:13.5px;color:#5A5F68}
.v9sh{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start}
.v9sh a{display:flex;flex-direction:column;gap:6px;text-decoration:none;color:#1E2A3A;font-weight:700;font-size:13.5px}
.v9sh img{width:100%;height:auto;border-radius:12px;border:1px solid #E4D9C6;background:#fff}
.v4trip .v9sh a{background:none!important}
.v9sh a:hover img{border-color:#D6B15C}
.v4trip a.v8cmp-go,.v8cmp-go{background:#D6B15C!important;background-color:#D6B15C!important;color:#1E2A3A!important}
.v4trip a.v8cmp-go:hover{background-color:#C9A24C!important}
@media(max-width:860px){.v9sh{grid-template-columns:1fr}.v9tabs{grid-template-columns:1fr}.v9tabs>label{text-align:left}
 .v9pr em{font-size:32px}.v9pr s{font-size:23px}.v9plq{width:100%;justify-content:space-between}
 .v3fm .fm{grid-template-columns:1fr!important}.v3fm .fm .fm-st.v6fm{min-height:0}.v3fm .fm .fm-st.v6fm img{max-height:190px!important}}
</style>'''
s = re.sub(r'<style id="v9">.*?</style>', '', s, flags=re.S)
s = s.replace('</head>', css + '\n</head>', 1)
open(p, 'w', encoding='utf-8').write(s)
print('ok')

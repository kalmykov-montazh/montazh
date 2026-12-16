#!/usr/bin/env python3
"""Главная v8 (16.12.2026 вечер): компактнее, 3 цвета по смыслу, крупное сравнение цен с Booking."""
import re, sys
P = sys.argv[1] if len(sys.argv) > 1 else 'sait/index.html'
h = open(P, encoding='utf-8').read()
if '<!--v8-->' in h:
    print('уже v8'); sys.exit()

# сравнение цен — крупный блок
i = h.find('<div class="v3cmp v4cmp">'); j = h.find('</div>', h.find('</small>', i)) + 6
assert i > 0 and j > i
hot = [('Only YOU Hotel Valencia', '172 €', '198 €', '26 €'),
       ('Caro Hotel', '182 €', '203 €', '21 €'),
       ('SH Valencia Palace', '129 €', '148,50 €', '19,50 €')]
li = ''.join('<li><b>%s</b><div class="v8pr"><span><small>Kalmykov Group</small><em>%s</em></span><span><small>Booking</small><s>%s</s></span></div><i>Дешевле на %s за ночь</i></li>' % x for x in hot)
cmp = ('<section class="v8cmp" aria-labelledby="h-cmp"><div class="v8cmp-h"><h3 id="h-cmp">Сравнили цены на отели в Валенсии</h3><span>Проверено 16.12.2026</span></div>'
       '<p class="v8cmp-c">30 января – 1 февраля 2027 · 2 ночи · 2 взрослых · самый дешёвый доступный номер с налогами · Booking без входа в аккаунт</p>'
       '<ul>' + li + '</ul>'
       '<p class="v8cmp-n">Цены указаны за ночь. Они меняются каждый день, а тип номера и условия отмены могут отличаться, поэтому проверяйте на свои даты.</p>'
       '<!--v8shots-->'
       '<a class="v8cmp-go" href="#hub">Проверить цены на свои даты</a></section>')
h = h[:i] + cmp + h[j:]

# убрать мелкие надзаголовки в секциях (кроме первого экрана)
for t in ('Партнёры · обучение', 'Путешествия', 'Продукты Kalmykov Group', 'Жильё', 'Партнёры'):
    h = h.replace('<p class="kg-eye">%s</p>' % t, '', 1)

css = r'''<!--v8--><style id="v8">
/* 16.12.2026 вечер: компактно, цвет = действие, сравнение цен заметно */
:root{--emer:#0F5E4F;--emer-l:#EAF3EF;--terra:#C96F4A;--terra-l:#F8EDE5}
/* отступы: между секциями 32 (тел 24), внутри 24 (тел 16) */
.wrap>section,.wrap>.kg-block,.wrap>.kg-duo,.wrap>.kg-reads,.wrap>.partners,.wrap>a.v3shop{margin-top:32px!important;margin-bottom:0!important}
.wrap>.v6first{margin-top:20px!important}
.v6div{margin:12px auto!important}
.v6div+section,.v6div+.kg-block{margin-top:0!important}
.v4sec,.v4trip,.kg-block,.pz,.ng{padding-top:24px!important;padding-bottom:24px!important}
.kg-sh,.trip-h,.v4sec>h2,.v4sec header{margin-bottom:16px!important}
.spg,.shk,.v4zh,.ngw,.v4row{gap:16px!important}
/* цвета секций */
.v4trip{background:var(--emer-l)!important;border:1px solid #CFE3DA!important;border-radius:22px}
.v4trip .kghf button,.v4trip button[type=submit]{background:var(--emer)!important;color:#fff!important;border-color:var(--emer)!important}
.v4trip .kgh-fl{border-color:#BFD8CD!important;color:var(--emer)!important;background:#fff!important}
.v4trip .hub,.v4trip .kgh{background:#fff!important}
.v4trip .v4all{color:var(--emer)!important}
.v3fm .fm{background:var(--terra-l)!important;border-color:#EFD6C6!important}
.v3fm .fm .fm-b,.v3fm .fm a.fm-b{background:var(--terra)!important;color:#fff!important;border-color:var(--terra)!important}
.v3fm .fm-tag,.v3fm .fm span[class*=tag],.v3fm .fm .fm-k{color:var(--terra)!important}
.ng,.kg-own{background:#FBF8F2!important}
.v4sec[aria-labelledby=h-v4z],.kg-reads .newsbox{background:#fff!important}
.v6about{background:#EFE6D6!important}
footer{background:#E8DFD0!important}
/* сравнение цен */
.v8cmp{margin:18px 0 6px;padding:22px 24px;border-radius:18px;background:#fff;border:1px solid #CFE3DA;box-shadow:0 10px 26px rgba(15,94,79,.08);border-top:3px solid #D6B15C}
.v8cmp-h{display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap}
.v8cmp-h h3{margin:0;font-size:clamp(20px,2.4vw,28px);line-height:1.2;color:#1E2A3A}
.v8cmp-h span{font-size:13px;color:#7B7F86}
.v8cmp-c{margin:6px 0 14px;font-size:14.5px;color:#4F5560}
.v8cmp ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.v8cmp li{padding:16px;border-radius:14px;background:#FBFCFB;border:1px solid #E1ECE6}
.v8cmp li>b{display:block;font-size:17px;color:#1E2A3A;margin-bottom:10px}
.v8pr{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px}
.v8pr span{display:flex;flex-direction:column}
.v8pr span+span{border-left:1px solid #E4D9C6;padding-left:12px}
.v8pr small{font-size:12.5px;color:#7B7F86}
.v8pr em{font-style:normal;font-weight:800;font-size:30px;line-height:1.1;color:var(--emer)}
.v8pr s{text-decoration:none;font-weight:700;font-size:24px;line-height:1.25;color:#4F5560}
.v8cmp li>i{display:block;padding:8px 10px;border-radius:9px;background:#E2F1E9;color:#0B4A3E;font-style:normal;font-weight:800;font-size:14.5px;text-align:center}
.v8cmp-n{margin:12px 0 8px;font-size:12.5px;color:#7B7F86}
.v8cmp details{margin:0 0 12px}.v8cmp summary{cursor:pointer;color:var(--emer);font-weight:700;font-size:14px}
.v8cmp details img{display:block;max-width:100%;margin:10px 0 0;border-radius:10px;border:1px solid #E4D9C6}
.v8cmp-go{display:flex;align-items:center;justify-content:center;min-height:50px;max-width:420px;margin:4px auto 0;border-radius:13px;background:var(--emer);color:#fff!important;font-weight:800;font-size:16px;text-decoration:none}
.v8cmp-go:hover{background:#0B4A3E}
/* прочее */
.pz .spg{grid-template-columns:1fr 1fr!important}
.sp.hasph .spph,.shkc .shkph{height:170px!important}
.v6fm img{max-height:205px!important}
.v6about img{width:116px!important;height:116px!important;object-fit:cover;border-radius:50%!important}
@media(max-width:860px){.v8cmp ul{grid-template-columns:1fr}.pz .spg{grid-template-columns:1fr!important}}
@media(max-width:700px){
 .wrap>section,.wrap>.kg-block,.wrap>.kg-duo,.wrap>.kg-reads,.wrap>.partners,.wrap>a.v3shop{margin-top:24px!important}
 .v6div{margin:8px auto!important}
 .v4sec,.v4trip,.kg-block,.pz,.ng{padding-top:16px!important;padding-bottom:16px!important}
 .kg-sh,.trip-h{margin-bottom:12px!important}
 .spg,.shk,.v4zh,.ngw,.v4row{gap:12px!important}
 .v8cmp{padding:16px}.v8pr em{font-size:26px}.v8pr s{font-size:21px}
 .sp.hasph .spph,.shkc .shkph{height:120px!important}
}
</style>'''
h = h.replace('</head>', css + '\n</head>', 1)
open(P, 'w', encoding='utf-8').write(h)
print('ok')

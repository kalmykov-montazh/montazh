#!/usr/bin/env python3
# Страховка (Анна, Ocaso) на EN и ES — решение Евгения 07.12.2026.
# Анна 07.12: испанский свободно, английский чуть слабее (полисы англоязычным оформляла по переписке),
# ещё русский, украинский, чешский, словацкий. Чехам и словакам в первую очередь нужна страховка жилья.
# Делает sait/en/insurance/index.html и sait/es/seguros/index.html из русской sait/strahovka/index.html:
# берёт шапку, стили и счётчики, тело пишет на своём языке. Кнопка только WhatsApp (как у юристов на EN/ES:
# бот в Telegram отвечает по-русски). Ссылка /p/strahovka-wa?src=site&lang=en|es — окошко и текст Анне на языке клиента.
# Запуск: python3 tools/strahovka_intl.py (вызывается и из intl_build.py)
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / 'sait'
BASE = 'https://kalmykovgroup.com'
URL = {'ru': '/strahovka/', 'en': '/en/insurance/', 'es': '/es/seguros/'}
OUT = {'en': SITE / 'en' / 'insurance' / 'index.html', 'es': SITE / 'es' / 'seguros' / 'index.html'}

WA_SVG = ('<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.2c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.4.6-.4.4c-.1.2-.3.3-.1.6.1.3.7 1.1 1.4 1.8.9.9 1.7 1.1 2 1.3.2.1.4.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.2.1.7-.1 1.3z"/></svg>')

TX = {
 'en': dict(
  title='Insurance in Spain — home, health, life | Kalmykov Group',
  desc='An insurance agent in Spain finds the right policy for you: home and rental insurance, community of owners, health (including for residency), life, savings. Write on WhatsApp.',
  og='Insurance in Spain — write to a specialist',
  back='← Home', h1='Insurance in Spain',
  lead='Insurance agent Anna will find a policy that fits your situation: what you need, how much it costs and which options you have. Write to her directly on WhatsApp',
  langs='Anna speaks Spanish, English, Russian, Ukrainian, Czech and Slovak',
  b1='WhatsApp', b2='Write on WhatsApp', h2='What you can insure',
  types=['Your home — flat or house', 'A property you rent out, and unpaid rent cover', 'Community of owners — insurance for the whole building',
         'Health — including for residency and visas', 'Life and accidents', 'Savings and pension', 'Funeral insurance', 'Pets', 'Travel'],
  car='Car insurance is not arranged here',
  more='More on the site', m1=('/en/', 'Services for living in Spain →', 'Lawyers, mortgage broker, Spanish schools'),
  m2=('/en/guides/', 'Guides →', 'Practical articles about life and travel in Spain'),
  top_a='Back to top', top='Top'),
 'es': dict(
  title='Seguros en España — hogar, salud, vida | Kalmykov Group',
  desc='Una agente de seguros en España te ayuda a elegir la póliza adecuada: hogar, alquiler e impago, comunidad de propietarios, salud (también para la residencia), vida, ahorro. Escríbele por WhatsApp.',
  og='Seguros en España — escribe a una especialista',
  back='← Inicio', h1='Seguros en España',
  lead='Anna, agente de seguros, te ayuda a elegir la póliza que encaja con tu situación: qué necesitas, cuánto cuesta y qué opciones tienes. Escríbele directamente por WhatsApp',
  langs='Anna habla español, inglés, ruso, ucraniano, checo y eslovaco',
  b1='WhatsApp', b2='Escribir por WhatsApp', h2='Qué puedes asegurar',
  types=['Tu vivienda — piso o casa', 'La vivienda que alquilas y el seguro de impago', 'Comunidad de propietarios — seguro de todo el edificio',
         'Salud — también para la residencia y el visado', 'Vida y accidentes', 'Ahorro y jubilación', 'Decesos', 'Mascotas', 'Viaje'],
  car='Aquí no tramitamos seguros de coche',
  more='Más en la web', m1=('/es/', 'Servicios para vivir en España →', 'Abogados, bróker hipotecario, escuelas de español'),
  m2=('/es/guias/', 'Guías →', 'Artículos prácticos sobre vivir y viajar por España'),
  top_a='Subir', top='Subir'),
}


def alts():
    return ''.join(f'<link rel="alternate" hreflang="{h}" href="{BASE}{URL[k]}">' for k, h in (('ru', 'ru'), ('en', 'en'), ('es', 'es'))) + \
        f'<link rel="alternate" hreflang="x-default" href="{BASE}{URL["en"]}">'


def build(lang, src):
    t = TX[lang]
    head, rest = src.split('<body>', 1)
    tail = rest[rest.index('</div></div>') + len('</div></div>'):]   # счётчики, «Наверх», cookie, партнёрские коды
    head = re.sub(r'<title>.*?</title>', f'<title>{t["title"]}</title>', head, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{t["desc"]}">', head)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{t["og"]}">', head)
    head = head.replace(f'{BASE}/strahovka/', f'{BASE}{URL[lang]}')
    head = re.sub(r'<link rel="alternate" hreflang[^>]*>', '', head).replace('<link rel="canonical"', alts() + '<link rel="canonical"', 1)
    head = head.replace('<html lang="ru"', f'<html lang="{lang}"')
    wa = f'/p/strahovka-wa?src=site&amp;lang={lang}'
    btn = lambda txt: f'<div class="mb"><a class="wa" href="{wa}" rel="nofollow">{WA_SVG}{txt}</a></div>'
    body = ('<body><div class="w">'
            f'<a class="back" href="/{lang}/">{t["back"]}</a><div class="card">\n'
            f'<h1>{t["h1"]}</h1>\n<p class="lead">{t["lead"]}</p>\n<p class="muted">{t["langs"]}</p>\n'
            + btn(t['b1']) + f'\n<h2>{t["h2"]}</h2>\n<ul class="types">\n'
            + ''.join(f'<li>{x}</li>\n' for x in t['types']) + '</ul>\n'
            f'<p class="muted">{t["car"]}</p>\n' + btn(t['b2']) + f'\n<h2>{t["more"]}</h2>\n'
            + ''.join(f'<p><a href="{u}" style="font-weight:700">{a}</a><br>{d}</p>\n' for u, a, d in (t['m1'], t['m2']))
            + '</div></div>')
    tail = tail.replace('aria-label="Наверх"', f'aria-label="{t["top_a"]}"').replace('</svg>Наверх</button>', f'</svg>{t["top"]}</button>')
    s = head + body + tail
    left = re.findall(r'>[^<>]*[А-Яа-яЁё][^<>]*<', re.sub(r'<script.*?</script>|<!--.*?-->|<style.*?</style>', '', s, flags=re.S))
    return s, left


def main():
    src = (SITE / 'strahovka' / 'index.html').read_text(encoding='utf-8')
    import kg_v2; src = kg_v2.strip(src)   # 10.12.2026: образец без шапки v2
    for lang, f in OUT.items():
        s, left = build(lang, src)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(s, encoding='utf-8')
        print(lang, f.relative_to(SITE), ('— русские остатки: ' + str(left)) if left else '— всё переведено')


if __name__ == '__main__':
    main()
    try:  # 10.12.2026: единый вид v2 (tools/kg_v2.py)
        import kg_v2; kg_v2.run_all()
    except Exception as e: print('kg_v2:', e)

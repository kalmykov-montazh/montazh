# Что можно и что нельзя рекламировать в TikTok (решение Евгения 29.12.2026 23:08).
# TikTok запрещает партнёрскую рекламу юристов, миграционных и налоговых услуг, медицины; кредиты, страховки и переводы денег — запрещены или строго ограничены.
# Такая плашка и концовка в копии для TikTok меняется на поездки. В остальных сетях ролик прежний.
import re
# плашки Мус (имена из scripts/plashki_muse/spisok.json)
NELZYA = {'yuristy', 'yurist', 'zashita_vnzh', 'nalogi', 'avtonomo', 'strahovka', 'strahovka_vnzh', 'strahovka_poezdka', 'pitomets',
          'perevod', 'perevod_ua', 'ipoteka', 'dogovor', 'protein', 'rodnye', 'diplom', 'shkoly_viza', 'pereezd', 'kalkulyator'}
SVOI = {'oteli', 'otel_pervye', 'shpargalki', 'gid_valensiya', 'arenda', 'vse_dlya_zhizni'}      # своё, без партнёра: только «Ваш бренд»
ZAMENY = ['oteli', 'bilety', 'arenda_avto', 'esim', 'transfer', 'poezda', 'vpn', 'otel_pervye', 'bagazh']  # чем менять плашку в середине, по кругу
# чем менять концовку голосом: файл в «Брокер/Хуки/Концовки» → плашка во весь экран
KONCOVKI = [('КОНЦОВКА 07 Летите куда-то отели билеты связь.mp4', 'polet'), ('КОНЦОВКА 15 Дешёвые билеты и отели.mp4', 'bilety'),
            ('КОНЦОВКА 12 Аренда авто на поездку.mp4', 'arenda_avto'), ('КОНЦОВКА 13 Связь без роуминга.mp4', 'esim')]
SLOVA = re.compile(r'юрист|адвокат|ипотек|страхов|перевод\w* ден|перевести ден|налоговы\w+ специалист|декларац|легализац|на внж|разбор\w* договор|разберу договор|шпаргалк|медицин', re.I)
def slova(t): return sorted({m.group(0).lower() for m in SLOVA.finditer(t or '')})
def pometki(plashki, prizyv=True, ii=True):
    """Пометки TikTok: бренд — зовём на свой сайт, partner — в ролике услуга партнёра за комиссию, ii — обложка или вставки нарисованы."""
    return {'brend': bool(prizyv or plashki), 'partner': any(p not in SVOI for p in plashki), 'ii': bool(ii)}

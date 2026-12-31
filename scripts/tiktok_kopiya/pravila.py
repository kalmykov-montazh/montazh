# Что можно и что нельзя рекламировать в TikTok (решение Евгения 29.12.2026 23:08).
# TikTok запрещает партнёрскую рекламу юристов, миграционных и налоговых услуг, медицины; кредиты, страховки и переводы денег — запрещены или строго ограничены.
# Такая плашка и концовка в копии для TikTok меняется на поездки. В остальных сетях ролик прежний.
import re
# плашки Мус (имена из scripts/plashki_muse/spisok.json)
NELZYA = {'yuristy', 'yurist', 'zashita_vnzh', 'nalogi', 'avtonomo', 'strahovka', 'strahovka_vnzh', 'strahovka_poezdka', 'pitomets',
          'perevod', 'perevod_ua', 'ipoteka', 'protein', 'rodnye', 'diplom', 'shkoly_viza'}
SVOI = {'oteli', 'otel_pervye', 'shpargalki', 'gid_valensiya', 'arenda', 'vse_dlya_zhizni', 'pereezd', 'dogovor', 'kalkulyator'}      # своё, без партнёра: только «Ваш бренд»
ZAMENY = ['oteli', 'bilety', 'arenda_avto', 'esim', 'transfer', 'poezda', 'vpn', 'otel_pervye', 'bagazh']  # чем менять плашку в середине, по кругу
# чем менять концовку голосом: готовые куски с Диска «Брокер/работа/ТикТок копии/_концовки/<плашка>.wav» (вырезаны из наших же роликов, громкость та же)
KONCOVKI = ['polet', 'esim']
SLOVA = re.compile(r'юрист|адвокат|ипотек|страхов|перевод\w* ден|перевести ден|налоговы\w+ специалист|специалист\w* по налог|декларац|легализац|на внж', re.I)
def slova(t): return sorted({m.group(0).lower() for m in SLOVA.finditer(t or '')})
def pometki(plashki, prizyv=True, ii=True):
    """Пометки TikTok: бренд — зовём на свой сайт, partner — в ролике услуга партнёра за комиссию, ii — обложка или вставки нарисованы."""
    return {'brend': bool(prizyv or plashki), 'partner': any(p not in SVOI for p in plashki), 'ii': bool(ii)}

# Концовка в камеру (решение Евгения 30.12.2026 14:36): в копии для TikTok фразу с приглашением вырезаем, в других сетях ролик полный
ZOVET = re.compile(r'(?:мо|сво)[её]м сайте|шапк\w+ профил|личк[уе]|промокод', re.I)
SAM = re.compile(r'сотруднича|брокер, с которым|лицензирова', re.I)          # весь ролик рассказывает про партнёра — вырезать концовку мало
RESHENO = {'деньги из Украины в Испанию': 'rezat', 'ипотека после отказов': 'ne_stavit'}   # решено отдельно, по концу имени папки
def rez_v_kameru(rech, T):
    """Секунда, с которой начинается приглашение в конце ролика, или None. Вопрос прямо перед приглашением уходит вместе с ним."""
    fr = [[]]
    for w in rech:
        fr[-1].append(w)
        if w[2].rstrip()[-1:] in '.?!…': fr.append([])
    fr = [f for f in fr if f]; t = [' '.join(w[2] for w in f) for f in fr]
    for k, f in enumerate(fr):
        if f[0][0] > T - 14 and ZOVET.search(t[k]):
            if k and t[k - 1].rstrip().endswith('?') and fr[k - 1][0][0] > T - 16: k -= 1
            elif k and re.search(r'консультаци|заяв', t[k], re.I) and not slova(t[k]) and slova(t[k - 1]) and fr[k - 1][0][0] > T - 16: k -= 1   # «…спросить у юристов. Первая консультация бесплатная, заявка на моём сайте» (31.12.2026)
            return fr[k][0][0] if slova(' '.join(t[k:])) else None   # разбор договора — своя услуга, её оставляем
    return None

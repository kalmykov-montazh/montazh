# vybor.py — какую плашку ставить. Список и темы — spisok.json, картинки — png/<имя>.png
# python3 vybor.py            весь список по группам
# python3 vybor.py krug 7     7-я плашка общего круга (номер ролика в пачке), чтобы соседние ролики не повторялись
import json,os,re,sys
D=os.path.dirname(os.path.abspath(__file__)); S=json.load(open(f'{D}/spisok.json')); P={x['imya']:x for x in S}
# 20.12.2026 (Евгений, единая концепция): половина круга — поездки и VPN, юристы 3 из 20 (потолок 35%), остальное партнёры. Калькулятор и разбор договора — только в ролик ровно на эту тему
# 21.12.2026: круг 30 — 16 поездки и VPN, юристы 5, партнёры 7, своё 2; плашки-ситуации Muse
# 21.12.2026: круг 30 — 16 поездки и VPN, юристы 5, партнёры 7, своё 2; плашки-ситуации Muse
# 21.12.2026: круг 30 — 16 поездки и VPN, юристы 5, партнёры 7, своё 2; плашки-ситуации Muse
# 21.12.2026 вечер: zhile (Сергей: снять, сдать, купить, продать) вместо медстраховки, страховка для ВНЖ в круге осталась
# 28.12.2026: +3 партнёрские (avtotur, perevodchik, diplom), круг 33
KRUG=['oteli', 'yurist', 'otel_pervye', 'shkoly', 'bilety', 'avtotur', 'vpn_bank', 'ipoteka', 'reys_otmenili', 'strahovka_vnzh', 'arenda_avto', 'zashita_vnzh', 'rodnye', 'perevodchik', 'esim', 'perevod', 'bagazh_vecher', 'yuristy', 'poezda', 'avto', 'transfer', 'vpn', 'shkoly_viza', 'avto_svoey', 'diplom', 'yurist', 'strahovka_poezdka', 'shpargalki', 'paromy', 'zhile', 'polet', 'yuristy', 'vse_dlya_zhizni']
# 22.12.2026: снятые и приостановленные услуги пишет reklama/reklama.py в snyato.json — их плашки не ставим ни по кругу, ни по теме
SN=set(json.load(open(f'{D}/snyato.json'))) if os.path.exists(f'{D}/snyato.json') else set()
KRUG=[i for i in KRUG if i not in SN]; S=[x for x in S if x['imya'] not in SN]
def png(i): return f'{D}/png/{i}.png'
def krug(n): return KRUG[n%len(KRUG)]
# концовка: по её тексту найти плашку той же темы (первое совпадение)
TX=[('автотур|машин[а-яё]* (в|из) европ','avtotur'),('переводчик|не хватает испанского','perevodchik'),('омологац|диплом','diplom'),('снять, сдать|сдать, купить|купить или продать|агент по недвижимости|квартир[а-я]* в валенсии','zhile'),('ищете квартир|отель на перв|первые пару недель','otel_pervye'),('своей машины','avto_svoey'),('родн|родител|в гости','rodnye'),('опоздал|отменили рейс|компенсац','reys_otmenili'),('выселились|только вечером|чемодан на хранени','bagazh_vecher'),('банк или приложени|не открывается банк','vpn_bank'),('учебн[а-я]* виз|учиться в испании','shkoly_viza'),('поездом|билеты на поезд','poezda'),('страховк[а-я]* для внж','strahovka_vnzh'),('для жизни в испании|всё для жизни|все для жизни','vse_dlya_zhizni'),('растамож|номерах|пригоняете|машина в испании','avto'),('аренд[а-я]* авто|аренда машин|нужна машина|машина на время','arenda_avto'),('задерж|отменили рейс|деньги за билет|компенсац','reys'),('трансфер|прилетаете|такси','transfer'),('роуминг|esim|связь за границей','esim'),('поезд|паром','paromy'),('багаж|чемодан','bagazh'),('vpn|впн|не открывается','vpn'),('декларац|налог','nalogi'),('автономо','avtonomo'),('украин.*(деньг|перевод)|(деньг|перевод).*украин','perevod_ua'),('перевод денег|деньги в испани','perevod'),('сда[её]те|управлени','upravlenie'),('ипотек','ipoteka'),('калькулятор','kalkulyator'),('защит','zashita_vnzh'),('разбор|разберу|подписываете','dogovor'),('снимаете|гайд по аренде','arenda'),('юрист','yurist'),('растамож|номерах|пригоняете|машина в испании','avto'),('испанский|языков','shkoly'),('валенси','gid_valensiya'),('медстрах|страховк','strahovka'),('отел','oteli'),('билет','bilety'),('летите','polet'),('переезд|переезжаете','pereezd'),('шпаргал|документ','shpargalki')]
def po_tekstu(t,zapas=None):
    t=t.lower()
    for r,k in TX:
        if k not in SN and re.search(r,t): return k
    return zapas
if __name__=='__main__':
    if sys.argv[1:2]==['krug']: print(krug(int(sys.argv[2])))
    else:
        for g,n in (('krug','ОБЩИЙ КРУГ'),('tema','ТОЛЬКО ПО ТЕМЕ'),('net','В РОЛИКИ НЕ СТАВИМ')):
            print('\n'+n); [print(f"  {x['imya']:18} {x['krupno']} / {x['vtoraya']}   [{x['temy']}]") for x in S if x['gde']==g]

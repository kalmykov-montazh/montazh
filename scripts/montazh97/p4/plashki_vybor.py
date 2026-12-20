# vybor.py — какую плашку ставить. Список и темы — spisok.json, картинки — png/<имя>.png
# python3 vybor.py            весь список по группам
# python3 vybor.py krug 7     7-я плашка общего круга (номер ролика в пачке), чтобы соседние ролики не повторялись
import json,os,re,sys
D=os.path.dirname(os.path.abspath(__file__)); S=json.load(open(f'{D}/plashki/spisok.json')); P={x['imya']:x for x in S}
# 20.12.2026 (Евгений, единая концепция): половина круга — поездки и VPN, юристы 3 из 20 (потолок 35%), остальное партнёры. Калькулятор и разбор договора — только в ролик ровно на эту тему
KRUG=['oteli','yurist','arenda_avto','shkoly','bilety','vpn','ipoteka','reys','strahovka','esim','zashita_vnzh','bagazh','transfer','avto','strahovka_poezdka','perevod','paromy','yuristy','polet','shpargalki']
def png(i): return f'{D}/plashki/plashka_new_{i}.png'
def krug(n): return KRUG[n%len(KRUG)]
# концовка: по её тексту найти плашку той же темы (первое совпадение)
TX=[('растамож|номерах|пригоняете|машина в испании','avto'),('аренд[а-я]* авто|аренда машин|нужна машина|машина на время','arenda_avto'),('задерж|отменили рейс|деньги за билет|компенсац','reys'),('трансфер|прилетаете|такси','transfer'),('роуминг|esim|связь за границей','esim'),('поезд|паром','paromy'),('багаж|чемодан','bagazh'),('vpn|впн|не открывается','vpn'),('декларац|налог','nalogi'),('автономо','avtonomo'),('украин.*(деньг|перевод)|(деньг|перевод).*украин','perevod_ua'),('перевод денег|деньги в испани','perevod'),('сда[её]те|управлени','upravlenie'),('ипотек','ipoteka'),('калькулятор','kalkulyator'),('защит','zashita_vnzh'),('разбор|разберу|подписываете','dogovor'),('снимаете|гайд по аренде','arenda'),('юрист','yurist'),('растамож|номерах|пригоняете|машина в испании','avto'),('испанский|языков','shkoly'),('валенси','gid_valensiya'),('медстрах|страховк','strahovka'),('отел','oteli'),('билет','bilety'),('летите','polet'),('переезд|переезжаете','pereezd'),('шпаргал|документ','shpargalki')]
def po_tekstu(t,zapas=None):
    t=t.lower()
    for r,k in TX:
        if re.search(r,t): return k
    return zapas
if __name__=='__main__':
    if sys.argv[1:2]==['krug']: print(krug(int(sys.argv[2])))
    else:
        for g,n in (('krug','ОБЩИЙ КРУГ'),('tema','ТОЛЬКО ПО ТЕМЕ'),('net','В РОЛИКИ НЕ СТАВИМ')):
            print('\n'+n); [print(f"  {x['imya']:18} {x['krupno']} / {x['vtoraya']}   [{x['temy']}]") for x in S if x['gde']==g]

# vybor.py — какую плашку ставить. Список и темы — spisok.json, картинки — png/<имя>.png
# python3 vybor.py            весь список по группам
# python3 vybor.py krug 7     7-я плашка общего круга (номер ролика в пачке), чтобы соседние ролики не повторялись
import json,os,re,sys
D=os.path.dirname(os.path.abspath(__file__)); S=json.load(open(f'{D}/plashki/spisok.json')); P={x['imya']:x for x in S}
KRUG=['yurist','oteli','zashita_vnzh','bilety','vpn','shpargalki','esim','perevod','arenda_avto','yuristy','strahovka_poezdka','polet','pereezd','transfer']
def png(i): return f'{D}/plashki/plashka_new_{i}.png'
def krug(n): return KRUG[n%len(KRUG)]
# концовка: по её тексту найти плашку той же темы (первое совпадение)
TX=[('декларац|налог','nalogi'),('автономо','avtonomo'),('украин.*(деньг|перевод)|(деньг|перевод).*украин','perevod_ua'),('перевод денег|деньги в испани','perevod'),('сда[её]те|управлени','upravlenie'),('калькулятор','kalkulyator'),('ипотек','ipoteka'),('защит','zashita_vnzh'),('разбор|разберу|подписываете','dogovor'),('снимаете|гайд по аренде','arenda'),('юрист','yurist'),('растамож|номерах|пригоняете|машина в испании','avto'),('испанский|языков','shkoly'),('валенси','gid_valensiya'),('медстрах|страховк','strahovka'),('отел','oteli'),('билет','bilety'),('летите','polet'),('переезд|переезжаете','pereezd'),('шпаргал|документ','shpargalki')]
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

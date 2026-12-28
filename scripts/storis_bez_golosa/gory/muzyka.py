"""Листики «музыка.txt» в папки роликов (Евгений 28.12.2026). python3 muzyka.py <папка> : пишет 01.txt … 10.txt и ded.txt"""
import sys,os
K="Как поставить: найдите песню в поиске музыки, внизу появится полоска. Подвиньте её пальцем туда, где музыка громче и сильнее всего. Вырезать ничего не надо, приложение само обрежет под длину ролика"
D={
"01":("Край","тревожная",["In the House In a Heartbeat John Murphy","Lux Aeterna Clint Mansell","Run Boy Run Woodkid"],"suspense"),
"02":("Коты на краю обрыва","смешная, крадущаяся",["Stray Cat Strut Stray Cats","The Pink Panther Theme Henry Mancini","Sneaky Snitch Kevin MacLeod"],"funny sneaky"),
"03":("Иди за мной","тревожная, с нарастанием",["Time Hans Zimmer","Mountains Hans Zimmer","Way Down We Go KALEO"],"cinematic tension"),
"04":("Скалолазы","бодрая, напряжённая",["Run Boy Run Woodkid","Iron Woodkid","Victory Two Steps From Hell"],"epic"),
"05":("Одним дублем","тревожная, нарастает медленно",["Adagio in D Minor John Murphy","Lux Aeterna Clint Mansell","Intro The xx"],"suspense"),
"06":("Вид и закат","красивая, спокойная",["Experience Ludovico Einaudi","Sunset Lover Petit Biscuit","Nuvole Bianche Ludovico Einaudi"],"sunset piano"),
"07":("Пошли со мной","красивая, зовёт в дорогу",["Cornfield Chase Hans Zimmer","Outro M83","Wait M83"],"adventure"),
"08":("Дорога в горы","дорожная, лёгкая",["Outro M83","Sunset Lover Petit Biscuit","Intro The xx"],"road trip"),
"09":("По камням","тревожная",["No Time for Caution Hans Zimmer","In the House In a Heartbeat John Murphy","Iron Woodkid"],"cinematic tension"),
"10":("Скалы с очков","тревожная",["Mountains Hans Zimmer","Time Hans Zimmer","Adagio in D Minor John Murphy"],"suspense"),
"ded":("Статуя пожала руку","сказочная, рождественская",["Dance of the Sugar Plum Fairy Tchaikovsky","Carol of the Bells","The Pink Panther Theme Henry Mancini"],"christmas magic"),
}
if __name__=="__main__":
    o=sys.argv[1]; os.makedirs(o,exist_ok=True)
    for k,(n,v,p,z) in D.items():
        t=f"МУЗЫКА: {n}\nКакая нужна: {v}\n\n1 (лучшая)\n{p[0]}\n\n2\n{p[1]}\n\n3\n{p[2]}\n\nЕсли нет ни одной, наберите в поиске и возьмите любую похожую\n{z}\n\n{K}\n"
        if k=="03": t+="\nДля YouTube берите файл «для YouTube, 57 секунд», длинный туда не ставьте\n"
        open(f"{o}/{k}.txt","w").write(t)

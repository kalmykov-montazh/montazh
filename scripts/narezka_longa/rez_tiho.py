# rez_tiho.py <шортс.json> — не режем ли слово по живому (Евгений 26.12.2026 18:31: в «Валенсия – Рим» от «маршрут» осталось «марш»; время слов у распознавания врёт до 0,5 с, верить только громкости)
# КОНЕЦ куска: последние 0,02 с должны быть тише −45 дБ, иначе слово обрезано — ошибка, двигать конец куска до тишины. НАЧАЛО: громко прямо перед куском — предупреждение, послушать.
import sys,json,numpy as np,soundfile as sf
def proverit(C):
    G={};bad=[]
    def g(k):
        if k not in G:G[k]=sf.read(C['long']+'/g2.wav' if k=='L' else f"{C['doz']}/{k}_g.wav",dtype='float32')
        return G[k]
    def db(k,t,h=.02):
        x,sr=g(k);s=x[max(0,int(t*sr)):int((t+h)*sr)];return 20*np.log10(np.sqrt((s**2).mean())+1e-6) if len(s) else -120
    for q in C['kuski']:
        k,a,b=q if len(q)==3 else ['L']+q
        if k!='L':a/=1.2;b/=1.2
        n=round((b-a)*30)/30;b=a+n
        e=max(db(k,b-.02,.01),db(k,b-.01,.01))
        if e>-45:
            t=next((round(b+i*.01,2) for i in range(80) if max(db(k,b+i*.01+j*.01) for j in range(4))<-50),None);bad.append(f'{q}: конец куска громкий ({e:.0f} дБ), слово срезано. Тишина с {t if k=="L" or t is None else round(t*1.2,2)}')
        s=db(k,a-.03,.03)
        if s>-45:print('ПОСЛУШАТЬ НАЧАЛО',q,f'{s:.0f} дБ перед куском')
    return bad
if __name__=='__main__':
    for f in sys.argv[1:]:print(f.split('/')[-1],proverit(json.load(open(f))) or 'концы целые')

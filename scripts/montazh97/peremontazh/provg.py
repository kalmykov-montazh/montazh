# provg.py N… — дырки в субтитрах >0.9 с, паузы, слова подогнаны ли
import json,sys
for n in sys.argv[1:]:
    W=json.load(open(f'rob/{n}/words_final.json')); L=open(f'rob/{n}/log.txt').read()
    print('##',n,[ (a['w'],round(a['e'],1),round(b['s'],1),b['w']) for a,b in zip(W,W[1:]) if b['s']-a['e']>.9])
    print('\n'.join(l for l in L.split('\n') if l.startswith(('паузы','стык','конец тела','тело-конц','последнее','карточка','громкость хук','длина'))))

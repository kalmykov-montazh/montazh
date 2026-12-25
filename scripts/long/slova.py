import json
R=json.load(open('/home/claude/vse/rez.json'));TL=json.load(open('/home/claude/vse/tl.json'))
o=TL['body'];W=[]
da=json.load(open('/home/claude/sait_long/b.json'));db=json.load(open('/home/claude/chast2/b.json'))
G=[[w[0],w[1],w[1]+.1] for w in da['g']]+[[w[0],w[1]+10000,w[1]+10000.1] for w in db['g']]
H=[w[:3] for w in da['w']]+[[w[0],w[1]+10000,w[2]+10000] for w in db['w']]
def m(L):
    out=[];o=TL['body']
    for a,b in R['body']:
        out+=[[w[0],round(o+(max(w[1],a)-a)/1.2,3),round(o+(min(w[2],b)-a)/1.2,3)] for w in L if a-.12<=w[1]<=b-.04];o+=(b-a)/1.2
    return out
if __name__=='__main__':
    import sys
    a,b=map(float,sys.argv[1:3])
    print(' '.join(f'{w[0]}[{w[1]:.2f}]' for w in m(H) if a<=w[1]<=b));print('---W');print(' '.join(w[0] for w in m(G) if a<=w[1]<=b))

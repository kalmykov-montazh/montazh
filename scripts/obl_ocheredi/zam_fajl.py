# zam_fajl.py — новая обложка ВНУТРЬ файла у роликов, которые уже стоят в очереди (27.12.2026): первые 4 кадра = обложка.jpg из папки «К публикации»,
# звук копируется, новый файл идёт во ВСЕ посты Blotato (все сети) и в папку (Facebook). Время и тексты не меняются. Запуск: zam_fajl.sh 329 330 …
import subprocess,copy,os,re,json,time,sys,urllib.request,urllib.error
import cv2,numpy as np
NN='@N@'.split()
Q='montazh:Брокер/К публикации/';ST='montazh:Брокер/Старые версии/Обложки до формата 26.12/'
R=lambda *a:subprocess.run(['rclone',*a],capture_output=True,text=True)
R('copyto','montazh:Общее/Робот/blotato_ключ.txt','/tmp/k.txt');KEY=open('/tmp/k.txt',encoding='utf-8-sig').read().strip()
def api(m,p,b=None):
    r=urllib.request.Request('https://backend.blotato.com/v2'+p,data=json.dumps(b).encode() if b is not None else None,method=m,headers={'blotato-api-key':KEY,'accept':'application/json','content-type':'application/json'})
    for k in range(4):
        try:
            with urllib.request.urlopen(r,timeout=90) as x: t=x.read();return json.loads(t) if t else None
        except urllib.error.HTTPError as e:
            if e.code not in(429,500,502,503) or k==3: raise
            time.sleep(20)
def up(p):
    u=api('POST','/media/uploads',{'filename':'video.mp4'})
    with urllib.request.urlopen(urllib.request.Request(u['presignedUrl'],data=open(p,'rb').read(),method='PUT',headers={'Content-Type':'video/mp4'}),timeout=900) as x: assert x.status<300
    assert ves(u['publicUrl'])==os.path.getsize(p),'загрузка не полная'
    return u['publicUrl']
def ves(u):
    with urllib.request.urlopen(urllib.request.Request(u,method='HEAD'),timeout=90) as x: return int(x.headers['content-length'])
def spisok():
    c='';L={}
    while True:
        r=api('GET','/schedules?limit=50'+(f'&cursor={c}' if c else ''))
        for i in r.get('items') or []: L[i['id']]=i
        c=r.get('cursor') or r.get('nextCursor')
        if not c: return L
def per(t):
    t=re.sub('[#⠀]','',t or '').strip();return t.splitlines()[0].strip()[:30].lower() if t else ''
md=lambda f:subprocess.run(['ffmpeg','-v','error','-i',f,'-map','0:a','-c','copy','-f','md5','-'],capture_output=True,text=True).stdout
def kadry(f):
    c=cv2.VideoCapture(f);k=[cv2.resize(c.read()[1],(270,480)).astype(float) for _ in range(9)];return k,int(c.get(7)),(c.get(3),c.get(4))
E=lambda a,b:round(float(np.abs(a-b).mean()),1)
def pauza(f,cover):
    # 30.12.2026: в TikTok обложка стоит 0,3 с до голоса. Правило одно, берём функцию из robot/blotato.py. Возвращает путь к файлу
    import ast,shutil;W=os.environ.get('GITHUB_WORKSPACE','.');ns={'re':re,'os':os,'subprocess':subprocess}
    for x in ast.parse(open(W+'/robot/blotato.py',encoding='utf-8').read()).body:
        if isinstance(x,ast.FunctionDef) and x.name=='_tt_pauza': exec(compile(ast.Module([x],[]),'blotato','exec'),ns)
    o=f[:-4]+'_tt.mp4';return o if ns['_tt_pauza'](shutil.which('ffmpeg'),f,cover,o)=='готово' else f
D=[x.rstrip('/') for x in R('lsf',Q,'--dirs-only').stdout.splitlines()]
def odin(n):
    d=[x for x in D if x.startswith(n+' ')]
    if len(d)!=1: return print(n,'НЕ СДЕЛАНО: папки нет',d)
    d=d[0];M=[x for x in R('lsf',Q+d).stdout.splitlines() if x.startswith('!!!') and x.endswith('.mp4')];assert len(M)==1,M
    M=M[0];a,b,o=f'/tmp/{n}a.mp4',f'/tmp/{n}b.mp4',f'/tmp/{n}.jpg'
    assert R('copyto',Q+d+'/'+M,a).returncode==0 and R('copyto',Q+d+'/обложка.jpg',o).returncode==0
    O=cv2.resize(cv2.imread(o),(270,480)).astype(float);A,na,wh=kadry(a);novyj=E(A[0],O)>=7
    if novyj:
        subprocess.run(['ffmpeg','-v','error','-y','-i',a,'-i',o,'-filter_complex',"[1]scale=1080:1920,setsar=1[o];[0][o]overlay=enable='lt(n,4)',format=yuv420p",'-map','0:a','-c:a','copy','-c:v','libx264','-preset','medium','-crf','17','-maxrate','12000k','-bufsize','24000k','-x264-params','aq-mode=3','-movflags','+faststart',b],check=True)
        X,nb,w2=kadry(b);r=[E(X[0],O),E(X[3],O),E(X[4],A[4]),E(X[8],A[8]),E(A[3],A[4])]
        ok=na==nb and w2==(1080,1920) and md(a)==md(b)!='' and max(r[:2])<7 and max(r[2:4])<5 and r[4]>8
        print(n,na,nb,r,'звук тот же',md(a)==md(b))
        if not ok: return print(n,'НЕ СДЕЛАНО: проверка кадров')
        assert R('copyto',Q+d+'/'+M,ST+d+'/'+M).returncode==0,'копия старого не сохранилась'
    else: b=a
    ps=per(R('cat',Q+d+'/упаковка.txt').stdout);S=spisok();sa,sb=os.path.getsize(a),os.path.getsize(b);u=ub=None;Z={}
    P=[(i,it) for i,it in S.items() if per(it['draft']['content'].get('text'))==ps or per(it['draft']['target'].get('title'))==ps]
    for i,it in P:
        t=it['draft']['target']['targetType'];m=(it['draft']['content'].get('mediaUrls') or [''])[0]
        if '.mp4' not in m: continue
        if t=='tiktok' and R('lsf',Q+d+'/тикток.mp4').stdout.strip(): print(n,'TikTok не трогаю, там своя копия без юристов: удалить тикток.json и тикток.mp4, пересобрать (scripts/tiktok_kopiya/README.md)');continue
        if t=='tiktok' and not novyj: continue      # там свой файл с паузой 0,3 с, размер другой
        v=ves(m)
        if not novyj and (v==sb or (t=='bluesky' and sb>95<<20)): continue
        if t=='bluesky' and sb>95<<20:
            if not ub:
                s=na/30;k=max(800,min(6000,int(88*8*1024/s)-160));c=f'/tmp/{n}c.mp4'
                subprocess.run(['ffmpeg','-v','error','-y','-i',b,'-c:v','libx264','-preset','veryfast','-b:v',f'{k}k','-maxrate',f'{int(k*1.3)}k','-bufsize',f'{k*2}k','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',c],check=True)
                assert os.path.getsize(c)<100e6 and E(kadry(c)[0][0],O)<9;ub=up(c)
            nu=ub
        elif t=='tiktok': nu=up(pauza(b,o))
        else: u=u or up(b);nu=u
        z=copy.deepcopy(it['draft']);z['content']['mediaUrls']=[nu]
        try: api('PATCH','/schedules/'+i,{'patch':{'draft':z}});Z[i]=nu
        except urllib.error.HTTPError as e: print(n,t,'ОТКАЗ',e.code,e.read()[:200])
    if novyj: assert R('copyto',b,Q+d+'/'+M).returncode==0,'папка не обновлена'
    S2=spisok();g=[];pl=[]
    for i,nu in Z.items():
        x,y=S[i],S2.get(i);t=x['draft']['target']['targetType']
        q=copy.deepcopy(x['draft']);q['content']['mediaUrls']=[nu]
        (g if y and y['draft']==q and y['scheduledAt']==x['scheduledAt'] else pl).append(t)
    print(n,'ГОТОВО' if not pl and len(S2)>=len(S) else 'ПРОВЕРИТЬ',d,sa,'→',sb,'| сети:',*g,'| не сошлось:',pl,'| постов найдено',len(P),'| папка',R('lsf',Q+d+'/'+M,'--format','s').stdout.strip()==str(sb),'| очередь',len(S),len(S2))
    for f in(a,b):
        if os.path.exists(f): os.remove(f)
for n in NN:
    try: odin(n)
    except Exception as e: print(n,'НЕ СДЕЛАНО:',type(e).__name__,str(e)[:200])
    sys.stdout.flush()

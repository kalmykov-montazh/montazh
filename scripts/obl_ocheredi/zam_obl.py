import subprocess,copy,os
NN='@N@'.split()
subprocess.run(['git','clone','-q','--depth','1','-b','@B@','https://github.com/'+os.environ['GITHUB_REPOSITORY'],'/tmp/obl'],check=True)
R=lambda *a:subprocess.run(['rclone',*a],capture_output=True,text=True)
Q='montazh:Брокер/К публикации/';ST='montazh:Брокер/Старые версии/Обложки до формата 26.12/'
def up(p):
    u=api('POST','/media/uploads',{'filename':'cover.jpg'})[1]
    with urllib.request.urlopen(urllib.request.Request(u['presignedUrl'],data=open(p,'rb').read(),method='PUT',headers={'Content-Type':'image/jpeg'}),timeout=300) as x: assert x.status<300
    return u['publicUrl']
def spisok():
    c='';L={}
    while True:
        r=api('GET','/schedules?limit=50'+(f'&cursor={c}' if c else ''))[1]
        for i in r.get('items') or []: L[i['id']]=i
        c=r.get('cursor') or r.get('nextCursor')
        if not c: return L
D=[x.rstrip('/') for x in R('lsf',Q,'--dirs-only').stdout.splitlines()];A=spisok();DEL={}
for n in NN:
    d=[x for x in D if x.startswith(n+' ')]
    if len(d)!=1: print(n,'ПАПКИ НЕТ',d); continue
    d=d[0];f='/tmp/obl/%s.jpg'%n;ps=R('cat',Q+d+'/упаковка.txt').stdout.strip().splitlines()[0].strip()
    ok=1
    for o in ('обложка.jpg','обложка инста.jpg'):
        if R('lsf',Q+d+'/'+o).stdout.strip():
            ok&=R('copyto',Q+d+'/'+o,ST+d+'/'+o).returncode==0
            if o!='обложка.jpg' and ok: ok&=R('copyto',f,Q+d+'/'+o).returncode==0
    assert ok,'старая обложка не сохранилась '+d
    r=R('copyto',f,Q+d+'/обложка.jpg');cov=up(f);k=0
    for i,it in A.items():
        dr=it['draft'];t=dr['target']['targetType']
        if t in('youtube','instagram') and (dr['content']['text'] or '').strip().splitlines()[0].strip()==ps:
            z=copy.deepcopy(dr);z['target']['thumbnailUrl' if t=='youtube' else 'coverImageUrl']=cov
            try: api('PATCH','/schedules/'+i,{'patch':{'draft':z}});DEL[i]=(n,t,cov);k+=1
            except urllib.error.HTTPError as e: print(n,t,'ОТКАЗ',e.code,e.read()[:200])
    print(n,'папка',r.returncode==0,'постов',k,'|',ps)
Z=spisok()
for i,(n,t,cov) in DEL.items():
    a,z=A[i],Z.get(i)
    if not z: print(n,t,'НЕТ В ОЧЕРЕДИ');continue
    tz=z['draft']['target'];print(n,t,'обложка новая',(tz.get('thumbnailUrl') or tz.get('coverImageUrl'))==cov,'время то же',a['scheduledAt']==z['scheduledAt'],'текст и файл те же',a['draft']['content']==z['draft']['content'])
print('в очереди было',len(A),'стало',len(Z))

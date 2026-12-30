# pauza_ocheredi.py — у роликов TikTok, УЖЕ стоящих в Blotato: обложка 0,3 с в тишине до голоса (30.12.2026). Меняется только видео TikTok.
# bash pauza_ocheredi.sh              → всем в очереди; повторный запуск ничего не портит («уже стоит»)
import copy as _c
src=open('z0.py',encoding='utf-8').read();exec(src[:src.index("def odin(n)")])
from datetime import datetime,timezone,timedelta
S=spisok();T=sorted([(it['scheduledAt'],i) for i,it in S.items() if it['draft']['target']['targetType']=='tiktok' and '.mp4' in (it['draft']['content'].get('mediaUrls') or [''])[0]])
print('роликов TikTok в очереди',len(T));gde={}
for x in D: gde.setdefault(per(R('cat',Q+x+'/упаковка.txt').stdout),[]).append(x)
dl=lambda f:float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout or 0)
for k,(kogda,i) in enumerate(T):
    it=S[i];nm=per(it['draft']['content'].get('text'))
    try:
        if datetime.fromisoformat(kogda.replace('Z','+00:00'))-datetime.now(timezone.utc)<timedelta(minutes=12): print(kogda[5:16],nm,'НЕ ТРОГАЮ: выходит сейчас');continue
        p=gde.get(nm) or [];a=f'/tmp/p{k}.mp4';o=f'/tmp/p{k}.jpg'
        if len(p)!=1: print(kogda[5:16],nm,'НЕ СДЕЛАНО: папка',p);continue
        m=it['draft']['content']['mediaUrls'][0];urllib.request.urlretrieve(m,a);assert R('copyto',Q+p[0]+'/обложка.jpg',o).returncode==0
        b=pauza(a,o)
        if b==a: print(kogda[5:16],p[0],'уже стоит');os.remove(a);continue
        c=cv2.VideoCapture(b);F=[c.read()[1] for _ in range(16)];g=cv2.imread(o);z=lambda y:cv2.resize(y,(270,480)).astype(float)
        stoit=sum(E(z(y),z(g))<9 for y in F[:16]);cv2.imwrite(f'pics/{p[0][:3]}.jpg',np.hstack([cv2.resize(y,(130,231)) for y in F[::2]]))
        x=subprocess.run(['ffmpeg','-hide_banner','-i',b,'-t','1.5','-af','silencedetect=n=-38dB:d=0.05','-vn','-f','null','-'],capture_output=True,text=True).stderr
        q=re.search(r'silence_end: ([\d.]+)',x);tish=q and q[1][:5]
        assert stoit>=8,f'обложка стоит {stoit} кадров'
        n=_c.deepcopy(it['draft']);n['content']['mediaUrls']=[up(b)];n['target']['videoCoverTimestamp']=0
        now=spisok().get(i)
        if not now or now['draft']!=it['draft'] or now['scheduledAt']!=it['scheduledAt']: print(kogda[5:16],p[0],'НЕ СДЕЛАНО: пост поменял другой чат');continue
        api('PATCH','/schedules/'+i,{'patch':{'draft':n}});y=spisok().get(i)
        print(kogda[5:16],p[0],'ГОТОВО' if y and y['draft']==n and y['scheduledAt']==it['scheduledAt'] else 'ПРОВЕРИТЬ','| обложка кадров',stoit,'| голос с',tish,'| длина',round(dl(a),2),'→',round(dl(b),2))
        os.remove(a);os.remove(b)
    except Exception as ex: print(kogda[5:16],nm,'НЕ СДЕЛАНО:',type(ex).__name__,str(ex)[:200])
    sys.stdout.flush()
print('постов в очереди было',len(S),'стало',len(spisok()))

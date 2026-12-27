# proverka_ocheredi.py — у каждого поста с роликом в Blotato скачать первый кадр и сравнить с обложка.jpg из папки «К публикации». Ничего не меняет
src=open('z0.py',encoding='utf-8').read();exec(src[:src.index("def odin(n)")])
from concurrent.futures import ThreadPoolExecutor as T
S=spisok();S2=spisok();S.update(S2);C={}
for d in D:
    if re.match(r'\d{3} ',d):
        n=d[:3];R('copyto',Q+d+'/обложка.jpg',f'/tmp/{n}.jpg');M=[x for x in R('lsf',Q+d,'--format','sp').stdout.splitlines() if ';!!!' in x and x.endswith('.mp4')]
        C[per(R('cat',Q+d+'/упаковка.txt').stdout)]=(n,cv2.resize(cv2.imread(f'/tmp/{n}.jpg'),(270,480)).astype(float),int(M[0].split(';')[0]))
def f(x):
    i,it=x;dr=it['draft'];t=dr['target']['targetType'];m=(dr['content'].get('mediaUrls') or [''])[0];c=C.get(per(dr['content'].get('text'))) or C.get(per(dr['target'].get('title')))
    if '.mp4' not in m or not c: return
    p=f'/tmp/k{i}.png'
    for _ in range(3):
        subprocess.run(['ffmpeg','-v','error','-y','-i',m,'-frames:v','1','-vf','scale=270:480',p],capture_output=True,timeout=300)
        if os.path.exists(p): break
    e=E(cv2.imread(p).astype(float),c[1]) if os.path.exists(p) else 999;v=ves(m)
    return c[0],it['scheduledAt'][5:16],t[:5]+('' if e<9 else f' СТАРАЯ({e})')+('' if v==c[2] or t=='bluesky' else f' ФАЙЛ {v}≠{c[2]}'),e<9
G={}
for r in T(6).map(f,S.items()):
    if r: G.setdefault((r[0],r[1]),[]).append(r[2:])
for k in sorted(G): print(*k,*sorted(a for a,_ in G[k]))
print('всего постов',len(S),'с роликами',sum(map(len,G.values())),'старая обложка у',sum(not b for v in G.values() for _,b in v))

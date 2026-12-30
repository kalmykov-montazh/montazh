# oblozhka_stoit.py — ПРОБА 30.12.2026 (Евгений): чтобы обложка в сетке TikTok не мигала без закрепления руками.
# Только файл TikTok: в начале обложка 0,3 с в тишине до голоса, в конце та же обложка 0,3 с, videoCoverTimestamp указывает на конец.
# Запуск: bash oblozhka_stoit.sh <id поста в Blotato> sobrat [oba|nachalo|konec] [ссылка на исходный файл]   → кадры и ссылка, очередь не тронута
#         bash oblozhka_stoit.sh <id поста> postavit <ссылка> <мс>   → меняет только видео и videoCoverTimestamp этого поста
src=open('z0.py',encoding='utf-8').read();exec(src[:src.index("def odin(n)")])
A='@A@'.split();I=A[0];S=spisok();it=S[I];q=copy.deepcopy(it['draft']);assert q['target']['targetType']=='tiktok'
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True)
if A[1]=='sobrat':
    V=A[2] if len(A)>2 else 'oba';m=A[3] if len(A)>3 else q['content']['mediaUrls'][0];a,b='/tmp/a.mp4','/tmp/b.mp4';urllib.request.urlretrieve(m,a)
    print('пост',it['scheduledAt'],per(q['content']['text']),'\nбыло',m)
    c=cv2.VideoCapture(a);fr=c.get(5);n=int(c.get(7));f=round(fr);assert abs(fr-f)<.05,fr
    x=sh(f"ffmpeg -hide_banner -i {a} -t 2 -af silencedetect=n=-38dB:d=0.03 -vn -f null -").stderr
    g=re.search(r'silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)',x);tish=float(g[2]) if g and float(g[1])<.02 else 0.
    K=round(.3*f);N=0 if V=='konec' else max(1,K-int(tish*f));K=0 if V=='nachalo' else K;z=N/f
    print('кадров',n,'к/с',fr,'тишина в начале',tish,'добавляю кадров в начало',N,'в конец',K)
    fc=f"[0:v]fps={f},setsar=1,format=yuv420p,split=3[p][q][r];[p]trim=end_frame={n},setpts=PTS-STARTPTS[v];";W=''
    if N: fc+=f"[q]trim=end_frame=1,loop={N-1}:1:0,setpts=N/{f}/TB[s];";W+='[s]'
    else: fc+="[q]nullsink;"
    W+='[v]'
    if K: fc+=f"[r]trim=end_frame=1,loop={K-1}:1:0,setpts=N/{f}/TB[e];";W+='[e]'
    else: fc+="[r]nullsink;"
    fc+=f"{W}concat=n={W.count('[')}:v=1:a=0[o];[0:a]atrim=end={n/f},adelay={round(z*1000)}:all=1,apad=whole_dur={(N+n+K)/f}[u]"
    r=sh(f'ffmpeg -v error -y -i {a} -filter_complex "{fc}" -map "[o]" -map "[u]" -c:v libx264 -preset medium -crf 17 -maxrate 14000k -bufsize 28000k -x264-params aq-mode=3 -c:a aac -b:a 256k -movflags +faststart {b}');assert r.returncode==0,r.stderr
    d=cv2.VideoCapture(b);nb=int(d.get(7));F=[d.read()[1] for _ in range(N+9)]
    c=cv2.VideoCapture(a);P=[c.read()[1] for _ in range(9)];ob=P[0]
    e=lambda u,v:round(float(np.abs(u.astype(float)-v).mean()),1)
    T=int((N+n+K*.4)/f*1000) if K else 0
    c.set(1,n-2);la=c.read()[1];L=[];d.set(1,N+n-2);L=[y for y in (d.read()[1] for _ in range(K+2)) if y is not None]
    d.set(0,T);tk=d.read()[1]
    print('стало кадров',nb,'ждали',N+n+K,'| начало=обложка',e(F[0],ob),'| ролик на месте',e(F[N+8],P[8]),e(L[0],la),'| конец=обложка',*([e(L[2],ob),e(L[-1],ob)] if K else ['нет']),'| последний кадр',e(L[-1],la),'| кадр обложки',T,'мс',e(tk,ob))
    print(sh(f"ffprobe -v error -show_entries stream=codec_name,duration,bit_rate -of compact {a};ffprobe -v error -show_entries stream=codec_name,duration,bit_rate -of compact {b};ls -l {a} {b};ffmpeg -hide_banner -i {b} -t 1.5 -af silencedetect=n=-38dB:d=0.05 -vn -f null - 2>&1|grep silence_").stdout)
    h=lambda y:cv2.resize(y,(200,356))
    cv2.imwrite('pics/nachalo.jpg',np.hstack([h(y) for y in F[::2][:10]]));cv2.imwrite('pics/konec.jpg',np.hstack([h(y) for y in L[:11]]))
    print('НОВЫЙ',up(b),T)
else:
    q['content']['mediaUrls']=[A[2]];q['target']['videoCoverTimestamp']=int(A[3]);api('PATCH','/schedules/'+I,{'patch':{'draft':q}})
    S2=spisok();y=S2.get(I);print('ГОТОВО' if y and y['draft']==q and y['scheduledAt']==it['scheduledAt'] else 'ПРОВЕРИТЬ',y and (y['scheduledAt'],y['draft']['content']['mediaUrls'],y['draft']['target']),len(S),len(S2))

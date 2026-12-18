import json,sys,os,shutil,subprocess
from PIL import Image
D='/mnt/user-data/uploads/Downloads'
n=sys.argv[1]; v=f'v{n}'
c=json.load(open(f'{v}/cfg.json'))
keys=list(c['images'])
REAL={'gruzovik':'img_101_ochered','ochered':'img_101_sms','sms':'img_102_perevod','perevod':'img_102_uzhin','uzhin':'img_102_nalogovaya','nalogovaya':'img_102_master','master':'img_103_uvedomlenie','uvedomlenie':'img_103_kupyury','kupyury':'img_103_kalendar','kalendar':'img_103_kabinet','kabinet':'img_104_trassa','trassa':'img_104_povorotnik','povorotnik':'img_104_patrul','patrul':'img_104_gorod'}
FIXN=['100','101','102','103','104','105','106']
ALIAS={'100':{'turisty':'img_100_ulica','gruzovik':REAL['gruzovik']},'101':{'noutbuk':REAL['kabinet'],'ochered':REAL['ochered'],'sms':REAL['sms']},
 '102':{k:REAL[k] for k in ['perevod','uzhin','nalogovaya','master']},'103':{k:REAL[k] for k in ['uvedomlenie','kupyury','kalendar','kabinet']},
 '104':{'trassa':REAL['trassa'],'povorotnik':REAL['povorotnik'],'patrul':REAL['patrul'],'gorod':'img_100_parkovka'},
 '105':{'plesen':'img_99_plesen','truba':REAL['master'],'kotel':'img_105_stiralka','stiralka':'img_106_notarius','lampochka':'img_105_stiralka'},'112':{'klyuchi':'img_106_klyuchi','bumagi':'img_103_kupyury','kupyury':'img_103_kalendar','fasad':'img_97_fasad'},'110':{'patrul':'img_104_gorod','papka':'img_97_dokumenty','ulica':'img_100_ulica','ofis':'img_102_master'},'111':{'trassa':'img_104_povorotnik','mashina':'img_104_patrul','patrul':'img_104_gorod','noutbuk':'img_104_trassa'},'116':{'noutbuk':'img_104_trassa','telefon':'img_102_uzhin','terrasa':'img_100_terrasa','more':'img_99_naberezhnaya'},'115':{'okno':'img_97_okno','papka':'img_97_dokumenty','kupyury':'img_103_kalendar','ofis':'img_106_klyuchi'},'114':{'fasad':'img_97_fasad','kupyury':'img_103_kalendar','papka':'img_97_dokumenty','ofis':'img_102_master'},'113':{'kalendar':'img_103_kabinet','noutbuk':'img_104_trassa','nalogovaya':'img_102_nalogovaya','bumagi':'img_103_kupyury'},'109':{'papka':'img_97_dokumenty','bumagi':'img_103_kupyury','kalendar':'img_103_kabinet','ofis':'img_102_master'},'108':{'telefon':'img_104_trassa','dokumenty':'img_97_dokumenty','perevod':'img_106_klyuchi','kalendar':'img_103_kabinet'},'107':{'ochered':'img_101_sms','kalendar':'img_103_kabinet','papka':'img_97_dokumenty','bumagi':'img_103_kupyury','zdanie':'img_102_master'},'106':{'perevod':REAL['perevod'],'papka':REAL['uvedomlenie'],'bank':REAL['kupyury'],'notarius':'img_106_klyuchi','klyuchi':'img_97_dokumenty'}}.get(n,{})
SRC={k:(f'/home/claude/b98/img/{k}.png' if n=='98' else f"{D}/{ALIAS.get(k,f'img_{n}_{k}')}.png") for k in keys}; pl=os.path.basename(c['sait']['img'])[:-4]
need=[SRC[k] for k in keys]+[(f'/home/claude/p4/cover_{n}.png' if os.path.exists(f'/home/claude/p4/cover_{n}.png') else f'{D}/cover_{n}.png')]
miss=[x for x in need if not os.path.exists(x)]
if miss: print('нет файлов',miss); sys.exit(2)
os.makedirs(f'{v}/img3',exist_ok=True)
for k in keys: shutil.copy(SRC[k],f'{v}/img3/{k}.png'); c['images'][k]=f'{v}/img3/{k}.png'
pp=f'/home/claude/p4/plashki/plashka_new_{pl}.png'
if os.path.exists(pp): shutil.copy(pp,f'{v}/img3/plashka.png'); c['sait']['img2']=f'{v}/img3/plashka.png'
else: c['sait']['dur']=0.0; c['sait']['t']=-10
Image.open(need[-1]).convert('RGB').resize((1080,1920),Image.LANCZOS).save(f'{v}/oblozhka.jpg',quality=93)
import numpy as np
if c['sait']['dur']>0:
    a=subprocess.run(['ffmpeg','-v','error','-i',c['audio'],'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    x=np.frombuffer(a,np.int16).astype(float)/32768; fr=160
    db=np.array([20*np.log10(np.sqrt((x[i:i+fr]**2).mean())+1e-9) for i in range(0,len(x)-fr,fr)])
    t0=c['sait']['t']; best=None
    for i in range(int((t0-1.0)*100),int((t0+0.4)*100)):
        if i<0 or i+15>len(db): continue
        m=db[i:i+15].max()
        if best is None or m<best[0]: best=(m,i)
    c['sait']['t']=round(best[1]/100+0.08,2); print('плашка в паузе',t0,'->',c['sait']['t'],round(best[0],1))
c['out']=f'{v}/out.mp4'; c['oblozhka']=f'{v}/oblozhka.jpg'; json.dump(c,open(f'{v}/cfg3.json','w'),ensure_ascii=False)
subprocess.run(['python3','compose4.py',f'{v}/cfg3.json'],check=True)
import re as _re
def _lufs(f,a,b):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-ss',str(a),'-to',str(b),'-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    m=_re.findall(r'I:\s+(-?[\d.]+) LUFS',r); return float(m[-1]) if m else -16.0
gb=_lufs(f'{v}/out.mp4',c['body_start'],c['end_start']); ge=_lufs(f'{v}/out.mp4',c['end_start'],c['total']-0.3)
eg=min(4.0,max(0.0,gb-ge-0.5)); print('концовка +',round(eg,1),'дБ')
ts=max(0,c['sait']['t']-0.18) if c['sait']['dur']>0 else 0
wh=f"[1:a]adelay={int(ts*1000)}:all=1,aresample=48000[w];" if c['sait']['dur']>0 else ""
mix=f"[0:a]volume={10**(eg/20):.3f}:enable='gte(t,{c['end_start']})'[v0];"+wh+("[v0][w]amix=inputs=2:duration=first:normalize=0[a]" if wh else "[v0]anull[a]")
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{v}/out.mp4','-i','/home/claude/p4/vzhih.wav','-filter_complex',mix,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k',f'{v}/out_w.mp4'],check=True)
os.replace(f'{v}/out_w.mp4',f'{v}/out.mp4')
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{v}/out.mp4','-c','copy','-movflags','+faststart',f'{v}/final.mp4'],check=True)
print('готово',n)

# dobavit_plashku.py — новая плашка из фото Muse (без текста, 4:3), обычная и крупная, в том же виде, что все остальные (28.12.2026)
# python3 dobavit_plashku.py <imya> <foto.jpg> L|R "<крупно?>" "<вторая строка>" krug|tema "<темы>"
# Пишет: png/<имя>.png, montazh97/p4/plashki/plashka_new_<имя>.png, hf/plashki_muse/<имя>.png (если папка есть), montazh97/p4/plashki_ves/<имя>.jpg, строку в spisok.json
# Дальше руками: имя в KRUG и слова концовки в TX (vybor.py и montazh97/p4/plashki_vybor.py), "plashki" в reklama/uslugi.json
import json,os,sys
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent; imya,f,side,q,v,gde,temy=sys.argv[1:8]
sp=json.loads((D/'spisok.json').read_text()); sp=[x for x in sp if x['imya']!=imya]+[dict(imya=imya,krupno=q,vtoraya=v,gde=gde,temy=temy)]
(D/'spisok.json').write_text(json.dumps(sp,ensure_ascii=False,indent=1)+'\n')
src=(D/'novaya_plashka.py').read_text().replace("/home/claude/montazh/scripts/plashki_muse/",str(D)+'/')
os.makedirs('/tmp/npl',exist_ok=True); os.makedirs('/tmp/npv',exist_ok=True)
G={}; exec(src.split('\nns=[')[0],G)                       # make() и всё, что ей нужно
exec('def big('+src.split('\ndef big(')[1].split('\nSIDE=')[0],G)   # big()
im=Image.open(f).convert('RGB')
def foto(n):
    w,h=im.size; t=430/368; k=int(h*t); x=(w-k)//2 if w>k else 0
    c=im.crop((x,0,x+k,h)) if w>k else im.crop((0,(h-int(w/t))//2,w,(h+int(w/t))//2))
    return c.resize((430,368),Image.LANCZOS),side,None
G['foto']=foto; G['make'](imya)
G['foto']=lambda n:(im,side,None); G['NEW']=[]; G['big'](imya)
m=Image.open(f'/tmp/npl/{imya}.png'); M=D.parent/'montazh97/p4'
m.save(D/f'png/{imya}.png'); m.save(M/f'plashki/plashka_new_{imya}.png')
h=D.parent.parent/'hf/plashki_muse'
if h.is_dir(): m.save(h/f'{imya}.png')
b=Image.open(f'/tmp/npv/{imya}.png').convert('RGBA'); o=Image.new('RGB',b.size,(8,8,8)); o.paste(b,(0,0),b); o.save(M/f'plashki_ves/{imya}.jpg',quality=92)
print('готово',imya,m.size,b.size)

import sys,json
from pywhispercpp.model import Model
m=Model("/mnt/user-data/uploads/Монтаж!/Общее/ggml-small-q8_0.bin",n_threads=2,language='ru',print_progress=False,print_realtime=False,**(dict(token_timestamps=True,max_len=1,split_on_word=True) if len(sys.argv)>2 else {}))
R=[(round(s.t0/100,2),round(s.t1/100,2),s.text.strip()) for s in m.transcribe(sys.argv[1]) if s.text.strip()]
json.dump(R,open(sys.argv[1][:-4]+'.json','w'),ensure_ascii=False)
for r in R: print(*r)

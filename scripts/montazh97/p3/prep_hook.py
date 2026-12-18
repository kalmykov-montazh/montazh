# python3 prep_hook.py N hook_a hook_b "<файл концовки>" — готовит vN: hook.mp4/wav из записи хуков 18.12, end из банка, слова
import sys,os,subprocess,json
sys.path.insert(0,'/home/claude/p2'); import rezy, numpy as np
n,a,b,E=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
v=f'/home/claude/p3/v{n}'; os.makedirs(v,exist_ok=True); S=os.environ.get('SRC','/home/claude/h18/src.mp4')
def run(*x): subprocess.run(list(x),check=True)
run('ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',S,'-vn','-ac','2','-ar','48000','-c:a','aac','-b:a','192k',f'{v}/hook.mp4')
run('ffmpeg','-v','error','-y','-i',f'{v}/hook.mp4','-ac','1','-ar','16000',f'{v}/hook.wav')
run('ffmpeg','-v','error','-y','-i',E,'-vn','-ac','2','-ar','48000','-c:a','aac','-b:a','192k',f'{v}/end.mp4')
run('ffmpeg','-v','error','-y','-i',f'{v}/end.mp4','-ac','1','-ar','16000',f'{v}/end.wav')
for k in ('hook','end'):
    subprocess.run([rezy.W_CLI,'-m',rezy.MODEL,'-f',f'{v}/{k}.wav','-l','ru','-t','2','-ml','1','-sow','-oj','-of',f'{v}/{k}_wc','-bs','1','-bo','1'],capture_output=True)
    print(k,' '.join(x['text'].strip() for x in json.load(open(f'{v}/{k}_wc.json'))['transcription']))
_,db=rezy.load(f'{v}/hook.wav'); sp=np.where(np.convolve(db>-40,np.ones(10),'same')>=6)[0]; print('речь в хуке с',sp[0]/100,'до',sp[-1]/100)

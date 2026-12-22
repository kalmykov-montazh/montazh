# end_vid.py raw.mp4 начало длина out.mkv — картинка концовки: Евгений говорит призыв в камеру, лицо не убираем (22.12.2026 23:45). Обработка кадра та же, что в fromraw.py. CC=1 — убрать красноту
import sys,subprocess,os
src,a,L,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
tm='zscale=t=linear:npl=250,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=2,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.06:saturation=1.15,'
trc=subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=color_transfer','-of','csv=p=0',src]).decode().strip().strip(',').strip()
_cc='selectivecolor=reds=0.16 -0.06 -0.06 0:yellows=0.04 0 -0.06 0,colorbalance=rm=-0.03:bm=0.03,eq=saturation=0.92:gamma=1.06,' if os.environ.get('CC') else ''
tm=tm+_cc if trc in('arib-std-b67','smpte2084') else _cc
subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a:.3f}','-t',f'{L:.3f}','-i',src,'-an','-vf',f'setpts=(PTS-STARTPTS)/1.2,fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,{tm}format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14',out],check=True)

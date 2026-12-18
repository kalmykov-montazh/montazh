cd /home/claude/p3
for n in "$@"; do ./final.sh v$n; python3 - $n <<'P'
import sys,os,shutil,glob
n=sys.argv[1]; d=f'/mnt/user-data/outputs/p2/{n}'
mp=glob.glob(d+'/!!! *.mp4')[0]
shutil.copy(f'v{n}/final.mp4',mp); shutil.copy(f'v{n}/oblozhka.jpg',d+'/обложка.jpg'); print('packed',mp)
P
done
echo done "$@" >> fin_done

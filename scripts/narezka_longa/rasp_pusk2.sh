# rasp_pusk2.sh <архив в raspoz2> <папка результата> [id…] — только готовый звук (f_<id>.opus), 6 роботов; в конце один архив <папка>.tgz
cd /home/claude; T=$1; O=$2; shift 2; B=$(base64 -w0 nz/rasp_robot.py); IDS=($@); [ ${#IDS[@]} = 0 ] && IDS=($(ls kl | grep -v py)); N=6; [ ${#IDS[@]} -lt 6 ] && N=${#IDS[@]}; R=()
for ((k=0;k<N;k++)); do F=""; for ((i=k;i<${#IDS[@]};i+=N)); do F="$F f_${IDS[$i]}.opus"; done
cat > /tmp/r2_$k.sh <<E
D="montazh:Брокер/работа/Нарезки новый формат 18.12/raspoz2"; rclone copyto "\$D/$T" s.tar; tar xf s.tar; pip -q install faster-whisper imageio-ffmpeg "onnx-asr[cpu,hub]" 2>&1 | tail -1
echo $B | base64 -d > q.py
python3 q.py $F 2>&1 | grep "opus\|Error" ; tar czf - res | base64 -w0 > r.b64; echo; echo "ARH:\$(cat r.b64)"
E
gh api -X POST repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches -f ref=main -f "inputs[code]=$(base64 -w0 /tmp/r2_$k.sh)"; sleep 1; done; sleep 12
RUNS=$(gh api "repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/runs?per_page=$N" --jq '.workflow_runs[].id'); mkdir -p $O; echo $RUNS
for r in $RUNS; do for t in $(seq 80); do s=$(gh api repos/kalmykov-montazh/montazh/actions/runs/$r --jq .status); [ "$s" = completed ] && break; sleep 8; done
J=$(gh api repos/kalmykov-montazh/montazh/actions/runs/$r/jobs --jq '.jobs[0].id'); gh api "repos/kalmykov-montazh/montazh/check-runs/$J/annotations?per_page=100" > /tmp/an.json; python3 - $O <<'P'
import json,base64,io,tarfile,sys,re
A=[a for a in json.load(open('/tmp/an.json')) if re.match(r'\[\d+\]',a.get('title') or '')]; A.sort(key=lambda a:int(a['title'][1:-1])); t=''.join(a['message'] for a in A)
i=t.find('ARH:'); print(t[:i][:300]); b=re.sub(r'\s','',t[i+4:]); z=tarfile.open(fileobj=io.BytesIO(base64.b64decode(b+'='*(-len(b)%4))))
for m in z.getmembers():
    if m.isfile(): open(sys.argv[1]+'/'+m.name.split('/')[-1],'wb').write(z.extractfile(m).read())
P
done; ls $O | wc -l

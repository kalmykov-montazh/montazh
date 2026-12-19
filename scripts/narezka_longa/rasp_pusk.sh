# запуск распознавания на роботах: архив syr.tar (f_<id>.opus — готовый, r_<id>.opus — сырой) на Диске в raspoz2
cd /home/claude; B=$(base64 -w0 nz/rasp_robot.py); IDS=($(ls kl | grep -v py))
for k in 0 1 2 3 4 5 6 7 8; do F=""; for ((i=k;i<${#IDS[@]};i+=9)); do F="$F f_${IDS[$i]}.opus r_${IDS[$i]}.opus"; done
cat > /tmp/r1_$k.sh <<E
D="montazh:Брокер/работа/Нарезки новый формат 18.12/raspoz2"; rclone copyto "\$D/syr.tar" s.tar; tar xf s.tar; pip -q install faster-whisper imageio-ffmpeg "onnx-asr[cpu,hub]" 2>&1 | tail -1
echo $B | base64 -d > q.py
python3 q.py $F 2>&1 | grep -v "Warn\|Fetch" | tail -30; rclone copy res "\$D/res"
E
gh api -X POST repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches -f ref=main -f "inputs[code]=$(base64 -w0 /tmp/r1_$k.sh)"; sleep 1; done

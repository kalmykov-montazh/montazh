#!/bin/bash
# final.sh v97 — обложка первыми 4 кадрами, сжатие под 25 МБ
d=$1; T=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $d/out.mp4)
BR=$(python3 -c "print(min(2900,int(22.5*8192/$T-170)))")
ffmpeg -v error -y -i $d/out.mp4 -loop 1 -framerate 30 -t 0.1334 -i $d/oblozhka.jpg -filter_complex "[1:v]scale=1080:1920,format=yuv420p,setsar=1[c];[0:v]trim=start_frame=4,setpts=PTS-STARTPTS,setsar=1[b];[c][b]concat=n=2:v=1:a=0[v]" -map "[v]" -map 0:a -c:v libx264 -preset medium -b:v ${BR}k -maxrate $((BR*12/10))k -bufsize 6000k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -t $T $d/final.mp4
ls -la $d/final.mp4; grep -c -a -E "AI_Generated|SEFH|SEFT|c2pa|jumb" $d/final.mp4 $d/oblozhka.jpg || true

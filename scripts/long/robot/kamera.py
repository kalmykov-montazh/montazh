# готовит 7 заданий роботу: правка цвета камеры кусками по 100 с (фон чистый, без размытия, 26.12.2026)
T = open('/home/claude/rob/obsh.sh').read()
for j in range(7):
    open(f'/home/claude/rob/o{j}.sh', 'w').write(T + f'''
sudo apt-get install -y -qq libgl1 libegl1 libgles2 >/dev/null 2>&1
pip install -q --break-system-packages opencv-python-headless numpy 2>&1 | tail -1
rclone copyto "$P/Камера $N" c0.mp4
ffmpeg -v error -y -ss {j*300} -i c0.mp4 -t 300 -vf "fps=30,crop=1388:778:290:110" -an -c:v libx264 -preset veryfast -crf 14 c.mp4
sed "s#/home/claude/montazh#$GITHUB_WORKSPACE#;s#-preset veryfast -crf 12#-preset medium -crf 17 -g 60#" scripts/long/otd.py > otd.py
for i in 0 1 2; do python3 otd.py $((i*100)) $((i*100+100)) pics/t$(printf %02d $(({j*3}+i))).mp4 c.mp4 2>&1 | tail -1 & done; wait
snd tmp-ves-o{j}
''')

import base64,subprocess
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
c=f'''set +e; mkdir -p w; echo {b('w/okm.png')}|base64 -d>w/okm.png; echo {b('w/okr.png')}|base64 -d>w/okr.png; echo {b('w/okno.sh')}|base64 -d>w/okno.sh
sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null
rclone copyto "montazh:Брокер/Архив Google Фото/2026/01/20260103_182655_1.mp4" a.mp4; SS="" bash w/okno.sh a.mp4 b.mp4; ls -la; rclone copyto b.mp4 "montazh:Брокер/работа/Перемонтаж исходники/uezzh1.mp4" && rclone lsl "montazh:Брокер/работа/Перемонтаж исходники/uezzh1.mp4"'''
print(len(c),subprocess.run(['gh','api','-X','POST','repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches','-f','ref=main','-f','inputs[code]='+base64.b64encode(c.encode()).decode()],capture_output=True,text=True).stderr or 'ушло')

. scripts/bez_apt.sh >/dev/null 2>&1; cd $GITHUB_WORKSPACE
P="montazh:Брокер/Сырые/Лонги/Про сайт"; N="2026-12-25 03-53-44.mp4"
snd(){ set +x; tar cf /tmp/p.tar -C pics .; export KEY="$(jq -r .inputs.key "$GITHUB_EVENT_PATH")"; mkdir -p /tmp/o; openssl enc -aes-256-cbc -pbkdf2 -salt -in /tmp/p.tar -pass env:KEY | split -b 90M - /tmp/o/p.; H="$(git config --get http.https://github.com/.extraheader)"; ls -la pics; rm -rf pics/*; cd /tmp/o; git init -q; git checkout -q -b "$1"; git config user.name bot; git config user.email bot@x; git add -A; git commit -qm "$1"; git -c http.https://github.com/.extraheader="$H" push -qf "https://github.com/$GITHUB_REPOSITORY" "$1" && echo отправлено $1; cd $GITHUB_WORKSPACE; }
rclone copyto "$P/$N" a.mp4
ffmpeg -v error -y -i a.mp4 -map 0:v:0 -an -c:v libx264 -preset medium -crf 18 -g 120 pics/ekran.mp4 &
ffmpeg -v error -y -i a.mp4 -map 0:a:0 -ac 1 -ar 48000 -c:a flac pics/syr2.flac; wait
snd tmp-ves-ekran

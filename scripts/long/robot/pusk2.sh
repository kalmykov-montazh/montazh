# pusk2.sh <скрипт> <ветка> <папка>: запустить робота, дождаться ветки, забрать и расшифровать
cd /home/claude/montazh; B=$2
gh api -X POST repos/kalmykov-montazh/montazh/actions/workflows/ves-bash.yml/dispatches -f ref=main -f "inputs[code]=$(base64 -w0 "$1")" -f "inputs[key]=$(cat /tmp/k)"
while ! git ls-remote https://github.com/kalmykov-montazh/montazh "refs/heads/$B" | grep -q .; do sleep 15; done
D=$(mktemp -d); git clone -q --depth 1 -b "$B" https://github.com/kalmykov-montazh/montazh "$D/r"; mkdir -p "$3"; cd "$D/r"
cat p.* | KEY=$(cat /tmp/k) openssl enc -d -aes-256-cbc -pbkdf2 -pass env:KEY | tar x -C "$3" && echo "ПОЛУЧЕНО $B"

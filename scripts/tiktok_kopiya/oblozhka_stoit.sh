# oblozhka_stoit.sh <id поста> sobrat | postavit <ссылка> <мс> — см. шапку oblozhka_stoit.py
cd "$(dirname "$0")"; F=/tmp/os_$1.sh; O=/tmp/os_$1_$2; rm -rf $O
{ echo '. $GITHUB_WORKSPACE/scripts/bez_apt.sh >/dev/null 2>&1; set +e; cd $GITHUB_WORKSPACE; pip install -q --break-system-packages opencv-python-headless numpy >/dev/null 2>&1'; echo "cat > z0.py <<'ZZZ'"; cat ../obl_ocheredi/zam_fajl.py; echo ZZZ; echo "cat > p.py <<'ZZZ'"; sed "s#^A='@A@'#A='$*'#" oblozhka_stoit.py; echo ZZZ; echo 'python3 p.py 2>&1 | tee pics/itog.txt'; } > $F
bash ../obl_ocheredi/ves2.sh $F $O 580; cat $O/pics/itog.txt

# zam_tt.sh 347 348 … — пометки и копия для постов TikTok, уже стоящих в Blotato
cd "$(dirname "$0")"; F=/tmp/zamtt_$1.sh
{ echo '. $GITHUB_WORKSPACE/scripts/bez_apt.sh >/dev/null 2>&1; set +e; cd $GITHUB_WORKSPACE; pip install -q --break-system-packages opencv-python-headless numpy >/dev/null 2>&1'; echo "cat > z0.py <<'ZZZ'"; sed "s/@N@/$*/" ../obl_ocheredi/zam_fajl.py; echo ZZZ; echo "cat > p.py <<'ZZZ'"; cat zam_tt.py; echo ZZZ; echo 'python3 p.py | tee pics/itog.txt'; } > $F
bash ../obl_ocheredi/ves2.sh $F /tmp/zamtt_$1 1500; cat /tmp/zamtt_$1/pics/itog.txt

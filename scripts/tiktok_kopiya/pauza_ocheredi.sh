# pauza_ocheredi.sh — см. шапку pauza_ocheredi.py. Лист кадров каждого ролика — /tmp/pauza/pics
cd "$(dirname "$0")"; F=/tmp/pauza.sh; rm -rf /tmp/pauza
{ echo '. $GITHUB_WORKSPACE/scripts/bez_apt.sh >/dev/null 2>&1; set +e; cd $GITHUB_WORKSPACE; pip install -q --break-system-packages opencv-python-headless numpy >/dev/null 2>&1'; echo "cat > z0.py <<'ZZZ'"; cat ../obl_ocheredi/zam_fajl.py; echo ZZZ; echo "cat > p.py <<'ZZZ'"; cat pauza_ocheredi.py; echo ZZZ; echo 'python3 p.py 2>&1 | tee pics/itog.txt'; } > $F
bash ../obl_ocheredi/ves2.sh $F /tmp/pauza 5000; cat /tmp/pauza/pics/itog.txt

# сборка роликов N… на роботе GitHub: набор — «Брокер/работа/Перемонтаж исходники/набор», итог — «Брокер/работа/Перемонтаж готовые/N»
set +e; R=$PWD; B="montazh:Брокер"; U="/mnt/user-data/uploads/Монтаж!"; H=/home/claude; NN="__N__"
sudo mkdir -p $H "$U/Общее" "$U/Брокер" /mnt/user-data/uploads/Downloads; sudo chown -R $USER $H /mnt/user-data; cd $H
rclone copy "$B/работа/Перемонтаж исходники/набор" nb; tar xzf nb/kod.tgz; cat nb/kart.tar.* | tar xf -; for x in nb/dop*.tar; do tar xf $x; done; rm -rf nb; mkdir -p w muse; ln -s $R repo; S=$R/scripts/montazh97; cp $S/p3/{kartochki,compose4,stage1,stage2,fin5,fromraw,end_vid,shumodav}.py p3/; mkdir -p bank/skr; cp $S/bank_skr/*.png bank/skr/; cp -r $S/p4/plashki_vybor.py $S/p4/plashki $S/p4/plashki_ves p4/; cp $S/peremontazh/{spec.json,job.py,all.py,mk.sh,sostav.py,slova_syrye.py} .;  # 22.12.2026: описания и скрипты всегда свежие из GitHub, kod.tgz пересобирать не нужно
 mkdir -p repo/hf/luts; cp -n luts/warm.cube repo/hf/luts/; sudo mkdir -p /usr/share/fonts/opentype/inter; sudo cp fonts/Inter*.otf /usr/share/fonts/opentype/inter/; ls repo/hf/luts
for k in 1 2 3; do sudo apt-get -o Acquire::http::Timeout=20 update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null 2>&1 && break; sleep 10; done; hash -r; ffmpeg -version | head -1; ffmpeg -version | head -1 | grep -q "version 6" || { echo "НЕ ТОТ FFMPEG"; exit 1; }  # 8-я версия иначе сводит HDR: лицо краснее и блестит
pip install -q --break-system-packages "numpy<3" opencv-python-headless pillow 2>&1 | tail -1
rclone copyto "montazh:Общее/ggml-small-q8_0.bin" "$U/Общее/ggml-small-q8_0.bin"
git clone -q --depth 1 https://github.com/ggml-org/whisper.cpp wcpp; cmake -S wcpp -B wcpp/build -DCMAKE_BUILD_TYPE=Release -DWHISPER_BUILD_TESTS=OFF >/dev/null 2>&1; cmake --build wcpp/build -j4 --target whisper-cli 2>&1 | tail -1
rclone copy "$B/Хуки/Концовки" "$U/Брокер/Хуки/Концовки"
for n in $NN; do
  rclone copy "$B/Хуки" "$U/Брокер/Хуки" --max-depth 1 --include "ХУК $n *.mp4"
  python3 - $n <<'P' | while read -r f; do mkdir -p "$(dirname "$U/Брокер/$f")"; rclone copyto "$B/$f" "$U/Брокер/$f"; done
import json,sys,os
s=json.load(open('/home/claude/spec.json'))[sys.argv[1]]
for r in {q['raw'] for q in (s.get('parts') or [s])}: print(os.path.normpath('Архив Google Фото/'+r+'.mp4'))
P
  mkdir -p "$U/Брокер/Архив Google Фото"; date; python3 all.py $n 2>&1 | tail -25; [ -f p3/v$n/gotovo.txt ] || { tail -30 p3/v$n/log.txt; continue; }
  python3 sostav.py $n | tee -a p3/v$n/log.txt; if [ ${PIPESTATUS[0]} -ne 0 ]; then tail -1 p3/v$n/log.txt > p3/v$n/НЕ_СДАВАТЬ.txt; rclone copy p3/v$n "$B/работа/Перемонтаж готовые/$n не прошёл" --include "{final.mp4,list.jpg,log.txt,НЕ_СДАВАТЬ.txt}"; continue; fi  # 22.12.2026: чего-то из формата нет — в готовые не кладём
  python3 tomuse.py p3/v$n/muse.mp3 $n | tee p3/v$n/muse.txt
  rclone copy p3/v$n "$B/работа/Перемонтаж готовые/$n" --include "{final.mp4,list.jpg,muse.mp3,muse.txt,log.txt,times.json,words_final.json,gotovo.txt}"
  (cd p3/v$n; tar czf ../$n.tgz list.jpg muse.mp3 muse.txt log.txt times.json words_final.json); rclone copyto p3/$n.tgz "$B/работа/Перемонтаж готовые/$n.tgz"
  rm -rf p3/o$n* "$U/Брокер/Архив Google Фото" "$U/Брокер/Готовые" "$U/Брокер/Опубликованные"
done; date

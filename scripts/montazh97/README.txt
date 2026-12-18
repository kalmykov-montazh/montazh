МОНТАЖ СКЛЕЕК — ФОРМАТ 97 (рабочий набор, 18.12.2026)
Правила формата — в проекте Claude «Монтаж склеек — утверждённый формат 97 (17.12.2026, главнее)».
Сырые видео и готовые ролики сюда не входят.

ЧТО ВНУТРИ
p2/      — общие помощники: rezy.py (громкость по кадрам 10 мс, распознавание кусков, поиск тихих мест), subs_mix.py, wcchunk.py и старые скрипты формата 2
p3/      — рабочий конвейер: fromraw.py, assemble.sh, stage1.py, wcchunk.py, stage2.py, compose3.py, fin3.py, final.sh
p4/      — плашка №12 (в in.json поле sait_img «plashki/<тема>.png» — только имя темы, fin3 берёт p4/plashki/plashka_new_<тема>.png)
          плашка №12: plashka12.py, шаблон p12_crop.png, готовые плашки plashki/plashka_new_*.png, звук вжиха vzhih.wav (№2, пик −12 dBFS)
tools/   — yunet.onnx (поиск лица, OpenCV FaceDetectorYN)
fonts/   — Montserrat 800/900, Oswald 700, Unbounded 800, Playfair 800, Inter Display ExtraBold/Medium
luts/    — warm.cube (тёплый тон тела)
primer_v97/ — полный пример: in.json, cfg3.json, times.json, segs.json ролика 97

ШУМОДАВ (с 18.12.2026, обязательно): p3/shumodav.py (DeepFilterNet 0.5.6, программа сама качается с github.com/Rikorose/DeepFilterNet и сверяется по SHA-256).
fromraw.py сам чистит всю сырую запись до резов; рядом с oN.mp4 пишется oN.mp4.df (1 — чистил). В in.json ставить "df": 1 — тогда stage1 не добавляет старый afftdn. Предел подавления — переменная DF_LIMIT (12, шумно или двое в кадре — 6).

ЧТО УСТАНОВИТЬ (Linux, Python 3.11+)
apt: ffmpeg (с zscale/libzimg, нужен для HDR→SDR), fonts-inter (или взять из fonts/)
pip: numpy opencv-python pillow
Распознавание речи: whisper.cpp (https://github.com/ggerganov/whisper.cpp), собрать: cmake -B build && cmake --build build -j → build/bin/whisper-cli
Модель: ggml-small-q8_0.bin — лежит на Диске «Монтаж!\Общее\ggml-small-q8_0.bin» (или скачать с huggingface.co/ggerganov/whisper.cpp)
Пути в скриптах жёстко прописаны под машину Claude — поправить:
  p2/rezy.py: W_CLI, MODEL
  p3/compose3.py: FONT8, FONT9; p3/subs_mix.py: F (папка шрифтов); p4/plashka12.py: F1, F2
  p3/stage1.py: путь к warm.cube; p3/compose3.py: путь к yunet.onnx; fin3.py: пути к p4 и Downloads (картинки и обложки)
  Скрипты ждут папки /home/claude/p2, p3, p4, tools — проще положить так же.

ПОРЯДОК ЗАПУСКА ОДНОЙ СКЛЕЙКИ N
1. Папка p3/vN: hook.mp4 + hook.wav (хук голосом), end.mp4 + end.wav (концовка из «Брокер\Хуки\Концовки»), in.json (как primer_v97/in.json: hook_text, texts, hook_title, hook_sub, key, images, hook_imgs, broll, sait, end, sait_img). Если hook_seg/end_seg нет — нужны hook_wc.json/end_wc.json (whisper-cli -ml 1 -oj).
2. Тело из сырой записи: python3 fromraw.py "<сырой.mp4>" '[[начало,конец],[начало,конец,1]]' oN.mp4
   (резы по паузам, паузы >0,45 с в тишине сжимаются, 1.2x, HLG→SDR; третий элемент 1 = конец точно)
3. ./assemble.sh N — звук хук/тело/концовка к −16 LUFS, слова по кускам (wcchunk), кадры (stage2)
4. Картинки: Downloads/img_N_<ключ>.png (из ChatGPT, по одной), обложка Downloads/cover_N.png
5. python3 fin3.py N — плашка в паузу, монтаж compose3.py (карточки не на лице, плашка №12, субтитры, концовка), вжих, громкость концовки, обложка в начало → vN/final.mp4
6. Проверка (обязательно, раздел 10 правил): тишина в начале ≤0,3 с (мерить громкостью), конец тела целой фразой, стыки, паузы ≤0,6 с, громкость частей, лист кадров каждой вставки, потом звук в Muse.

ЗАПРОС К CHATGPT ДЛЯ ОБЛОЖКИ (проект «Обложки для Youtube с моим фото», чат «План обложек»; меняются только фон и три строки)
Новая обложка по нашему утверждённому стандарту Shorts, точно как Energosertifikat-Shorts-v2: вертикально 1080×1920, я по пояс в нижней половине, летняя одежда (каждый раз другая), похожесть на мои фото из источников проекта максимальная. Фон: <фон под тему>. Все три строки над головой на разноцветных мазках с декоративными штрихами: «<СТРОКА 1>», «<СТРОКА 2>», «<СТРОКА 3>». Надписи не заходят на лицо. Русский текст строго без ошибок, больше никакого текста.

НА GITHUB: репозиторий kalmykov-montazh/montazh, папка scripts/montazh97 (шрифты Montserrat/Oswald/Unbounded/Playfair — в папке fonts/ репозитория, Inter — пакет fonts-inter).

ДОБАВЛЕНО 18.12.2026 05:40 (склейки 108–116):
- p3/prep_hook.py N a b "<концовка>" — вырезает хук из записи хуков, концовку, распознаёт, показывает где речь.
- p3/pauza.py file.wav t1 t2 … — ищет самое тихое место около точки (резать только там).
- p3/proverka97.py N — автопроверка раздела 10 (громкость частей, тишина в начале, паузы, ошибки, текст у нижнего края, лист кадров).
- compose3.py: субтитры не ниже 1850 px (раньше вторая строка уходила за кадр при низком лице).
- Вырез внутри фразы сначала проверять на wav исходника распознаванием (aselect), потом собирать.
- primer_v1NN — in.json и диапазоны 108–116.
- 18.12 06:40: p3/kraya.py — тишина в начале/конце каждого куска (fromraw не сжимает тишину в начале куска); fromraw — затухание 35 мс на стыках.

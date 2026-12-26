# Объявление аренды — комплект из мелких фото партнёра (образец BA090, 26.12.2026)

Папка работы `/home/claude/<код>`: `src/` фото партнёра, дальше по номерам скриптов. Имена, порядок фото и подписи в скриптах — от BA090, под новый объект меняются (`order`, `gam`, `SL`, тексты).

1. `1_chetkost.py` — увеличение в 4 раза нейросетью без torch. Рядом нужен `g.pth`: github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth, плюс `pip install onnx onnxruntime`
2. `2_foto.py` — свет, цвет, лёгкий поворот и кадр, зерно → `out/фото_01…jpg`. Предметы с фото не удаляем
3. `3_slajdy_i_rils.py video` — карусель 1080×1350 и рилс 9:16: комната сверху почти целиком, подпись снизу, в рилсе кадр едет по комнате
4. `4_teksty.py` — тексты всех сетей, karusel.json, задание роботу
5. `5_muzyka_ves-bash.sh` — музыка FreePD, запуск через ves-bash.yml (код в base64), кладёт reel.mp4 и shorts.mp4 на Диск

Telegram: фото положить во временную ветку `tmp-karusel-<код>`, во вкладке web.telegram.org забрать `fetch` с raw.githubusercontent.com и вставить paste. Меню «Schedule Message» открывает только настоящий правый клик. Проверять кнопкой с часами: пост должен быть в «Scheduled for …»

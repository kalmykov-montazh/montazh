# Кладёт novaya.xlsx в Google-таблицу на то же место (id и ссылка не меняются). python3 zagruzit.py файл.xlsx <id таблицы>
import json, subprocess, sys, urllib.request
subprocess.run(["rclone", "about", "montazh:"], capture_output=True)            # обновить ключ
t = json.loads(json.loads(subprocess.run(["rclone", "config", "dump"], capture_output=True, text=True).stdout)["montazh"]["token"])["access_token"]
d = open(sys.argv[1], "rb").read()
r = urllib.request.Request(f"https://www.googleapis.com/upload/drive/v3/files/{sys.argv[2]}?uploadType=media&supportsAllDrives=true", d, method="PATCH",
    headers={"Authorization": "Bearer " + t, "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"})
urllib.request.urlopen(r, timeout=900).read(); print("::notice::таблица обновлена, КБ", len(d) // 1024)

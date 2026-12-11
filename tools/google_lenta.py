# Доступ к Google-таблице «Сводка дня — лента задач» без Claude (эконом-режим 11.12.2026).
# Берёт тот же пропуск Google, что и rclone (секреты RCLONE_TOKEN, RCLONE_CLIENT_ID,
# RCLONE_CLIENT_SECRET, область drive — её принимает и API таблиц).
import base64
import json
import os
import urllib.parse
import urllib.request

LENTA_ID = "1AqD8PVkXN8GahV15swQzuKAHiZMDCJ18vjcfaxoh8dk"


def _token_json():
    raw = "".join((os.environ.get("RCLONE_TOKEN") or "").split())
    if not raw:
        raise RuntimeError("нет секрета RCLONE_TOKEN")
    if not raw.startswith("{"):
        dec = json.loads(base64.b64decode(raw).decode())
        if "token" in dec:
            tok = dec["token"]
            return json.loads(tok) if isinstance(tok, str) else tok
        return dec
    return json.loads(raw)


def access_token():
    t = _token_json()
    data = urllib.parse.urlencode({
        "client_id": os.environ["RCLONE_CLIENT_ID"].strip(),
        "client_secret": os.environ["RCLONE_CLIENT_SECRET"].strip(),
        "refresh_token": t["refresh_token"],
        "grant_type": "refresh_token",
    }).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30) as r:
        return json.load(r)["access_token"]


def _api(method, path, body=None, tok=None):
    tok = tok or access_token()
    url = "https://sheets.googleapis.com/v4/spreadsheets/" + LENTA_ID + path
    req = urllib.request.Request(url, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + tok,
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def read_lenta(tok=None):
    rng = urllib.parse.quote("Лента!A:F")
    return _api("GET", "/values/" + rng, tok=tok).get("values", [])


def append_lenta(row, tok=None):
    rng = urllib.parse.quote("Лента!A:F")
    return _api("POST", "/values/" + rng + ":append?valueInputOption=RAW&insertDataOption=INSERT_ROWS",
                {"values": [row]}, tok=tok)


def mark_rows(row_numbers, value, tok=None):
    data = [{"range": f"Лента!F{n}", "values": [[value]]} for n in row_numbers]
    for i in range(0, len(data), 400):
        _api("POST", "/values:batchUpdate", {"valueInputOption": "RAW", "data": data[i:i + 400]}, tok=tok)

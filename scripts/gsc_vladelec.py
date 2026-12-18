# -*- coding: utf-8 -*-
"""Разово (18.12.2026, «да» Евгения): робот подтверждает права на kalmykovgroup.com файлом на сайте, потому что Search Console
не принимает адреса новых служебных аккаунтов («не найден адрес электронной почты», ошибка Google).
fail  — получить имя файла и положить его в sait/;  podtverdit — дождаться файла на сайте и подтвердить.
Файл sait/google*.html с сайта НЕ удалять: пропадёт файл — пропадёт доступ."""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
SITE = 'https://kalmykovgroup.com/'
SAIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sait')


def api(method, url, body=None):
    r = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else (b'' if method == 'PUT' else None),
                               headers={'Authorization': 'Bearer ' + os.environ['GSC_TOKEN'], 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(r, timeout=60) as f: t = f.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e: print('::error::', method, url, e.code, e.read().decode()[:600].replace('\n', ' ')); raise


B = 'https://www.googleapis.com/siteVerification/v1'
s = {'type': 'SITE', 'identifier': SITE}
imya = api('POST', B + '/token', {'verificationMethod': 'FILE', 'site': s})['token']
assert imya.startswith('google') and imya.endswith('.html') and '/' not in imya, imya
if sys.argv[1] == 'fail':
    open(os.path.join(SAIT, imya), 'w').write('google-site-verification: ' + imya); print('файл', imya)
else:
    for i in range(40):
        try:
            t = urllib.request.urlopen(urllib.request.Request(SITE + imya + '?nc=%d' % time.time(), headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode()
            if imya in t[:200]: break
        except Exception as e: print(i, e)
        time.sleep(15)
    else: sys.exit('файл не появился на сайте')
    api('POST', B + '/webResource?verificationMethod=FILE', {'site': s})
    k = 'https://www.googleapis.com/webmasters/v3/sites/' + urllib.parse.quote(SITE, safe='')
    api('PUT', k); print('::notice::права робота:', api('GET', k))

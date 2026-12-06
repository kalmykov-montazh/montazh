import json, sys, os
sys.path.insert(0, '/tmp/gen'); import data_b as data
os.chdir('/home/claude/montazh')
P, O = [], []
for s in data.S:
    nm = f"{s['n']} {s['name']}"; key = f"Склейка - {nm}"
    parts = []
    for p in s['parts']:
        k, src = data.SRC[p[0]]; d = {"key": k, "src": src, "from": p[1], "to": p[2]}
        if len(p) > 3: d["after"] = p[3]
        parts.append(d)
    P.append({"name": nm, "key": key, "pl": s['pl'], "parts": parts, "upak": s['upak'],
              "dest": f"Брокер/работа/Склейки 0612 тела/{nm}", "fix": s['fix'], "vst": {"ins": []}})
    groups = []
    for i, (at, text, label) in enumerate(s['cards']):
        groups.append({"shift": 40 if i % 2 == 0 else -40, "items": [{"type": "card", "at": at, "text": text, "label": label, "lab": 1,
                       "size": 46 if len(text) <= 16 else 42}]})
    nv = {"top_y": 300, "pic_low": True, "no_sait": True,
          "no_sait_why": "в конце концовка его голосом на сайт (склейки нового вида, 03.12.2026) — два призыва в одном ролике не ставим",
          "keys": s['keys'], "punch": s['punch'], "groups": groups, "cover": {**s['cover'], "s5": "shapka", "color": "#1d5fd1"}}
    json.dump(nv, open(f"novyj/{key}.json", "w"), ensure_ascii=False, indent=1)
    ef, et = data.END[s['end']]
    O.append({"n": s['n'], "name": s['name'], "hook": f"ХУК {s['n']} {s['name']}.mp4", "img": s['img'], "imgs": [],
              "l1": s['l'][0], "l2": s['l'][1], "l3": s['l'][2], "text": s['hook'], "body": f"Брокер/работа/Склейки 0612 тела/{nm}",
              "end": ef, "end_text": et, "end_img": s['end_img'], "upak": s['upak'], "dest": f"Брокер/На проверке/Склейки 77-86/{nm}"})
json.dump(P, open("hf/skleiki/pachka0612b.json", "w"), ensure_ascii=False, indent=1)
json.dump(O, open("hf/skleiki/obertka0612b.json", "w"), ensure_ascii=False, indent=1)
print([x['name'] for x in P])

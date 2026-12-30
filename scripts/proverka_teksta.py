#!/usr/bin/env python3
# Проверка текста перед отдачей (правило Евгения 09.12.2026). Копия кода из файла проекта
# «Проверка текста — скрипт (правило 09.12.2026, главнее, обязательно)». Правите там — правьте и здесь.
# Запуск: python3 proverka_teksta.py файл.txt            — сценарий, пост, новость, комментарий, Telegram
#         python3 proverka_teksta.py файл.txt --statya   — статья или новость для сайта (длинная, с подзаголовками)
# Печатает СТОП-пункты (исправить обязательно) и ВНИМАНИЕ (посмотреть глазами).
import re, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
STATYA = "--statya" in sys.argv
text = open(args[0], encoding="utf-8").read() if args else sys.stdin.read()
if STATYA:
    text = "\n".join(l for l in text.splitlines() if not re.match(r"\s*(#|>|[-*] |\d+\. |\|)", l))
    text = re.sub(r"https?://\S+", "", text)
K = max(1, len(text) // 1500) if STATYA else 1
low = text.lower()
stop, warn = [], []

def cnt(pat, flags=re.I):
    return len(re.findall(pat, text, flags))

n = cnt(r"\s[—–]\s")
if n > K: stop.append(f"тире {n} (можно {K})")
n = len(re.findall(r"(?<!\d):(?!\d\d)", text))  # время 20:30 не считаем (правка 10.12.2026)
if n > K: stop.append(f"двоеточий {n} (можно {K})")
n = text.count("«") + text.count('"')
if n > K: stop.append(f"кавычек {n} (только прямая речь, максимум {K} пар)")
if text.rstrip().endswith("."): stop.append("точка в конце последней строки")

for m in re.finditer(r"\bне\b[^.!?\n]{0,60}?,\s*а\b|,\s*а\s+не\b|\bне на одн", text, re.I):
    stop.append(f"«не X, а Y»: …{m.group(0)}…")

ban = ["смотрите", "честно", "вот где многие", "вся соль", "и вот главное", "и вот тут", "держите",
       "лови лайфхак", "что это значит на практике", "по порядку", "давайте разбер", "важно понимать",
       "важная деталь", "подведём итог", "картин", "говорят,", "в сети пишут", "в сети много пишут",
       "наоборот", "бывает и по-другому", "спасиб", "благодар", "пошёл работать", "съедает", "оживает",
       "прилипает", "выливается", "хитрость в том", "есть и обратная сторона", "одна осторожность",
       "только честно", "пишите как есть", "ловишь себя", "на самом деле"]
for b in ban:
    if re.search(r"(?<![а-яёa-z])" + re.escape(b), low): stop.append(f"штамп/связка «{b}»")

paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
ESLI = r"(?i)(если|якщо|si|if)\b"
esli = sum(1 for p in paras if re.match(ESLI, p))
if esli > 2 * K: stop.append(f"абзацев с «Если» {esli} (можно {2*K})")
run = mx = 0
for p in paras:
    run = run + 1 if re.match(ESLI, p) else 0
    mx = max(mx, run)
if mx >= 2: warn.append("2 абзаца подряд начинаются с «Если» — начать по-разному")

for w in ["здесь", "уже", "даже", "просто", "тоже", "потом", "заранее", "только"]:
    n = cnt(rf"\b{w}\b")
    if n >= 3 * K: stop.append(f"«{w}» {n} раз (можно {3*K-1})")
hedge = sum(cnt(rf"\b{w}\b") for w in ["многие", "почти", "обычно", "часто", "как правило", "в основном", "чаще всего"])
if hedge > 5 * K: stop.append(f"оговорок (многие/почти/обычно…) {hedge}, можно 5")

sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n\s*\n", text) if s.strip()]
for s in sents:
    words = re.findall(r"[\wА-Яа-яЁё]+", s)
    if 0 < len(words) < 5 and not re.search(r"(?i)ссылка|снять до", s):
        warn.append(f"короткая фраза, проверить, не обрывок ли: «{s}»")
first = paras[0] if paras else ""
if first.lower().startswith("снять до") and len(paras) > 1: first = paras[1]
if first.endswith("?"): warn.append("хук — вопрос; можно только полный и естественный, без обрывка")
for m in re.finditer(r"(?m)^[^\n]{0,60}\?\s*(Можно|Тогда|Значит)", text):
    stop.append(f"вопрос-обрывок с ответом: «{m.group(0)}»")

lat = set() if STATYA else set(re.findall(r"\b[A-Za-z]{3,}\b", text)) - {"NIE", "TIE", "AVE", "Bizum", "Booking", "Google", "YouTube"}
if lat: warn.append(f"латиница в тексте: {', '.join(sorted(lat))} — заменить русским, если можно")

print("СТОП (исправить):" if stop else "СТОП: нет")
for s in stop: print("  -", s)
print("ВНИМАНИЕ (глазами):" if warn else "ВНИМАНИЕ: нет")
for w in warn: print("  -", w)
print(f"Итог: абзацев {len(paras)}, с «Если» {esli}, знаков {len(text)}")
sys.exit(1 if stop else 0)

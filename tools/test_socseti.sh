#!/bin/bash
# 01.01.2027: в анкете Awin стоял несуществующий канал YouTube (взяли имя из TikTok). В коде такого быть не должно.
# Наш канал @StartSpainLife, крипто-канал @Vseokrypte. Любой другой адрес YouTube-канала — ошибка.
cd "$(dirname "$0")/.." || exit 1
bad=$(git grep -InoE 'youtube\.com/@[A-Za-z0-9_.-]+' -- . ':!tools/test_socseti.sh' | grep -viE '@(StartSpainLife|Vseokrypte)(/|$)' )
[ -z "$bad" ] && { echo "адреса YouTube верные"; exit 0; }
echo "чужой или несуществующий канал YouTube:"; echo "$bad" | head -20; exit 1

#!/usr/bin/env python3
"""Только глушитель вдохов, без шумодава: python3 scripts/vdohi.py вход.wav выход.wav  Сам код — в scripts/shumodav.py, раздел «ВДОХИ» (23.12.2026)."""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shumodav import vdohi_wav
shutil.copy(sys.argv[1], sys.argv[2]); print(vdohi_wav(sys.argv[2])['mesta'])

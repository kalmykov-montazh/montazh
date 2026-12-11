#!/usr/bin/env python3
"""Скрины живого сайта для окошек в роликах (11.12.2026). python skrin.py zapusk.json out_dir
В zapusk.json: "skrin": [[имя, адрес, css-селектор или "", ширина окна, высота окна]] — мобильный вид, масштаб 2.5"""
import json, sys, os, asyncio
from playwright.async_api import async_playwright
Z = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, url, sel, w, h in Z['skrin']:
            pg = await b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2.5, is_mobile=True, has_touch=True, locale='ru-RU')
            try:
                await pg.goto(url, wait_until='load', timeout=90000)
            except Exception as e: print('::warning::переход', name, e, flush=True)
            await pg.wait_for_timeout(2500)
            for s in ('#cookie-ok', '.cookie button', 'button:has-text("Принять")', 'button:has-text("Понятно")'):
                try: await pg.click(s, timeout=800)
                except Exception: pass
            try:
                if sel: await pg.locator(sel).first.screenshot(path=f'{OUT}/{name}.png', timeout=20000)
                else: await pg.screenshot(path=f'{OUT}/{name}.png')
            except Exception as e: print('::warning::скрин', name, e, flush=True); await pg.screenshot(path=f'{OUT}/{name}.png')
            print('скрин', name, flush=True); await pg.close()
        await b.close()
asyncio.run(main())

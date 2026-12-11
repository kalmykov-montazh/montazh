#!/usr/bin/env python3
"""Подложка мини-карты из тайлов OpenStreetMap (© участники OpenStreetMap). python karta.py имя lat0 lon0 lat1 lon1 zoom out.png"""
import math, sys, io, urllib.request
from PIL import Image
name, la0, lo0, la1, lo1, z, out = sys.argv[1], *map(float, sys.argv[2:6]), int(sys.argv[6]), sys.argv[7]
def tile(lat, lon):
    n = 2 ** z; x = (lon + 180) / 360 * n; r = math.radians(lat); y = (1 - math.asinh(math.tan(r)) / math.pi) / 2 * n; return x, y
x0, y1 = tile(la0, lo0); x1, y0 = tile(la1, lo1)
X0, X1, Y0, Y1 = int(x0), int(x1), int(y0), int(y1)
T = 256; im = Image.new('RGB', ((X1 - X0 + 1) * T, (Y1 - Y0 + 1) * T))
for tx in range(X0, X1 + 1):
    for ty in range(Y0, Y1 + 1):
        u = f'https://tile.openstreetmap.org/{z}/{tx}/{ty}.png'
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'kalmykov-montazh-video-map/1.0 (hola@kalmykovgroup.com)'}), timeout=30).read()
        im.paste(Image.open(io.BytesIO(b)).convert('RGB'), ((tx - X0) * T, (ty - Y0) * T))
im.save(out); open(out + '.txt', 'w').write(f'{z} {X0} {Y0} {T}')
print(name, im.size, 'tiles', (X1 - X0 + 1) * (Y1 - Y0 + 1))

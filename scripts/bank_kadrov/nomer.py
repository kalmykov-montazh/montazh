# Замазать номер машины: python3 nomer.py вход.mp4 выход.mp4 x y w h  [X Y W H]
# первая рамка: номер на первом кадре; вторая (если номер кто-то перекрывает): за каким куском машины следить
import cv2, subprocess, sys
src, out = sys.argv[1:3]; x, y, w, h = map(int, sys.argv[3:7])
c = cv2.VideoCapture(src); W, H, F = int(c.get(3)), int(c.get(4)), c.get(5)
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(F), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-y", out], stdin=subprocess.PIPE)
T = list(map(int, sys.argv[7:11])) or [x - 45, y - 45, w + 90, h + 90]
tx, ty, tw, th = T; dx, dy = x - tx, y - ty; t, low, Q = None, 1, 40
while True:
    ok, f = c.read()
    if not ok: break
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    if t is not None:
        a, b = max(0, tx - Q), max(0, ty - Q)
        r = cv2.matchTemplate(g[b:ty + th + Q, a:tx + tw + Q], t, cv2.TM_CCOEFF_NORMED); _, v, _, l = cv2.minMaxLoc(r); low = min(low, v)
        tx, ty = a + l[0], b + l[1]
    t = g[ty:ty + th, tx:tx + tw].copy(); x, y = tx + dx, ty + dy
    s = f[max(0, y - 4):y + h + 4, max(0, x - 5):x + w + 5]; s[:] = cv2.GaussianBlur(s, (0, 0), 12)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print("сходство не ниже", round(low, 2))

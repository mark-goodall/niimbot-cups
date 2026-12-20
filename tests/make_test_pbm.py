#!/usr/bin/env python3
"""Write an orientation test label as PBM: border, solid square top-left, a big "F",
and 1 mm ruler ticks along the top edge (every 5th tick longer).

usage: make_test_pbm.py OUT.pbm LENGTH_MM [WIDTH_MM]   (landscape, 203 dpi)
"""
import sys

out, length_mm = sys.argv[1], float(sys.argv[2])
width_mm = float(sys.argv[3]) if len(sys.argv) > 3 else 12
dpm = 203 / 25.4
w, h = round(length_mm * dpm), round(width_mm * dpm)
px = [[False] * w for _ in range(h)]


def rect(x0, y0, x1, y1):
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            px[y][x] = True


rect(0, 0, w, 2)
rect(0, h - 2, w, h)
rect(0, 0, 2, h)
rect(w - 2, 0, w, h)
rect(4, 4, 20, 20)  # top-left marker
for mm in range(1, int(length_mm)):
    x = round(mm * dpm)
    rect(x, 2, x + 1, 2 + (10 if mm % 5 == 0 else 5))
# "F", 56 px tall, centred
fx, fy = w // 2 - 16, h // 2 - 28
rect(fx, fy, fx + 8, fy + 56)
rect(fx, fy, fx + 32, fy + 8)
rect(fx, fy + 24, fx + 24, fy + 32)

with open(out, "w") as f:
    f.write(f"P1\n{w} {h}\n")
    for row in px:
        f.write("".join("1" if v else "0" for v in row) + "\n")
print(f"{out}: {w}x{h} px")

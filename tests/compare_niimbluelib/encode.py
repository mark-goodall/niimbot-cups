"""Make a deterministic test PBM, encode it with the niimbot backend, print packet hex."""
import importlib.machinery
import importlib.util
import os
import random
import struct
import sys

loader = importlib.machinery.SourceFileLoader(
    "niimbot", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "niimbot"))
spec = importlib.util.spec_from_loader("niimbot", loader)
nb = importlib.util.module_from_spec(spec)
loader.exec_module(nb)

if sys.argv[1] == "make":
    w, h = int(sys.argv[3]), int(sys.argv[4])
    rnd = random.Random(int(sys.argv[5]))
    rows = []
    for y in range(h):
        kind = rnd.random()
        if kind < 0.2 or not rows:
            row = [rnd.random() < 0.3 for _ in range(w)]
        elif kind < 0.5:
            row = rows[-1]  # repeats along y (become repeated columns after rotation)
        else:
            row = [False] * w
            for _ in range(rnd.randint(0, 4)):
                row[rnd.randrange(w)] = True
        rows.append(row)
    # vertical bars + blank columns, so the rotated image has repeated and empty print rows
    for x in range(w):
        mode = (x // 7) % 5
        for y in range(h):
            if mode == 0:
                rows[y][x] = False
            elif mode == 1:
                rows[y][x] = (y // 3) % 2 == 0
    with open(sys.argv[2], "w") as f:
        f.write(f"P1\n{w} {h}\n")
        for row in rows:
            f.write(" ".join("1" if v else "0" for v in row) + "\n")
else:
    w, h, px = nb.read_pbm(sys.argv[2])
    rows, lost = nb.bitmap_to_rows(w, h, px, rotate=True)
    print(nb.encode_packet(nb.SET_PAGE_SIZE, struct.pack(">HH", len(rows), nb.PRINTHEAD_PX)).hex())
    for p in nb.image_packets(rows):
        print(p.hex())

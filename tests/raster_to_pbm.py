#!/usr/bin/env python3
"""Decode a CUPS raster file with the backend's own code and write what the
print head would get, one PBM per page (feed order top to bottom, 96 dots wide).

usage: raster_to_pbm.py IN.ras OUT-PREFIX
"""
import importlib.machinery
import importlib.util
import os
import sys

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "niimbot")
loader = importlib.machinery.SourceFileLoader("niimbot", path)
nb = importlib.util.module_from_spec(importlib.util.spec_from_loader("niimbot", loader))
loader.exec_module(nb)

with open(sys.argv[1], "rb") as f:
    pages = nb.read_raster(f)
for n, pg in enumerate(pages, 1):
    w, h, px = nb.raster_to_bitmap(pg, threshold=pg.integers[1] or 50)
    rows, lost = nb.bitmap_to_rows(w, h, px, rotate=w > h)
    out = f"{sys.argv[2]}-{n}.pbm"
    with open(out, "wb") as f:
        f.write(b"P4\n96 %d\n" % len(rows) + b"".join(rows))
    print(f"page {n}: {w}x{h} px {pg.bits_per_pixel} bpp cspace {pg.color_space} "
          f"res {pg.hw_res} size '{pg.page_size_name}' {pg.page_size_pt} pt, copies {pg.num_copies}, "
          f"density {pg.integers[0]} threshold {pg.integers[1]} mediatype {pg.media_type}, "
          f"{len(rows)} rows, {lost} dots cropped -> {out}")

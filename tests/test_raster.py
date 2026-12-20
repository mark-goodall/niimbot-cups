#!/usr/bin/env python3
"""Check the backend's CUPS raster decoder gives identical head rows for one page
encoded as v3 8-bit grey, v3 1-bit black, v2 compressed and big-endian.

usage: test_raster.py GREY8.ras K1.ras    (single-page rasters of the same PDF)
"""
import importlib.machinery
import importlib.util
import io
import os
import struct
import sys

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "niimbot")
loader = importlib.machinery.SourceFileLoader("niimbot", path)
nb = importlib.util.module_from_spec(importlib.util.spec_from_loader("niimbot", loader))
loader.exec_module(nb)


def head_rows(stream):
    pages = nb.read_raster(stream)
    assert len(pages) == 1, len(pages)
    w, h, px = nb.raster_to_bitmap(pages[0])
    return nb.bitmap_to_rows(w, h, px, rotate=w > h)


def compress_line(line, white):
    """CUPS v2 run-length encoding for 1-byte pixels."""
    out = bytearray()
    i = 0
    if line.rstrip(bytes((white,))) == b"":
        return bytes((128,))
    while i < len(line):
        j = i
        while j + 1 < len(line) and line[j + 1] == line[i] and j - i < 127:
            j += 1
        if j > i:
            out += bytes((j - i, line[i]))
            i = j + 1
            continue
        j = i
        while j < len(line) and j - i < 128 and (j + 1 >= len(line) or line[j + 1] != line[j]):
            j += 1
        n = max(1, j - i)
        out += (bytes((257 - n,)) if n > 1 else b"\x00") + line[i:i + n]
        i += n
    return bytes(out)


def to_v2(v3, endian_out):
    """Re-encode a little-endian v3 raster as v2 compressed (optionally big-endian)."""
    hdr = v3[4:4 + 1796]
    u32 = lambda off: struct.unpack_from("<I", hdr, off)[0]
    h, bpl = u32(376), u32(392)
    if endian_out == ">":
        # swap every 32-bit field except the string blocks
        hdr = bytearray(hdr)
        for off in list(range(256, 580, 4)):
            hdr[off:off + 4] = hdr[off:off + 4][::-1]
        hdr = bytes(hdr)
    data = v3[4 + 1796:]
    lines = [data[i * bpl:(i + 1) * bpl] for i in range(h)]
    out = bytearray(b"RaS2" if endian_out == ">" else b"2SaR")
    out += hdr
    y = 0
    while y < h:
        n = 1
        while y + n < h and n < 256 and lines[y + n] == lines[y]:
            n += 1
        out += bytes((n - 1,)) + compress_line(lines[y], 0xFF)
        y += n
    return bytes(out)


grey = open(sys.argv[1], "rb").read()
k1 = open(sys.argv[2], "rb").read()
assert grey[:4] == b"3SaR" and k1[:4] == b"3SaR"

ref, lost = head_rows(io.BytesIO(grey))
black = sum(bin(b).count("1") for r in ref for b in r)
print(f"reference: {len(ref)} rows, {black} black dots, {lost} cropped")
assert black > 500
for name, data in [("v3 1-bit K", k1), ("v2 compressed LE", to_v2(grey, "<")),
                   ("v2 compressed BE", to_v2(grey, ">"))]:
    rows, _ = head_rows(io.BufferedReader(io.BytesIO(data)))
    diff = sum(bin(a ^ b).count("1") for ra, rb in zip(ref, rows) for a, b in zip(ra, rb))
    print(f"{name:18} {len(rows)} rows, {diff} dots differ")
    assert len(rows) == len(ref)
    if name.startswith("v2"):
        assert diff == 0

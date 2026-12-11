#!/usr/bin/env python3
"""Recompress PNGs losslessly (oxipng): same pixels, smaller files. Run before committing new site images.

    pip install pyoxipng pillow
    python3 tools/optimize_png.py                 # every PNG under cloud/static
    python3 tools/optimize_png.py path/a.png ...  # just these

Keeps a file only when it gets smaller and decodes to identical RGBA pixels. Strips only chunks that don't affect
rendering (StripChunks.safe keeps colour profiles and gamma). The Dec 11 pass took cloud/static's 148 PNGs from
23.3 to 14.0 MB.
"""
import glob
import io
import sys

import oxipng
from PIL import Image


def same_pixels(a, b):
    x, y = Image.open(io.BytesIO(a)).convert("RGBA"), Image.open(io.BytesIO(b)).convert("RGBA")
    return x.size == y.size and x.tobytes() == y.tobytes()


def main(paths):
    paths = paths or sorted(glob.glob("cloud/static/**/*.png", recursive=True))
    before = after = 0
    for p in paths:
        data = open(p, "rb").read()
        out = oxipng.optimize_from_memory(data, level=4, strip=oxipng.StripChunks.safe())
        before += len(data)
        if len(out) < len(data) and same_pixels(data, out):
            open(p, "wb").write(out)
            after += len(out)
        else:
            after += len(data)
    print(f"{len(paths)} PNGs: {before / 1e6:.1f} -> {after / 1e6:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[1:])

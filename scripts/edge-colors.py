#!/usr/bin/env python3
"""Sample the colours along each edge of every photo and write them into
www/index.html as CSS variables on the photo's <figure>:

    <figure style="--t: …; --r: …; --b: …; --l: …">

Each variable is a list of colours, ready for linear-gradient():
  --t / --b  top / bottom edge, left → right
  --l / --r  left / right edge, top → bottom

Re-run after adding or replacing photos:  python3 scripts/edge-colors.py
"""

import re
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent / "www"
HTML = ROOT / "index.html"

SEGMENTS = 6   # colour stops per edge
DEPTH = 0.04   # strip thickness, as a share of the image's short side
SIZE = 240     # work on a downscaled copy: faster, and averages out noise


def hex_color(region):
    r, g, b = region.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))
    return f"#{r:02x}{g:02x}{b:02x}"


def edge(img, side):
    w, h = img.size
    d = max(1, round(min(w, h) * DEPTH))
    boxes = {
        "t": (0, 0, w, d),
        "b": (0, h - d, w, h),
        "l": (0, 0, d, h),
        "r": (w - d, 0, w, h),
    }
    strip = img.crop(boxes[side])
    horizontal = side in "tb"
    length = strip.width if horizontal else strip.height
    stops = []
    for i in range(SEGMENTS):
        a, z = length * i // SEGMENTS, length * (i + 1) // SEGMENTS
        seg = strip.crop((a, 0, z, strip.height) if horizontal else (0, a, strip.width, z))
        stops.append(hex_color(seg))
    return ", ".join(stops)


def variables(path):
    img = Image.open(path).convert("RGB")
    img.thumbnail((SIZE, SIZE))
    img = img.filter(ImageFilter.GaussianBlur(1))
    return "; ".join(f"--{s}: {edge(img, s)}" for s in "trbl")


def main():
    html = HTML.read_text()
    figure = re.compile(r'<figure[^>]*>(\s*<img\b[^>]*?\bsrc="([^"]+)")', re.S)

    def replace(m):
        src = m.group(2)
        print(f"  {src}")
        return f'<figure style="{variables(ROOT / src)}">{m.group(1)}'

    html, count = figure.subn(replace, html)
    HTML.write_text(html)
    print(f"{count} photos updated in {HTML.relative_to(ROOT.parent)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate the site icons in www/icons/ from the SunandMoon font.

    python3 scripts/make-icons.py

Sun (glyph "U") = light mode, moon (glyph "B") = dark mode, in the page's colours.

  sun.svg / moon.svg    single glyphs, fill="currentColor" (for the light/dark switch)
  icon.svg              favicon that switches sun/moon with the browser's colour scheme
  favicon.ico           16, 32, 48 px — sun on light background (fallback, can't adapt)
  apple-touch-icon.png  180 px, iOS home screen (opaque: iOS fills transparency with black)
  icon-192.png          Android / manifest
  icon-512.png          manifest, splash screens
  icon-maskable-512.png manifest, extra margin so Android's circle/squircle crop keeps it whole

Needs Pillow and fontTools:  pip install pillow fonttools
"""

import re
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageFont

PROJECT = Path(__file__).resolve().parent.parent
FONT = PROJECT / "www" / "fonts" / "SunandMoon.ttf"
OUT = PROJECT / "www" / "icons"

LIGHT_BG, LIGHT_INK = "#f4f2ee", "#1a1a1a"  # same as --bg / --fg in index.html
DARK_INK = "#e8e6e1"
SUN, MOON = "U", "B"


def glyph_svg(char):
    """Glyph outline as an SVG, centred in a square viewBox, in currentColor."""
    font = TTFont(FONT)
    glyphs = font.getGlyphSet()
    g = glyphs[font.getBestCmap()[ord(char)]]
    bounds = BoundsPen(glyphs)
    g.draw(bounds)
    x0, y0, x1, y1 = bounds.bounds
    w, h = x1 - x0, y1 - y0
    side = max(w, h)
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    # font units are y-up: flip, then centre in the square
    g.draw(TransformPen(pen, (1, 0, 0, -1, -x0 + (side - w) / 2, y1 + (side - h) / 2)))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {side:g} {side:g}">'
        f'<path fill="currentColor" d="{pen.getCommands()}"/></svg>\n'
    )


def glyph(char, size, scale):
    """Glyph drawn large, cropped to its ink, scaled to `scale` × size, as an alpha mask."""
    font = ImageFont.truetype(str(FONT), 2048)
    mask = font.getmask(char, mode="L")
    big = Image.frombytes("L", mask.size, bytes(mask))
    big = big.crop(big.getbbox())
    target = round(size * scale)
    big.thumbnail((target, target), Image.Resampling.LANCZOS)
    return big


def icon(char, size, scale, ink, bg=None):
    img = Image.new("RGBA", (size, size), bg or (0, 0, 0, 0))
    mask = glyph(char, size, scale)
    fill = Image.new("RGBA", mask.size, ink)
    img.paste(fill, ((size - mask.width) // 2, (size - mask.height) // 2), mask)
    return img


def adaptive_svg():
    def inner(name):
        svg = (OUT / f"{name}.svg").read_text()
        box = re.search(r'viewBox="([^"]+)"', svg).group(1)
        path = re.search(r'<path[^>]*/>', svg).group(0)
        return f'<svg class="{name}" viewBox="{box}">{path}</svg>'

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
        f"<style>path{{fill:{LIGHT_INK}}}.moon{{display:none}}"
        f"@media (prefers-color-scheme:dark){{path{{fill:{DARK_INK}}}.sun{{display:none}}.moon{{display:inline}}}}</style>"
        f'{inner("sun")}{inner("moon")}</svg>\n'
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    (OUT / "sun.svg").write_text(glyph_svg(SUN))
    (OUT / "moon.svg").write_text(glyph_svg(MOON))
    (OUT / "icon.svg").write_text(adaptive_svg())

    # ICO: tight crop — every pixel counts at 16 px
    icon(SUN, 48, 0.86, LIGHT_INK, LIGHT_BG).save(OUT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])

    icon(SUN, 180, 0.72, LIGHT_INK, LIGHT_BG).save(OUT / "apple-touch-icon.png", optimize=True)
    icon(SUN, 192, 0.72, LIGHT_INK, LIGHT_BG).save(OUT / "icon-192.png", optimize=True)
    icon(SUN, 512, 0.72, LIGHT_INK, LIGHT_BG).save(OUT / "icon-512.png", optimize=True)
    icon(SUN, 512, 0.56, LIGHT_INK, LIGHT_BG).save(OUT / "icon-maskable-512.png", optimize=True)

    for f in sorted(OUT.iterdir()):
        print(f"  {f.name:24} {f.stat().st_size / 1024:6.1f} KB")


if __name__ == "__main__":
    main()

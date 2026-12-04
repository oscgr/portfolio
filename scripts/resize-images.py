#!/usr/bin/env python3
"""Make web-sized copies of photos for the site.

    python3 scripts/resize-images.py [SOURCE_DIR]     (default: originals/)

For every JPEG in SOURCE_DIR, writes www/img/<name>.jpg:
  - longest side at most 2000 px, JPEG quality 82
  - name cleaned: "WEB_" prefix dropped, spaces → "-"
  - rotated upright per its EXIF orientation
  - metadata stripped (EXIF, GPS…), colour profile kept

Photos already converted are skipped unless the original is newer.
Afterwards, add the photo to www/index.html and run scripts/edge-colors.py.
"""

import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

PROJECT = Path(__file__).resolve().parent.parent
OUT = PROJECT / "www" / "img"

MAX_SIZE = 2000
QUALITY = 82


def web_name(path):
    name = re.sub(r"^WEB_", "", path.stem)
    return re.sub(r"\s+", "-", name) + ".jpg"


def convert(src, dst):
    with Image.open(src) as img:
        img = ImageOps.exif_transpose(img)
        img.thumbnail((MAX_SIZE, MAX_SIZE), Image.Resampling.LANCZOS)
        img.convert("RGB").save(
            dst,
            "JPEG",
            quality=QUALITY,
            optimize=True,
            progressive=True,
            icc_profile=img.info.get("icc_profile"),
        )
        return img.size


def main():
    src_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJECT / "originals"
    if not src_dir.is_dir():
        sys.exit(f"Source folder not found: {src_dir}")
    OUT.mkdir(parents=True, exist_ok=True)

    photos = sorted(p for p in src_dir.iterdir() if p.suffix.lower() in (".jpg", ".jpeg"))
    for src in photos:
        dst = OUT / web_name(src)
        if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
            print(f"  skip   {dst.name}")
            continue
        w, h = convert(src, dst)
        print(f'  wrote  {dst.name}  width="{w}" height="{h}"')

    print(f"{len(photos)} photos checked → {OUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()

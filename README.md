# Portfolio

Ultra-minimal photography book: one static HTML page, no framework, no build step.

## Structure

```
www/                 served as-is
  index.html         the whole site: markup, CSS and a small script
  img/               web-sized photos (generated, see below)
  fonts/             Creato Display — Thin (light mode), Light (dark mode); .woff2 + .otf fallback
                     SunandMoon.ttf — source of the sun/moon icons
  icons/             favicons, touch & manifest icons (generated) + sun.svg / moon.svg
  manifest.webmanifest
scripts/
  resize-images.py   originals → web-sized copies in www/img/
  edge-colors.py     photo edge colours → background gradients in index.html
  make-icons.py      SunandMoon font → all icons in www/icons/
originals/           full-size photos — keep out of www/ and out of git
```

## Run locally

```sh
docker compose up -d          # http://localhost:8080 (nginx:alpine, www/ mounted read-only)
# or, without Docker:
npx serve www
```

Edits to `www/` show up on refresh; no rebuild needed.

## Adding a photo

1. Put the original in `originals/`.
2. Make the web copy:
   ```sh
   python3 scripts/resize-images.py            # or: … resize-images.py /path/to/folder
   ```
   It prints the new `width` / `height` for the `<img>` tag.
3. Add a page to `<main>` in `www/index.html`:
   ```html
   <figure>
     <img src="img/NAME.jpg" width="…" height="…" alt="What the photo shows" loading="lazy">
     <figcaption>Caption</figcaption>
   </figure>
   ```
   Only the first photo omits `loading="lazy"` (it is also preloaded in `<head>`).
4. Generate its background gradient:
   ```sh
   python3 scripts/edge-colors.py
   ```
   This rewrites the `style="--t: …; --r: …; --b: …; --l: …"` attribute of every `<figure>`. Safe to re-run.
5. Lint: `pnpm exec eslint www/index.html` (checks for missing `alt`, among others).

The scripts need Python 3 with Pillow (`pip install pillow`); `make-icons.py` also needs fontTools (`pip install fonttools`).

## Scripts

**`resize-images.py`** — for every JPEG in the source folder (default `originals/`):
long side ≤ 2000 px, JPEG quality 82, rotated upright, **metadata stripped (incl. GPS)**,
colour profile kept. Name cleaned: `WEB_` prefix dropped, spaces → `-`.
Skips photos already converted unless the original is newer.
Tune with `MAX_SIZE` / `QUALITY`.

**`edge-colors.py`** — samples 6 colours along each edge of each photo.
`SEGMENTS` = colours per edge (fewer = smoother), `DEPTH` = how far into the photo it samples.
If a photo shows stripes in its background, lower `SEGMENTS` or raise `DEPTH`.

**`make-icons.py`** — sun (glyph `U`) = light mode, moon (glyph `B`) = dark mode, in the page colours.
`icon.svg` switches between them with the browser's colour scheme; `favicon.ico` (16/32/48),
`apple-touch-icon.png` (180), `icon-192/512.png` and `icon-maskable-512.png` show the sun on the light
background (PNG/ICO can't adapt). Re-run after changing `LIGHT_BG` / `LIGHT_INK` / `DARK_INK`.

## How the page works

- **Book layout:** one photo per screen, scroll-snap between pages, photo fits the full width or height.
- **Navigation:** click the bottom/right half of a photo (split along the diagonal) → next;
  top/left half → previous. Arrow keys and space also work.
- **Background:** the empty space around a photo is a muted, eased gradient of its edge colours (6 per edge), fading to the page
  colour. A small script picks side bands or top/bottom bands depending on photo vs. screen ratio.
- **Running head:** name + page number, fixed at the top, `mix-blend-mode: difference` so it stays
  legible over any photo (can fade on mid-grey areas).
- **Themes:** follows the device's light/dark setting. Body text is Thin in light mode, Light in dark
  mode; header and footer are always Light for legibility.
- **Image protection:** no selection, dragging or right-click on photos. Casual deterrent only —
  screenshots and dev tools still work.

## Don't forget

- Keep originals **outside `www/`**: everything in `www/` is publicly downloadable.
- Add `originals/` to `.gitignore` so large files are never committed.
- Write real `alt` text for each photo (accessibility).

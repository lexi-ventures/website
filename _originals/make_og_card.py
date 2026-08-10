"""Generate the 1200x630 Open Graph card for lexi.vc.

Mirrors the site hero: wordmark, "Genetic Engineering Capital." with the accent on Capital,
and the watercolor cell. Built from the full-resolution originals in _originals/ so the
downscale happens once, here, rather than from an already-reduced asset.

Type is Futura, the closest geometric face installed on macOS; the site itself uses Montserrat
(a webfont), which is not available to PIL without shipping a font file.
"""

import sys
from PIL import Image, ImageDraw, ImageFont

REPO = sys.argv[1]
OUT = sys.argv[2]

W, H = 1200, 630

# The site background. The wordmark PNG is opaque black type on a flat (239,239,239) field --
# it has no alpha at all -- so its own field is remapped to BG below rather than the card being
# bent to match the logo. Pass a third argument to override, e.g. "239,239,239".
BG = (238, 238, 238)  # #eeeeee
if len(sys.argv) > 3:
    BG = tuple(int(v) for v in sys.argv[3].split(","))

# Set to 0 to skip the remap and show the raw seam (used for comparison only).
REMAP_LOGO_FIELD = int(sys.argv[4]) if len(sys.argv) > 4 else 1

LOGO_FIELD = 239  # the flat value filling the wordmark PNG's background
INK = (26, 26, 26)         # #1a1a1a
ACCENT = (89, 13, 46)      # #590d2e
MUTED = (90, 90, 90)

FUTURA = "/System/Library/Fonts/Supplemental/Futura.ttc"
BOLD, MEDIUM = 2, 0

card = Image.new("RGB", (W, H), BG)

# --- watercolor on the right -------------------------------------------------
cell = Image.open("%s/_originals/Cell in water color.png" % REPO).convert("RGBA")
cell_w = 620
cell_h = round(cell.height * cell_w / cell.width)
cell = cell.resize((cell_w, cell_h), Image.LANCZOS)
card.paste(cell, (W - cell_w - 20, (H - cell_h) // 2), cell)

# --- wordmark ----------------------------------------------------------------
logo = Image.open("%s/_originals/LexiVenturesLogo.png" % REPO).convert("RGB")
if REMAP_LOGO_FIELD:
    # Repaint the flat field to the card background before downscaling, so the resample blends
    # the type against the final colour and no rectangle survives. Done per channel on the
    # full-resolution original, where the field is exactly LOGO_FIELD everywhere.
    logo = Image.merge("RGB", [
        ch.point(lambda v, t=BG[i]: t if v == LOGO_FIELD else v)
        for i, ch in enumerate(logo.split())
    ])
logo = logo.convert("RGBA")
logo_w = 360
logo_h = round(logo.height * logo_w / logo.width)
logo = logo.resize((logo_w, logo_h), Image.LANCZOS)

MARGIN = 80
TEXT_MAX = 470  # keep clear of the illustration

draw = ImageDraw.Draw(card)


def fitted(text, index, start, max_w):
    """Largest size at or below `start` that keeps `text` inside `max_w`."""
    for size in range(start, 12, -1):
        f = ImageFont.truetype(FUTURA, size, index=index)
        if draw.textlength(text, font=f) <= max_w:
            return f
    return ImageFont.truetype(FUTURA, 12, index=index)


line1, line2 = "Genetic Engineering", "Capital."
f_head = fitted(line1, BOLD, 50, TEXT_MAX)
f_tag = fitted("We back the engineers", MEDIUM, 26, TEXT_MAX)

tagline = ["We back the engineers", "writing the code of life."]

# Vertically centre the whole left-hand stack.
head_h = f_head.size * 1.25
tag_h = f_tag.size * 1.45
block_h = logo_h + 46 + head_h * 2 + 30 + tag_h * len(tagline)
y = (H - block_h) / 2

card.paste(logo, (MARGIN, round(y)), logo)
y += logo_h + 46

draw.text((MARGIN, y), line1, font=f_head, fill=INK)
y += head_h
draw.text((MARGIN, y), line2, font=f_head, fill=ACCENT)
y += head_h + 30

for row in tagline:
    draw.text((MARGIN, y), row, font=f_tag, fill=MUTED)
    y += tag_h

# --- accent rule -------------------------------------------------------------
draw.rectangle([0, H - 12, W, H], fill=ACCENT)

card.save(OUT, "PNG", optimize=True)
print("wrote %s  head=%dpt tag=%dpt" % (OUT, f_head.size, f_tag.size))

"""Generate the 1200x630 Open Graph card for lexi.vc (not published: Jekyll skips _ folders).

Mirrors the site hero: the wordmark, the short firm line, and the wave diagram, on #eeeeee.
Run: python make_og_card.py <brand-logos-folder> <out.png>
The logos folder is Marketing/Logos in the Lexi Drive (it holds the Transparent/ originals).
Montserrat must be installed in ~/Library/Fonts.
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont

LOGOS, OUT = sys.argv[1], sys.argv[2]
W, H = 1200, 630
BG, INK = (238, 238, 238), (17, 17, 17)
FONT = os.path.expanduser("~/Library/Fonts/Montserrat-Medium.ttf")

card = Image.new("RGB", (W, H), BG)

def place(path, width, top):
    im = Image.open(path).convert("RGBA")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    card.paste(im, ((W - width) // 2, top), im)
    return top + im.height

y = place(os.path.join(LOGOS, "Transparent/Lexi Ventures Logo Transparent.png"), 620, 70)
d = ImageDraw.Draw(card)
f = ImageFont.truetype(FONT, 34)
line = "Lexi Ventures invests in biotech enabled by genetic engineering."
tw = d.textlength(line, font=f)
if tw > W - 120:
    f = ImageFont.truetype(FONT, int(34 * (W - 120) / tw))
    tw = d.textlength(line, font=f)
d.text(((W - tw) / 2, y + 40), line, font=f, fill=INK)
place(os.path.join(LOGOS, "Transparent/Waves Wide Transparent.png"), 1040, y + 110)
card.save(OUT, optimize=True)

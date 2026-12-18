#!/usr/bin/env python3
"""Generate the social (og/twitter) card: static/img/social-card.png."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1200, 630
BG = (10, 0, 5)               # velvet near-black
ORANGE = (217, 70, 239)       # velvet fuchsia primary
AQUA = (45, 226, 230)         # Miami neon aqua
TEXT = (243, 232, 255)         # lavender-white
MUTED = (196, 167, 196)        # muted lavender
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
REG = "/System/Library/Fonts/Supplemental/Arial.ttf"

img = Image.new("RGB", (W, H), BG)

# Miami glow washes (blended straight onto the opaque backdrop;
# quadratic falloff reaches exactly 0 at the inscribed circle -> no seams)
def _glow(box, rgb, alpha):
    x0, y0, w, h = box
    r = min(w, h) / 2
    cx, cy = w / 2, h / 2
    rows = []
    for y in range(h):
        row = bytearray(w)
        dy = y - cy
        for x in range(w):
            f = 1.0 - math.hypot(x - cx, dy) / r
            if f > 0:
                row[x] = int(alpha * f * f)
        rows.append(bytes(row))
    mask = Image.frombytes("L", (w, h), b"".join(rows))
    img.paste(Image.new("RGB", (w, h), rgb), (x0, y0), mask)

_glow((520, -220, 760, 760), (45, 226, 230), 70)    # aqua neon, upper right
_glow((-140, 260, 640, 640), (255, 107, 157), 80)   # flamingo, lower left

dr = ImageDraw.Draw(img)

# circular avatar with orange ring
size = 340
x, y = 90, (H - size) // 2
av = Image.open("assets/img/avatar.jpg").convert("RGB")
av = ImageOps.fit(av, (size, size), centering=(0.5, 0.4))
mask = Image.new("L", (size, size), 0)
ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
dr.ellipse((x - 7, y - 7, x + size + 7, y + size + 7), fill=AQUA)
img.paste(av, (x, y), mask)

# text block, shrink-to-fit
tx = x + size + 70
maxw = W - tx - 60
name_sz, sub_sz, url_sz = 78, 36, 34
while True:
    fn = ImageFont.truetype(BOLD, name_sz)
    fs = ImageFont.truetype(REG, sub_sz)
    fu = ImageFont.truetype(BOLD, url_sz)
    widest = max(
        dr.textlength("Hugh Smalley", font=fn),
        dr.textlength("System Engineer · HPC & Automation", font=fs),
        dr.textlength("hsmalley.github.io", font=fu),
    )
    if widest <= maxw or name_sz <= 40:
        break
    name_sz -= 4
    sub_sz -= 2
    url_sz -= 2

dr.text((tx, 175), "Hugh Smalley", font=fn, fill=TEXT)
dr.text((tx, 285), "System Engineer · HPC & Automation", font=fs, fill=MUTED)
dr.text((tx, 395), "hsmalley.github.io", font=fu, fill=ORANGE)

img.save("static/img/social-card.png")
print("wrote static/img/social-card.png", img.size)

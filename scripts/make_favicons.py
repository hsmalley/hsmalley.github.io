#!/usr/bin/env python3
"""Generate favicon set: gradient 'HS' monogram on black (velvet-chains style)."""
from PIL import Image, ImageDraw, ImageFont

BG = (5, 0, 2, 255)  # near-black
STOPS = [  # diagonal fuchsia -> violet -> crimson
    (0.0, (217, 70, 239)),
    (0.5, (147, 51, 234)),
    (1.0, (190, 18, 60)),
]
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def diagonal_gradient(size: int) -> Image.Image:
    img = Image.new("RGB", (size, size))
    px = img.load()
    denom = 2 * (size - 1)
    for y in range(size):
        for x in range(size):
            t = (x + y) / denom
            for i in range(len(STOPS) - 1):
                p0, c0 = STOPS[i]
                p1, c1 = STOPS[i + 1]
                if p0 <= t <= p1:
                    f = 0 if p1 == p0 else (t - p0) / (p1 - p0)
                    px[x, y] = tuple(
                        int(c0[j] + (c1[j] - c0[j]) * f) for j in range(3)
                    )
                    break
    return img


def make(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        (0, 0, size - 1, size - 1), radius=max(2, int(size * 0.22)), fill=BG
    )
    font = ImageFont.truetype(BOLD, max(6, int(size * 0.46)))
    mask = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(mask)
    x0, y0, x1, y1 = md.textbbox((0, 0), "HS", font=font)
    tw, th = x1 - x0, y1 - y0
    md.text(
        ((size - tw) / 2 - x0, (size - th) / 2 - y0), "HS", font=font, fill=255
    )
    img.paste(diagonal_gradient(size), (0, 0), mask)
    return img


make(16).save("static/favicon-16x16.png")
make(32).save("static/favicon-32x32.png")
make(180).save("static/apple-touch-icon.png")
make(192).save("static/android-chrome-192x192.png")
make(512).save("static/android-chrome-512x512.png")
make(48).save("static/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
print("wrote velvet favicon set")

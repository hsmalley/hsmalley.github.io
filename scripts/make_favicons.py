#!/usr/bin/env python3
"""Generate favicon set (autumn "HS" monogram) into static/."""
from PIL import Image, ImageDraw, ImageFont

ORANGE = (238, 155, 0)
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def make(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        (0, 0, size - 1, size - 1), radius=max(2, int(size * 0.22)), fill=ORANGE
    )
    font = ImageFont.truetype(BOLD, max(6, int(size * 0.46)))
    x0, y0, x1, y1 = d.textbbox((0, 0), "HS", font=font)
    tw, th = x1 - x0, y1 - y0
    d.text(((size - tw) / 2 - x0, (size - th) / 2 - y0), "HS", font=font, fill=(255, 255, 255))
    return img


make(16).save("static/favicon-16x16.png")
make(32).save("static/favicon-32x32.png")
make(180).save("static/apple-touch-icon.png")
make(192).save("static/android-chrome-192x192.png")
make(512).save("static/android-chrome-512x512.png")
make(48).save("static/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
print("wrote favicon set")

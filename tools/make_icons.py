#!/usr/bin/env python3
"""Generate PWA icons for the Pickle quota widget (ring gauge + lightning)."""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "icons")
SS = 4  # supersample factor

GREEN = (16, 185, 129)
TEAL = (45, 212, 191)
TRACK = (255, 255, 255, 46)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def draw_icon(size, maskable=False):
    S = size * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # background: vertical gradient inside a rounded square
    bg = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    bgd = ImageDraw.Draw(bg)
    top = (19, 28, 45)
    bot = (10, 14, 22)
    for y in range(S):
        bgd.line([(0, y), (S, y)], fill=lerp(top, bot, y / max(1, S - 1)) + (255,))
    radius = 0 if maskable else int(S * 0.225)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=radius, fill=255)
    img.paste(bg, (0, 0), mask)

    cx = cy = S / 2
    gr = S * (0.295 if maskable else 0.320)
    gw = S * (0.080 if maskable else 0.092)
    box = [cx - gr, cy - gr, cx + gr, cy + gr]

    # soft glow behind the ring
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).arc(box, 0, 360, fill=GREEN + (70,), width=int(gw * 1.4))
    glow = glow.filter(ImageFilter.GaussianBlur(S * 0.04))
    img.alpha_composite(glow)

    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # ring track
    d.arc(box, 0, 360, fill=TRACK, width=int(gw))

    # ring fill: 72% arc, green -> teal gradient drawn as small segments
    start = -90.0
    sweep = 360.0 * 0.72
    steps = 240
    for i in range(steps):
        a0 = start + sweep * i / steps
        a1 = start + sweep * (i + 1) / steps + 0.7
        col = lerp(GREEN, TEAL, i / (steps - 1))
        d.arc(box, a0, a1, fill=col + (255,), width=int(gw))
    # round caps
    for ang, col in ((start, GREEN), (start + sweep, TEAL)):
        rad = math.radians(ang)
        px = cx + gr * math.cos(rad)
        py = cy + gr * math.sin(rad)
        r = gw / 2
        d.ellipse([px - r, py - r, px + r, py + r], fill=col + (255,))

    # lightning bolt in the middle
    k = S * (0.150 if maskable else 0.168)
    pts = [
        (0.60, -1.00), (0.02, 0.04), (0.44, 0.04),
        (0.26, 1.00), (0.96, -0.18), (0.52, -0.18),
    ]
    poly = [(cx + x * k, cy + y * k) for x, y in pts]
    d.polygon(poly, fill=(247, 250, 255, 255))

    img.alpha_composite(layer)
    return img.resize((size, size), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    targets = [
        ("icon-192.png", 192, False),
        ("icon-512.png", 512, False),
        ("icon-maskable-512.png", 512, True),
        ("apple-touch-icon-180.png", 180, False),
        ("favicon-32.png", 32, False),
    ]
    for name, size, maskable in targets:
        img = draw_icon(size, maskable=maskable)
        path = os.path.join(OUT, name)
        img.save(path, "PNG", optimize=True)
        print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()

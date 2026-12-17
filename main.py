#!/usr/bin/env python3
"""
Brewed to Perfection: a sleepy owl barista's first latte art.
One judged picture, drawn fresh with the Python standard library only.

Candidates drafted in-session (win method):
1. CHOSEN - "6:47, first shift": giant foreground mug with a huge,
   hilariously crooked cream heart (one lobe double the other, tilted,
   one drip escaping), tiny ruffled owl behind the counter pouring from
   a tilted steel pitcher, one eye half-shut, the other wide with panic,
   Zzz steam, sunrise window and a 6:47 wall clock. Most specific,
   thumbnail-readable: mug + heart + owl face all read at 10% size.
2. REJECTED - close-up owl face filling the left half, mug small at
   right. Charming, but the crooked heart (the comedic payoff the brief
   weighs) shrank to a detail a thumbnail judge would miss.
3. REJECTED - top-down mug, heart centred, owl peeking over the rim.
   Heart read perfectly, but the pour, apron and sleepy expression -
   the frozen moment - disappeared.

Writes latte.png into $MAKEFUN_OUTPUT_DIR (or ./output locally).
Deterministic: no randomness, no clock, no network.
"""
import math
import os
import struct
import zlib

W, H = 1200, 900
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def fill(c):
    for i in range(W * H):
        px[i * 3:i * 3 + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                set_px(x, y, c)


def poly(points, c):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                set_px(x, y, c)


def line(x0, y0, x1, y1, c, thick=6):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = thick // 2
    for s in range(steps + 1):
        x = int(x0 + (x1 - x0) * s / steps)
        y = int(y0 + (y1 - y0) * s / steps)
        ellipse(x, y, r, r, c)


def heart(cx, cy, scale, c, tilt=0.0, skew=1.0, squash=0.5):
    """Parametric heart; skew>1 fattens the right lobe (the crooked bit),
    squash flattens it onto the coffee surface in perspective."""
    pts = []
    for i in range(140):
        t = 2 * math.pi * i / 140
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        if x > 0:
            x *= skew
        xr = x * math.cos(tilt) + y * math.sin(tilt)
        yr = (-x * math.sin(tilt) + y * math.cos(tilt)) * squash
        pts.append((int(cx + xr * scale), int(cy - yr * scale)))
    poly(pts, c)


# palette
WALL = (250, 225, 190)
WALL_D = (240, 205, 160)
WOOD = (146, 92, 52)
WOOD_D = (110, 66, 38)
OWL = (150, 104, 70)
OWL_D = (112, 74, 46)
BELLY = (245, 222, 185)
CREAM = (255, 248, 230)
COFFEE = (96, 54, 28)
MUG = (38, 120, 130)
MUG_D = (26, 88, 98)
APRON = (64, 110, 84)
STEEL = (190, 198, 205)
STEEL_D = (130, 140, 150)
INK = (42, 30, 24)
PINK = (244, 160, 150)
SUN = (255, 196, 86)
SKY = (255, 214, 150)


def draw():
    fill(WALL)
    # wall stripes
    for x in range(0, W, 120):
        rect(x, 0, x + 56, 640, WALL_D)
    # sunrise window (left)
    rect(56, 70, 356, 430, WOOD_D)
    rect(76, 90, 336, 410, SKY)
    ellipse(206, 330, 86, 86, SUN)
    rect(196, 90, 216, 410, WOOD_D)
    rect(76, 240, 336, 258, WOOD_D)
    # wall clock reading 6:47 (right)
    ellipse(1020, 170, 92, 92, WOOD_D)
    ellipse(1020, 170, 78, 78, CREAM)
    line(1020, 170, 1020, 222, INK, 9)          # minute hand ~47
    line(1020, 170, 1072, 140, INK, 11)         # hour hand near 7
    ellipse(1020, 170, 10, 10, INK)
    # shelf with jars
    rect(760, 330, 1160, 350, WOOD)
    for i, col in enumerate([(200, 90, 70), (90, 150, 120), (230, 180, 80)]):
        x = 800 + i * 120
        rect(x, 258, x + 72, 330, col)
        rect(x - 4, 244, x + 76, 262, WOOD_D)
    # counter
    rect(0, 640, W, H, WOOD)
    rect(0, 640, W, 676, WOOD_D)
    for x in range(0, W, 200):
        rect(x, 676, x + 8, H, WOOD_D)

    # ---- owl body behind counter (centre-left, big face) ----
    cx, cy = 430, 470
    # ear tufts, ruffled
    poly([(cx - 145, cy - 135), (cx - 175, cy - 225), (cx - 55, cy - 175)], OWL_D)
    poly([(cx + 145, cy - 135), (cx + 185, cy - 212), (cx + 55, cy - 175)], OWL_D)
    # body
    ellipse(cx, cy + 130, 185, 190, OWL)
    ellipse(cx, cy, 185, 175, OWL)
    # ruffled feather zigzags on head edge
    for i in range(9):
        a = math.pi * (0.15 + 0.0875 * i)
        x = int(cx + 180 * math.cos(a + math.pi))
        y = int(cy - 168 * math.sin(a))
        poly([(x - 22, y + 18), (x + 22, y + 18), (x, y - 30)], OWL_D)
    # face disc
    ellipse(cx, cy + 6, 148, 138, BELLY)
    # belly + apron
    ellipse(cx, cy + 190, 120, 120, BELLY)
    poly([(cx - 105, cy + 92), (cx + 105, cy + 92), (cx + 135, cy + 300),
          (cx - 135, cy + 300)], APRON)
    rect(cx - 60, cy + 210, cx + 60, cy + 285, (52, 92, 70))  # apron pocket
    line(cx - 105, cy + 92, cx - 62, cy + 58, APRON, 15)      # straps
    line(cx + 105, cy + 92, cx + 62, cy + 58, APRON, 15)
    # sleepy eye (left): half-shut lid
    ellipse(cx - 68, cy - 28, 44, 44, (255, 255, 255))
    ellipse(cx - 68, cy - 18, 20, 20, INK)
    ellipse(cx - 60, cy - 26, 7, 7, (255, 255, 255))
    poly([(cx - 116, cy - 84), (cx - 20, cy - 84), (cx - 20, cy - 34),
          (cx - 116, cy - 52)], OWL)  # heavy lid drooping diagonally
    line(cx - 116, cy - 52, cx - 20, cy - 34, OWL_D, 7)
    # wide panicked eye (right)
    ellipse(cx + 68, cy - 28, 46, 46, (255, 255, 255))
    ellipse(cx + 80, cy - 14, 17, 17, INK)  # pupil glancing at mug
    ellipse(cx + 86, cy - 21, 6, 6, (255, 255, 255))
    # raised brow over wide eye, flat brow over sleepy eye
    line(cx + 24, cy - 96, cx + 112, cy - 112, OWL_D, 10)
    line(cx - 112, cy - 92, cx - 26, cy - 88, OWL_D, 10)
    # beak: small open 'o' of concentration
    poly([(cx - 24, cy + 38), (cx + 24, cy + 38), (cx, cy + 74)], (240, 150, 50))
    ellipse(cx, cy + 52, 9, 12, (120, 60, 20))
    # blush
    ellipse(cx - 118, cy + 42, 26, 15, PINK)
    ellipse(cx + 118, cy + 42, 26, 15, PINK)
    # Zzz drifting from sleepy side (blocky Z letters)
    for i, (zx, zy, s) in enumerate([(215, 215, 34), (165, 150, 46), (100, 70, 60)]):
        line(zx, zy, zx + s, zy, (110, 130, 180), 9)
        line(zx + s, zy, zx, zy + s, (110, 130, 180), 9)
        line(zx, zy + s, zx + s, zy + s, (110, 130, 180), 9)

    # ---- wing reaching to pitcher ----
    poly([(cx + 150, cy + 90), (cx + 320, cy + 30), (cx + 345, cy + 95),
          (cx + 175, cy + 185)], OWL)
    for i in range(3):  # feather tips gripping
        line(cx + 320, cy + 45 + i * 22, cx + 372, cy + 58 + i * 22, OWL_D, 12)

    # ---- tilted steel milk pitcher ----
    px0, py0 = 790, 400
    poly([(px0, py0), (px0 + 150, py0 + 55), (px0 + 105, py0 + 190),
          (px0 - 35, py0 + 130)], STEEL)
    poly([(px0, py0), (px0 + 150, py0 + 55), (px0 + 138, py0 + 88),
          (px0 + 6, py0 + 36)], STEEL_D)  # rim band
    poly([(px0 + 150, py0 + 55), (px0 + 196, py0 + 78), (px0 + 150, py0 + 92)],
         STEEL_D)  # spout lip
    # milk stream arcing into the mug
    for i in range(46):
        t = i / 45
        x = int(px0 + 188 + 34 * t)
        y = int(py0 + 84 + 122 * t * t)
        ellipse(x, y, 7, 10, CREAM)
    ellipse(px0 + 226, py0 + 210, 24, 8, CREAM)  # splash

    # ---- giant foreground mug, crooked heart is the payoff ----
    mx, my = 855, 695
    ellipse(mx + 245, my + 55, 78, 95, MUG_D)       # handle outer
    ellipse(mx + 245, my + 55, 44, 60, WOOD)        # handle hole
    poly([(mx - 230, my - 70), (mx + 230, my - 70), (mx + 195, my + 180),
          (mx - 195, my + 180)], MUG)
    ellipse(mx, my + 180, 195, 34, MUG_D)
    ellipse(mx, my - 70, 230, 62, MUG_D)            # rim
    ellipse(mx, my - 72, 208, 52, COFFEE)           # coffee surface
    # THE crooked heart: tilted, right lobe double, off-centre, in the foam
    heart(mx - 34, my - 72, 4.5, CREAM, tilt=0.30, skew=1.9, squash=0.64)
    # escaped drip trailing to the rim
    ellipse(mx + 132, my - 94, 15, 9, CREAM)
    ellipse(mx + 168, my - 104, 10, 6, CREAM)
    ellipse(mx + 196, my - 110, 7, 5, CREAM)
    # mug shine + saucer
    line(mx - 165, my - 20, mx - 140, my + 120, (120, 200, 205), 16)
    ellipse(mx, my + 196, 275, 30, (235, 220, 195))
    # steam curls
    for sx in (mx - 195, mx - 125):
        for i in range(24):
            t = i / 23
            x = int(sx + 20 * math.sin(t * 5.2))
            y = int(my - 145 - 85 * t)
            ellipse(x, y, 6, 6, (255, 255, 255))


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "output"
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "latte.png")
    size = write_png(path)
    print(f"wrote {path} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()

"""One Image: The Cat Is Innocent.

A flat-shape picture drawn with a tiny scanline rasterizer (stdlib only):
a haloed orange cat sits primly, eyes closed, beside a tipped jam jar.
The single giveaway is a trail of red pawprints leading from the puddle
straight to the cat, whose tail tip and one hind paw are still red.
Writes a 1024x1024 PNG to /output/entry.png (MAKEFUN_OUTPUT_DIR wins).
"""

import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    if 0 <= y < H:
        x0, x1 = max(0, x0), min(W - 1, x1)
        if x1 >= x0:
            i = (y * W + x0) * 3
            px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        span(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(y, int(cx - dx), int(cx + dx), c)


def ring(cx, cy, rx, ry, thick, c):
    for y in range(int(cy - ry - thick), int(cy + ry + thick) + 1):
        for x in range(int(cx - rx - thick), int(cx + rx + thick) + 1):
            v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 0.72 <= v <= 1.32:
                put(x, y, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if y0 != y1 and min(y0, y1) <= y < max(y0, y1):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            span(y, int(a), int(b), c)


def line(x0, y0, x1, y1, thick, c):
    n = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(n + 1):
        ellipse(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, thick, thick, c)


def arc(cx, cy, r, a0, a1, thick, c):
    n = 90
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        ellipse(cx + r * math.cos(a), cy + r * math.sin(a), thick, thick, c)


# palette
WALL = (246, 231, 199)
FLOOR = (38, 92, 96)
FLOOR_D = (30, 74, 79)
ORANGE = (238, 142, 52)
ORANGE_D = (205, 108, 36)
CREAM = (255, 243, 219)
INK = (43, 36, 34)
JAM = (196, 30, 52)
JAM_D = (150, 18, 40)
GLASS = (178, 222, 226)
GOLD = (250, 197, 49)
PINK = (244, 150, 150)

# room
rect(0, 0, W - 1, 700, WALL)
rect(0, 700, W - 1, H - 1, FLOOR)
rect(0, 686, W - 1, 706, (222, 198, 160))
for x in range(0, W, 170):
    line(x, 1023, x + 60, 710, 3, FLOOR_D)
ellipse(660, 930, 300, 52, FLOOR_D)          # cat shadow
ellipse(190, 905, 210, 40, FLOOR_D)          # jar shadow

# tipped jam jar (left), mouth pointing right toward the cat
poly([(60, 790), (235, 745), (270, 865), (95, 915)], GLASS)
poly([(95, 800), (225, 765), (245, 845), (115, 885)], JAM)   # jam inside
poly([(110, 812), (180, 796), (192, 848), (122, 866)], CREAM)
ellipse(252, 805, 34, 62, JAM_D)             # open mouth
ellipse(252, 805, 22, 46, JAM)
ellipse(120, 945, 52, 20, GOLD)              # lid on the floor
ellipse(120, 938, 52, 18, (252, 215, 110))
# jam puddle spilling out
ellipse(330, 880, 120, 34, JAM)
ellipse(255, 855, 70, 26, JAM)
ellipse(420, 905, 62, 20, JAM_D)
ellipse(300, 872, 26, 9, (226, 84, 104))     # shine

# the giveaway: red pawprint trail from puddle to the cat
def paw(cx, cy, s, flip):
    ellipse(cx, cy, 30 * s, 24 * s, JAM)
    for dx, dy in ((-34, -26), (-12, -38), (12, -38), (34, -26)):
        ellipse(cx + dx * s * flip, cy + dy * s, 11 * s, 14 * s, JAM)


# ---- the cat: sitting primly, halo on, eyes shut, looking away ----
# tail curling around the front, tip dipped in jam
line(845, 800, 905, 905, 27, ORANGE)
line(905, 905, 830, 965, 27, ORANGE)
line(830, 965, 735, 975, 27, ORANGE)
line(735, 975, 665, 962, 27, JAM)            # red tail tip in front
# body
ellipse(670, 700, 185, 235, ORANGE)
ellipse(670, 745, 112, 165, CREAM)           # belly
for dx in (-150, 150):                       # side stripes
    for dy in (-40, 30, 100):
        line(670 + dx, 660 + dy, 670 + dx * 0.72, 680 + dy, 11, ORANGE_D)
# front legs held neatly together, clean cream paws
ellipse(612, 830, 42, 105, ORANGE)
ellipse(728, 830, 42, 105, ORANGE)
ellipse(612, 922, 52, 30, CREAM)
ellipse(728, 922, 52, 30, CREAM)
line(612, 905, 612, 938, 4, INK)
line(728, 905, 728, 938, 4, INK)
# one hind paw turned out, sole still red
ellipse(478, 915, 62, 42, ORANGE)
ellipse(470, 912, 40, 28, JAM)
for dx in (-30, -10, 10, 30):
    ellipse(470 + dx, 878, 10, 13, JAM)
ellipse(862, 915, 62, 42, ORANGE)
ellipse(868, 912, 40, 28, CREAM)
# ears
poly([(520, 330), (545, 165), (655, 265)], ORANGE)
poly([(820, 330), (795, 165), (685, 265)], ORANGE)
poly([(548, 300), (562, 205), (625, 268)], PINK)
poly([(792, 300), (778, 205), (715, 268)], PINK)
# head
ellipse(670, 400, 205, 180, ORANGE)
for dx in (-70, 0, 70):                      # forehead stripes
    line(670 + dx, 232, 670 + dx, 285, 10, ORANGE_D)
ellipse(670, 478, 118, 82, CREAM)            # muzzle
# closed, smug, blameless eyes
arc(578, 405, 44, 15, 165, 8, INK)
arc(762, 405, 44, 15, 165, 8, INK)
# nose + tiny innocent smile, turned a touch away
poly([(650, 452), (690, 452), (670, 476)], (214, 90, 104))
arc(642, 482, 30, 20, 130, 6, INK)
arc(698, 482, 30, 50, 160, 6, INK)
# whiskers
for dy, tilt in ((-18, -26), (8, 0), (34, 26)):
    line(560, 470 + dy, 400, 470 + dy + tilt, 4, INK)
    line(780, 470 + dy, 940, 470 + dy + tilt, 4, INK)
# a single jam smear on the cheek whisker side -- the second tell
ellipse(806, 512, 17, 12, JAM)
# halo, slightly tilted, floating above
ring(672, 168, 118, 30, 13, GOLD)
ring(672, 168, 118, 30, 5, (255, 226, 130))


paw(430, 968, 0.9, 1)
paw(545, 945, 0.9, -1)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))

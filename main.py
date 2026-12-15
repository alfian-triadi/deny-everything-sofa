#!/usr/bin/env python3
"""Editorial cartoon: a golden retriever denying everything.

Draws one square picture: the dog sits proudly in the crater of a sofa
cushion that has exploded, fluff everywhere, wearing the calm of a dog
who is certain nothing happened. Writes /output/entry.png (1024x1024).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample, then downscale for clean ink lines
W = 1024 * S
INK = (34, 48, 58)
WALL = (243, 229, 207)
FLOOR = (185, 122, 78)
FLOOR_LINE = (160, 100, 60)
TEAL = (23, 126, 118)
TEAL_D = (15, 90, 84)
TEAL_L = (42, 157, 143)
CRATER = (16, 52, 50)
GOLD = (233, 161, 59)
GOLD_D = (201, 123, 30)
EAR = (185, 106, 23)
CREAM = (251, 227, 185)
FLUFF = (255, 255, 255)
FLUFF_SH = (216, 228, 236)
RED = (214, 69, 65)

img = Image.new("RGB", (W, W), WALL)
d = ImageDraw.Draw(img, "RGBA")
rng = random.Random(7)


def b(box):
    return [v * S for v in box]


def pts(p):
    return [(x * S, y * S) for x, y in p]


def ell(box, fill, outline=INK, width=5):
    d.ellipse(b(box), fill=fill, outline=outline, width=width * S)


def rrect(box, r, fill, outline=INK, width=5):
    d.rounded_rectangle(b(box), radius=r * S, fill=fill, outline=outline,
                        width=width * S)


def poly(p, fill, outline=INK, width=5):
    d.polygon(pts(p), fill=fill)
    if outline:
        d.line(pts(p + [p[0]]), fill=outline, width=width * S, joint="curve")


def line(p, fill=INK, width=5):
    d.line(pts(p), fill=fill, width=width * S, joint="curve")


def arc(box, a0, a1, fill=INK, width=5):
    d.arc(b(box), a0, a1, fill=fill, width=width * S)


def puff(cx, cy, r, outline=True):
    """One cloud of cushion stuffing: overlapping white lobes."""
    for dx, dy, rr in [(0, 0, 1.0), (-0.62, 0.18, 0.66), (0.62, 0.16, 0.7),
                       (-0.3, -0.42, 0.62), (0.34, -0.4, 0.6), (0, 0.34, 0.72)]:
        x, y, rad = cx + dx * r, cy + dy * r, rr * r
        ell([x - rad, y - rad, x + rad, y + rad], FLUFF,
            outline=FLUFF_SH if outline else None, width=3)
    arc([cx - r * 0.45, cy - r * 0.1, cx + r * 0.1, cy + r * 0.55], 20, 160,
        fill=FLUFF_SH, width=3)


def drift(cx, cy, r, n=7):
    for i in range(n):
        puff(cx + rng.uniform(-r, r), cy + rng.uniform(-r * 0.28, r * 0.28),
             rng.uniform(r * 0.24, r * 0.4))


# ---- room -------------------------------------------------------------
d.rectangle(b([0, 735, 1024, 1024]), fill=FLOOR)
line([(0, 735), (1024, 735)], width=6)
for x in range(60, 1024, 150):
    line([(x, 1024), (x + 90, 735)], fill=FLOOR_LINE, width=4)

# crooked picture frame, knocked askew by the blast
frame = Image.new("RGBA", (260 * S, 200 * S), (0, 0, 0, 0))
fd = ImageDraw.Draw(frame)
fd.rounded_rectangle([6 * S, 6 * S, 254 * S, 194 * S], radius=8 * S,
                     fill=(120, 82, 50), outline=INK, width=5 * S)
fd.rectangle([28 * S, 28 * S, 232 * S, 172 * S], fill=(250, 244, 228),
             outline=INK, width=4 * S)
# little bone portrait inside
for cx, cy in [(88, 78), (88, 122), (172, 78), (172, 122)]:
    fd.ellipse([(cx - 24) * S, (cy - 24) * S, (cx + 24) * S, (cy + 24) * S],
               fill=CREAM, outline=INK, width=4 * S)
fd.rounded_rectangle([88 * S, 82 * S, 172 * S, 118 * S], radius=16 * S,
                     fill=CREAM, outline=INK, width=4 * S)
img.paste(frame.rotate(11, resample=Image.BICUBIC, expand=True),
          (52 * S, 46 * S),
          frame.rotate(11, resample=Image.BICUBIC, expand=True))

# ---- sofa -------------------------------------------------------------
ell([90, 790, 934, 880], (0, 0, 0, 55), outline=None)  # ground shadow
rrect([112, 298, 912, 650], 64, TEAL_D)                # backrest shell
rrect([148, 330, 398, 572], 42, TEAL_L)                # left back cushion
rrect([626, 330, 876, 572], 42, TEAL_L)                # right back cushion
line([(178, 362), (368, 362)], fill=TEAL_D, width=4)   # cushion seams
line([(656, 362), (846, 362)], fill=TEAL_D, width=4)
# middle back cushion: slumped, one corner torn open with fluff escaping
poly([(404, 344), (620, 330), (632, 566), (392, 572)], TEAL)
puff(612, 340, 34)
puff(560, 322, 24)
rrect([104, 596, 920, 812], 40, TEAL_D)                # seat base
rrect([196, 584, 404, 706], 34, TEAL_L)                # left seat cushion
poly([(622, 592), (830, 578), (842, 700), (634, 712)], TEAL_L)  # right, tilted
for x in (300, 730):                                   # cushion buttons
    ell([x - 9, 636, x + 9, 654], TEAL_D, width=3)

# ---- the exploded middle cushion --------------------------------------
cx, cy = 512, 668
jagged = []
for i in range(28):
    a = i / 28 * 2 * math.pi
    rr = 1.0 if i % 2 == 0 else 0.8
    jagged.append((cx + math.cos(a) * 196 * rr, cy + math.sin(a) * 92 * rr))
poly(jagged, TEAL)                                     # torn fabric rim
ell([cx - 168, cy - 74, cx + 168, cy + 74], CRATER, width=6)  # the crater
# fabric flaps curling outward, stitching showing
for p in [[(356, 626), (292, 566), (392, 584)],
          [(668, 626), (736, 560), (636, 582)],
          [(430, 736), (392, 806), (492, 756)],
          [(596, 736), (640, 808), (536, 756)]]:
    poly(p, TEAL_L)
# a sprung coil spring boinging out of the wreckage
spring = [(338 + (17 if i % 2 else -17), 652 - i * 18) for i in range(7)]
line(spring, fill=(110, 120, 128), width=6)
# the cushion's care tag, hanging by a thread
line([(676, 700), (700, 748)], width=3)
rrect([676, 748, 730, 800], 6, (250, 248, 240), width=4)
line([(686, 766), (720, 766)], fill=(150, 150, 150), width=3)
line([(686, 782), (712, 782)], fill=(150, 150, 150), width=3)

# fluff erupting around the crater rim, behind the dog
for x, y, r in [(352, 640, 46), (392, 596, 40), (632, 596, 42),
                (674, 642, 48), (330, 700, 44), (696, 702, 46)]:
    puff(x, y, r)

# ---- the dog, planted proudly in the middle of it ----------------------
# tail plume sticking out to the right, wagging despite everything
tail = Image.new("RGBA", (240 * S, 130 * S), (0, 0, 0, 0))
td = ImageDraw.Draw(tail)
td.ellipse([6 * S, 30 * S, 234 * S, 104 * S], fill=GOLD, outline=INK,
           width=5 * S)
td.ellipse([168 * S, 38 * S, 234 * S, 96 * S], fill=CREAM)
for yy in (52, 70, 86):
    td.line([(50 * S, yy * S), (190 * S, (yy - 8) * S)], fill=GOLD_D,
            width=4 * S)
tail = tail.rotate(32, resample=Image.BICUBIC, expand=True)
img.paste(tail, (612 * S, 556 * S), tail)
arc([716, 552, 826, 652], -75, 35, width=6)
arc([742, 528, 878, 660], -75, 35, width=6)
# haunches spread wide in the crater
ell([356, 612, 520, 772], GOLD)
ell([504, 612, 668, 772], GOLD)
# upright body, chest out
poly([(428, 452), (596, 452), (640, 700), (384, 700)], GOLD)
ell([384, 560, 640, 740], GOLD, outline=None)
line([(428, 452), (392, 660)], width=5)
line([(596, 452), (632, 660)], width=5)
ell([446, 478, 578, 700], CREAM, outline=None)         # cream chest
# front legs planted straight down, paws on the fluff
for x in (448, 522):
    rrect([x, 596, x + 54, 752], 24, (222, 145, 45))
    ell([x - 8, 724, x + 62, 772], (222, 145, 45))               # paw
    line([(x + 18, 752), (x + 18, 770)], width=4)      # toes
    line([(x + 36, 752), (x + 36, 770)], width=4)
# red collar with a tag
poly([(440, 448), (584, 448), (576, 486), (448, 486)], RED)
ell([496, 478, 530, 512], (246, 196, 69), width=4)

# ears: long, floppy, darker gold, drawn behind the head
for box in ([372, 268, 466, 486], [558, 268, 652, 486]):
    ell(box, EAR)
    arc([box[0] + 22, box[1] + 40, box[2] - 22, box[3] - 30], 90, 270,
        fill=GOLD_D, width=5)
# head held high
ell([402, 222, 622, 470], GOLD)
ell([452, 344, 572, 466], CREAM, outline=None)         # muzzle
ell([478, 356, 546, 404], (58, 44, 40), width=4)      # nose
ell([492, 362, 516, 380], (255, 255, 255, 160), outline=None)
line([(512, 404), (512, 424)], width=5)
# the denial: one flat, unimpressed mouth line
line([(468, 438), (556, 438)], width=7)
line([(468, 438), (458, 430)], width=6)
line([(556, 438), (566, 430)], width=6)
# half-lidded eyes, pupils slid sideways, avoiding all eye contact
for x in (462, 540):
    ell([x - 30, 306, x + 30, 348], (255, 255, 255), width=5)
    ell([x - 26, 312, x - 2, 344], INK, outline=None)  # pupil, far left
    poly([(x - 32, 300), (x + 32, 300), (x + 32, 318), (x - 32, 326)], GOLD,
         outline=None)                                  # heavy lid
    line([(x - 32, 322), (x + 32, 316)], width=6)      # lid line
# brows: one raised in innocence, one flat
arc([424, 262, 500, 306], 200, 335, width=8)
line([(516, 292), (586, 288)], width=8)
# a tuft of fluff worn like a hat, and one blob on an ear
puff(512, 222, 40)
puff(560, 240, 26)
puff(404, 430, 26)

# ---- armrests in front, fluff settled on top ---------------------------
rrect([66, 478, 212, 806], 58, TEAL)
rrect([812, 478, 958, 806], 58, TEAL)
arc([92, 504, 186, 610], 180, 360, fill=TEAL_D, width=5)
arc([838, 504, 932, 610], 180, 360, fill=TEAL_D, width=5)
puff(140, 486, 36)
puff(884, 486, 38)
puff(838, 522, 24)
for x in (150, 874):                                   # little wooden feet
    poly([(x - 20, 806), (x + 20, 806), (x + 12, 852), (x - 12, 852)],
         (120, 82, 50))

# ---- fluff everywhere ---------------------------------------------------
# the sprung spring, boinging clear of the wreckage on the left
line([(330 + (16 if i % 2 else -16), 664 - i * 19) for i in range(8)],
     fill=(110, 120, 128), width=6)
drift(512, 840, 135, n=8)                              # drift at the base
# front paws planted proudly on top of the fluff
for x in (440, 514):
    puff(x + 36, 786, 30)
    ell([x, 742, x + 72, 792], (222, 145, 45))
    line([(x + 24, 766), (x + 24, 786)], width=4)
    line([(x + 48, 766), (x + 48, 786)], width=4)
drift(150, 918, 115, n=7)
drift(880, 922, 115, n=7)
drift(512, 966, 170, n=6)
for x, y, r in [(250, 210, 30), (760, 300, 26), (300, 430, 24),
                (726, 452, 22), (176, 640, 26), (856, 656, 24),
                (420, 140, 22), (640, 150, 18)]:
    puff(x, y, r)                                      # still floating down
for x, y in [(330, 300), (700, 220), (240, 540), (790, 560), (512, 120)]:
    ell([x - 6, y - 6, x + 6, y + 6], FLUFF_SH, outline=None)

# ---- speech bubble --------------------------------------------------------
poly([(664, 204), (606, 282), (724, 220)], FLUFF)      # tail toward the dog
rrect([604, 62, 984, 222], 54, FLUFF, width=6)
try:
    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 43 * S)
except OSError:
    font = ImageFont.load_default(size=43 * S)
d.text((794 * S, 142 * S), "What cushion?", font=font, fill=INK,
       anchor="mm")

os.makedirs("/output", exist_ok=True)
out = img.resize((1024, 1024), Image.LANCZOS)
out.save("/output/entry.png", optimize=True)
print("wrote /output/entry.png", out.size)

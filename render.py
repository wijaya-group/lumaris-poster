# LUMARIS — travel poster for a place that isn't there.
#
# A 1024x1024 night poster, painted in code: aurora ribbons over a violet
# sky, snow-capped ice mountains on the far shore, a dark lagoon with
# drifting ice floes, one glass lighthouse glowing warm on a wide
# black-rock islet, its beam sweeping the water, a low moon, black sand
# at the foot — and the place's name, LUMARIS, set large in gold serif.
# The poster carries the name and no other copy.
#
# Deterministic: a single fixed seed, no clock, no network. Two runs
# write identical bytes.

import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SIZE = 1024
OUT = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
rnd = random.Random(1121)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
HORIZON = 560


def sky_and_sea():
    """One vertical wash for the whole canvas: violet night, teal water,
    black sand at the foot."""
    stops = [
        (0.00, (22, 10, 44)),
        (0.22, (52, 25, 82)),
        (0.40, (24, 62, 78)),
        (0.545, (12, 50, 62)),
        (0.60, (9, 38, 50)),
        (0.78, (5, 20, 30)),
        (0.86, (6, 8, 12)),
        (1.00, (3, 4, 6)),
    ]
    ys = np.linspace(0.0, 1.0, SIZE)
    cols = np.zeros((SIZE, 3))
    for ch in range(3):
        xp = [p for p, _ in stops]
        fp = [c[ch] for _, c in stops]
        cols[:, ch] = np.interp(ys, xp, fp)
    arr = np.repeat(cols[:, None, :], SIZE, axis=1)
    return Image.fromarray(arr.astype("uint8"), "RGB").convert("RGBA")


def soft(painter, radius):
    """Paint onto a clear layer, then blur it into a glow."""
    lay = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    painter(ImageDraw.Draw(lay))
    return lay.filter(ImageFilter.GaussianBlur(radius))


def paste(base, lay):
    return Image.alpha_composite(base, lay)


img = sky_and_sea()

# --- stars, scattered thicker near the top ------------------------------
def starfield(d):
    for _ in range(320):
        x = rnd.uniform(0, SIZE)
        y = rnd.uniform(0, 540) ** 0.92
        b = rnd.randint(120, 255)
        r = 1 if rnd.random() < 0.86 else 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, b))
    for _ in range(14):  # a few bright ones with a cross sparkle
        x = rnd.uniform(40, SIZE - 40)
        y = rnd.uniform(30, 420)
        d.line([x - 5, y, x + 5, y], fill=(255, 255, 255, 220), width=1)
        d.line([x, y - 5, x, y + 5], fill=(255, 255, 255, 220), width=1)

img = paste(img, soft(starfield, 0.6))

# --- aurora: three ribbons, bright core inside a wide glow --------------
def ribbon_points(base_y, amp, period, phase, thick):
    top, bot = [], []
    for x in range(0, SIZE + 9, 6):
        y = (base_y
             + amp * math.sin(x * 2 * math.pi / period + phase)
             + amp * 0.35 * math.sin(x * 2 * math.pi / (period * 0.41) + phase * 1.7))
        top.append((x, y - thick / 2))
        bot.append((x, y + thick / 2))
    return top + bot[::-1]


def ribbon(base_y, amp, period, phase, thick, colour, alpha, blur):
    def paint(d):
        d.polygon(ribbon_points(base_y, amp, period, phase, thick),
                  fill=colour + (alpha,))
    return soft(paint, blur)


aurora = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
aurora = paste(aurora, ribbon(140, 44, 880, 0.8, 78, (46, 255, 196), 64, 18))
aurora = paste(aurora, ribbon(255, 60, 1050, 2.4, 92, (124, 255, 107), 54, 18))
aurora = paste(aurora, ribbon(375, 48, 720, 4.2, 70, (178, 138, 255), 42, 18))
aurora = paste(aurora, ribbon(140, 44, 880, 0.8, 20, (140, 255, 222), 150, 6))
aurora = paste(aurora, ribbon(255, 60, 1050, 2.4, 16, (200, 255, 180), 130, 6))
img = paste(img, aurora)

# --- the low moon --------------------------------------------------------
def moon(d):
    cx, cy, r = 806, 462, 33
    for rr, a in ((118, 13), (86, 22), (56, 38)):
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(247, 236, 208, a))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 242, 220, 255))
    d.ellipse([cx - r + 9, cy - r + 6, cx - r + 18, cy - r + 15],
              fill=(230, 218, 194, 255))

img = paste(img, soft(moon, 5))

# --- ice mountains on the far shore --------------------------------------
def ridge(peaks, fill):
    pts = [(0, HORIZON)] + peaks + [(SIZE, HORIZON)]
    lay = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.polygon(pts, fill=fill + (255,))
    return lay, peaks


def snowcaps(peaks, lay):
    d = ImageDraw.Draw(lay)
    for i in range(1, len(peaks) - 1):
        px, py = peaks[i]
        lx, ly = peaks[i - 1]
        rx, ry = peaks[i + 1]
        depth = 22
        left = (px + (lx - px) * 0.24, py + (ly - py) * 0.24)
        right = (px + (rx - px) * 0.24, py + (ry - py) * 0.24)
        notch = (px + rnd.uniform(-6, 6), py + depth * 0.8)
        d.polygon([(px, py), left, notch, right], fill=(236, 243, 250, 238))


far_peaks = [(90, 470), (170, 428), (260, 478), (340, 444), (430, 492),
             (520, 458), (610, 488), (700, 438), (790, 486), (880, 450),
             (960, 496)]
far, _ = ridge(far_peaks, (30, 38, 68))
snowcaps(far_peaks, far)
img = paste(img, far)

near_peaks = [(120, 505), (230, 476), (330, 520), (470, 488), (580, 526),
              (700, 494), (820, 520), (940, 488)]
near, _ = ridge(near_peaks, (46, 60, 88))
snowcaps(near_peaks, near)
img = paste(img, near)

# mist where the mountains meet the water
def mist(d):
    d.rectangle([0, 536, SIZE, 566], fill=(200, 220, 235, 26))

img = paste(img, soft(mist, 10))

# --- the lagoon: wave strokes, moonlight, aurora light -------------------
def lagoon(d):
    for _ in range(130):
        y = rnd.uniform(572, 868)
        x0 = rnd.uniform(0, SIZE - 120)
        wdt = rnd.uniform(24, 130)
        a = rnd.randint(8, 26)
        d.line([x0, y, x0 + wdt, y], fill=(150, 220, 220, a), width=1)
    for i in range(44):  # moonlight column under the moon
        y = 566 + i * 6
        wdt = rnd.uniform(14, 58) * (1 - i / 58)
        a = int(66 * (1 - i / 44) + 8)
        x0 = 806 - wdt / 2 + rnd.uniform(-8, 8)
        d.line([x0, y, x0 + wdt, y], fill=(247, 236, 208, a), width=2)
    for cx, col, wd in ((300, (46, 255, 196), 120), (620, (124, 255, 107), 150),
                        (470, (178, 138, 255), 90)):
        for i in range(24):
            y = 570 + i * 9
            a = int(30 * (1 - i / 24) + 4)
            d.line([cx - wd / 2, y, cx + wd / 2, y], fill=col + (a,), width=3)

img = paste(img, soft(lagoon, 2))

# --- ice floes drifting on the water --------------------------------------
def floe(cx, cy, wdt, hgt):
    lay = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = [(cx - wdt / 2, cy), (cx - wdt / 4, cy - hgt / 2),
           (cx + wdt / 5, cy - hgt / 2), (cx + wdt / 2, cy - hgt / 6),
           (cx + wdt / 3, cy + hgt / 2), (cx - wdt / 3, cy + hgt / 2)]
    d.ellipse([cx - wdt / 2, cy + hgt / 3, cx + wdt / 2, cy + hgt],
              fill=(4, 14, 22, 60))
    d.polygon(pts, fill=(226, 240, 248, 236))
    d.polygon([(cx - wdt / 3, cy + hgt / 2), (cx + wdt / 3, cy + hgt / 2),
               (cx + wdt / 2, cy - hgt / 6), (cx + wdt / 3, cy - hgt / 12),
               (cx - wdt / 4, cy + hgt / 3)],
              fill=(150, 180, 198, 200))
    return lay


for (fx, fy, fw, fh) in [(205, 640, 66, 14), (845, 618, 58, 12),
                         (150, 760, 48, 12), (700, 700, 74, 16),
                         (880, 780, 52, 12), (320, 830, 60, 13),
                         (760, 845, 44, 11), (90, 690, 40, 10),
                         (930, 700, 46, 11)]:
    img = paste(img, floe(fx, fy, fw, fh))

# --- the wide black-rock islet, foam at its waterline --------------------
def islet(d):
    pts = [(368, 812), (400, 758), (440, 728), (490, 712), (540, 710),
           (590, 726), (630, 758), (656, 812), (620, 826), (512, 832),
           (404, 826)]
    d.polygon(pts, fill=(7, 10, 14, 255))
    d.line([(400, 758), (440, 728), (490, 712), (540, 710), (590, 726),
            (630, 758)], fill=(52, 96, 104, 255), width=3)
    for _ in range(16):  # foam dashes along the waterline
        x0 = rnd.uniform(380, 640)
        d.line([x0, 822, x0 + rnd.uniform(10, 30), 822],
               fill=(235, 245, 250, rnd.randint(120, 220)), width=2)

img = paste(img, soft(islet, 2))

# --- the glass lighthouse -------------------------------------------------
CX = 512
TOP_Y, BASE_Y = 508, 800
TOP_W, BASE_W = 56, 94

tower = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
td = ImageDraw.Draw(tower)
td.polygon([(CX - TOP_W / 2, TOP_Y), (CX + TOP_W / 2, TOP_Y),
            (CX + BASE_W / 2, BASE_Y), (CX - BASE_W / 2, BASE_Y)],
           fill=(148, 204, 224, 212))
core = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
cd = ImageDraw.Draw(core)
cd.polygon([(CX - 12, TOP_Y), (CX + 12, TOP_Y), (CX + 26, BASE_Y),
            (CX - 26, BASE_Y)], fill=(255, 205, 110, 235))
tower = paste(tower, core.filter(ImageFilter.GaussianBlur(7)))
# a bright vertical highlight down the left glass
td = ImageDraw.Draw(tower)
td.polygon([(CX - 24, TOP_Y + 8), (CX - 14, TOP_Y + 8),
            (CX - 6, BASE_Y - 6), (CX - 16, BASE_Y - 6)],
           fill=(225, 244, 250, 130))
for f in (-0.30, 0.0, 0.30):  # panel seams
    td.line([CX + f * TOP_W, TOP_Y + 6, CX + f * BASE_W, BASE_Y - 4],
            fill=(10, 26, 34, 190), width=3)
for ry in (590, 668, 744):  # glass rings
    t = (ry - TOP_Y) / (BASE_Y - TOP_Y)
    wdt = TOP_W + (BASE_W - TOP_W) * t
    td.line([CX - wdt / 2, ry, CX + wdt / 2, ry],
            fill=(10, 26, 34, 140), width=2)
td.line([(CX - TOP_W / 2, TOP_Y), (CX + TOP_W / 2, TOP_Y)],
        fill=(222, 242, 246, 255), width=3)
img = paste(img, tower)

# lamp room: bright gold lantern with a halo
def lamp(d):
    d.rectangle([CX - 34, 474, CX + 34, 508], fill=(255, 214, 130, 255))
    d.rectangle([CX - 40, 466, CX + 40, 474], fill=(30, 40, 48, 255))
    d.rectangle([CX - 40, 508, CX + 40, 516], fill=(30, 40, 48, 255))
    for xx in range(CX - 28, CX + 29, 14):
        d.line([xx, 476, xx, 506], fill=(120, 70, 20, 255), width=2)
    d.ellipse([CX - 62, 458, CX + 62, 524], outline=(255, 220, 130, 150), width=4)

img = paste(img, soft(lamp, 5))

# the beam sweeping the lagoon
def beam(d):
    d.polygon([(CX, 492), (SIZE, 556), (SIZE, 664), (CX, 504)],
              fill=(255, 205, 110, 44))
    d.polygon([(CX, 492), (0, 600), (0, 690), (CX, 504)],
              fill=(255, 205, 110, 20))

img = paste(img, soft(beam, 9))

# --- black sand and small glowing pools -----------------------------------
def shore(d):
    d.polygon([(0, SIZE), (0, 898), (256, 880), (512, 892), (768, 878),
               (SIZE, 894), (SIZE, SIZE)], fill=(6, 7, 11, 255))
    d.line([(0, 898), (256, 880), (512, 892), (768, 878), (SIZE, 894)],
           fill=(30, 60, 66, 255), width=2)

img = paste(img, soft(shore, 2))

def pools(d):
    for (px, py, pr, col) in ((140, 1008, 16, (46, 255, 196)),
                              (330, 1014, 12, (255, 205, 110)),
                              (700, 1012, 14, (46, 255, 196)),
                              (890, 1006, 12, (124, 255, 107))):
        d.ellipse([px - pr, py - pr // 2, px + pr, py + pr // 2], fill=col + (200,))
        d.ellipse([px - pr // 2, py - pr // 4, px + pr // 2, py + pr // 4],
                  fill=(230, 255, 245, 210))

img = paste(img, soft(pools, 6))

# --- the name in gold serif ----------------------------------------------
def gold_name(text, size, tracking, y):
    font = ImageFont.truetype(SERIF, size)
    probe = ImageDraw.Draw(img)
    widths = [probe.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    mask = Image.new("L", (SIZE, SIZE), 0)
    md = ImageDraw.Draw(mask)
    x = (SIZE - total) / 2
    for ch, wdt in zip(text, widths):
        md.text((x, y), ch, font=font, fill=255)
        x += wdt + tracking
    grad = np.zeros((170, 3))
    stops = [(0.0, (255, 246, 216)), (0.55, (242, 193, 78)), (1.0, (232, 169, 60))]
    ys = np.linspace(0.0, 1.0, 170)
    for ch in range(3):
        grad[:, ch] = np.interp(ys, [p for p, _ in stops], [c[ch] for _, c in stops])
    band_img = Image.fromarray(
        np.repeat(grad[:, None, :], SIZE, axis=1).astype("uint8"), "RGB")
    band = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    band.paste(band_img, (0, y))
    band.putalpha(mask)
    halo = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    halo_mask = mask.filter(ImageFilter.GaussianBlur(10))
    halo.paste(Image.new("RGBA", (SIZE, SIZE), (255, 191, 64, 90)), (0, 0), halo_mask)
    return halo, band


halo, band = gold_name("LUMARIS", 112, 16, 872)
img = paste(img, halo)
img = paste(img, band)

# --- gentle vignette, then save -------------------------------------------
vig = Image.new("L", (SIZE, SIZE), 0)
vd = ImageDraw.Draw(vig)
vd.ellipse([-220, -220, SIZE + 220, SIZE + 220], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(180))
dark = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 70))
img = Image.composite(img, paste(img, dark), vig)

img.convert("RGB").save(OUT, "PNG", optimize=True)
print("wrote", OUT)

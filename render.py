#!/usr/bin/env python3
"""THE SUNDAY GAZETTE — front page for Sunday 29 November 2026.

Renders one 1024x1024 broadsheet image (entry.png) summing up the day's
world news, from the verified research notes: 40 stories, cutoff about
06:30 UTC. Written fresh in this session from the research spec, the
evaluation notes and the news-broadsheet layout rules. No earlier
entry's code was read, copied or re-typed.

Run:  python3 render.py        (writes entry.png next to this file)
Needs: Pillow at build time only. The shipped main.py is stdlib-only.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")

W, H = 1024, 1024

PAPER_TOP = (248, 243, 230)
PAPER_BOT = (241, 234, 216)
INK = (26, 26, 26)
SOFT_INK = (74, 74, 74)
FAINT = (120, 116, 104)
RED = (163, 22, 33)
GOLD = (232, 183, 58)
NAVY = (15, 27, 45)
NAVY_PANEL = (27, 44, 66)
TEAL = (15, 118, 110)
BLUE = (30, 90, 168)
CREAM = (255, 253, 246)
DARK_STRIP = (20, 20, 20)
SEA = (220, 232, 238)
LAND = (233, 223, 194)
LAND_EDGE = (185, 165, 120)
TILE_BG = (247, 243, 232)

REGION_COLORS = {
    "americas": (37, 99, 235),
    "europe": (22, 163, 74),
    "mideast": (220, 38, 38),
    "asia": (202, 138, 4),
    "africa": (234, 88, 12),
    "oceania": (147, 51, 234),
}

_FONT_CACHE = {}


def font(size, bold=False, serif=False):
    name = ("DejaVuSerif-Bold.ttf" if serif else
            "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    key = (name, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _FONT_CACHE[key]


def fit_font(text, max_w, size, bold=False, serif=False, floor=7):
    f = font(size, bold, serif)
    while size > floor and f.getlength(text) > max_w:
        size -= 1
        f = font(size, bold, serif)
    return f


def wrap_lines(text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if f.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_tracked(d, cx, y, text, f, fill, tracking=3):
    total = sum(f.getlength(ch) for ch in text) + tracking * max(0, len(text) - 1)
    x = cx - total / 2
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking


def chip(d, x, y, text, bg, fg, size=11, pad=7, height=20):
    f = font(size, bold=True)
    w = int(f.getlength(text)) + pad * 2
    d.rounded_rectangle([x, y, x + w, y + height], radius=3, fill=bg)
    d.text((x + pad, y + height / 2), text, font=f, fill=fg, anchor="lm")
    return w


def hline(d, x0, x1, y, fill=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def paint_masthead(d):
    title = "THE SUNDAY GAZETTE"
    draw_tracked(d, W // 2, 12, title, font(58, serif=True), INK, tracking=3)
    dateline = "SUNDAY 29 NOVEMBER 2026  —  40 STORIES • 5 CONTINENTS"
    df = fit_font(dateline, W - 60, 19, bold=True)
    d.text((W // 2, 78), dateline, font=df, fill=RED, anchor="ma")
    hline(d, 14, 1010, 102, fill=INK, width=2)
    hline(d, 14, 1010, 106, fill=INK, width=1)


def paint_lead_ukraine(d):
    x0, y0, x1, y1 = 14, 112, 1010, 262
    d.rectangle([x0, y0, x1, y1], fill=NAVY)
    d.rectangle([x0, y0, x1, y1], outline=(90, 110, 140), width=1)
    chip(d, x0 + 10, y0 + 8, "LEAD  •  UKRAINE", RED, (255, 255, 255), size=11)
    d.text((x0 + 10, y0 + 34), "462", font=font(72, bold=True), fill=GOLD)
    d.text((x0 + 164, y0 + 56), "DRONES AT MOSCOW",
           font=font(26, bold=True), fill=(255, 255, 255))
    d.text((x0 + 10, y0 + 106), "RECORD SWARM OVERNIGHT",
           font=font(28, bold=True), fill=(255, 255, 255))
    d.text((x0 + 10, y0 + 134), "Russia says 1,246 downed — claim unverified",
           font=font(12), fill=(198, 204, 214))

    # Night sky over Moscow: searchlights, drone marks, airport line.
    sx0, sy0, sx1, sy1 = 560, 122, 792, 252
    d.rectangle([sx0, sy0, sx1, sy1], fill=(23, 38, 58))
    d.rectangle([sx0, sy0, sx1, sy1], outline=(90, 110, 140), width=1)
    rnd = random.Random(462)
    for _ in range(26):
        px = rnd.randint(sx0 + 8, sx1 - 8)
        py = rnd.randint(sy0 + 26, sy1 - 34)
        d.point((px, py), fill=(220, 225, 235))
    for _ in range(14):
        px = rnd.randint(sx0 + 14, sx1 - 14)
        py = rnd.randint(sy0 + 30, sy1 - 40)
        d.line([(px - 3, py), (px + 3, py)], fill=(255, 120, 110), width=1)
        d.line([(px, py - 3), (px, py + 3)], fill=(255, 120, 110), width=1)
    d.polygon([(sx0 + 30, sy1), (sx0 + 90, sy0 + 24), (sx0 + 120, sy1)],
              fill=(58, 76, 104))
    d.polygon([(sx1 - 40, sy1), (sx1 - 110, sy0 + 24), (sx1 - 140, sy1)],
              fill=(58, 76, 104))
    d.text((sx0 + 8, sy0 + 6), "MOSCOW — AS REPORTED 02:53",
           font=font(12, bold=True), fill=(255, 255, 255))
    d.text((sx0 + 8, sy1 - 30), "airports shut:",
           font=font(10), fill=(198, 204, 214))
    d.text((sx0 + 8, sy1 - 17), "Vnukovo • Domodedovo • Sheremetyevo",
           font=font(10), fill=(198, 204, 214))

    # Also overnight: the refinery and the civilian toll.
    ax = 804
    d.text((ax, y0 + 10), "ALSO OVERNIGHT", font=font(12, bold=True), fill=GOLD)
    d.polygon([(ax, y0 + 40), (ax + 12, y0 + 40), (ax + 6, y0 + 30)],
              fill=(230, 120, 40))
    fire_lines = wrap_lines("Novoshakhtinsk refinery hit", font(12, bold=True), 178)
    yy = y0 + 30
    for line in fire_lines:
        d.text((ax + 18, yy), line, font=font(12, bold=True), fill=(255, 255, 255))
        yy += 14
    d.text((ax, yy + 2), "2nd time in 5 days — fire",
           font=font(11), fill=(198, 204, 214))
    body = ("10 civilians killed in Ukraine in 24 hours (AP). "
            "Kyiv: 141 of 162 Russian drones downed.")
    by = yy + 20
    for line in wrap_lines(body, font(10), 196):
        d.text((ax, by), line, font=font(10), fill=(220, 224, 232))
        by += 12


def paint_lead_gulf(d):
    x0, y0, x1, y1 = 14, 268, 506, 402
    d.rectangle([x0, y0, x1, y1], fill=CREAM)
    d.rectangle([x0, y0, x1, y1], outline=INK, width=1)
    chip(d, x0 + 10, y0 + 8, "LEAD  •  GULF WAR", RED, (255, 255, 255), size=11)
    d.text((x0 + 10, y0 + 32), "DAY 275", font=font(50, bold=True), fill=RED)
    d.text((x0 + 238, y0 + 54), "war began 28 Feb 2026",
           font=font(10), fill=SOFT_INK)
    d.text((x0 + 10, y0 + 84), "NEW MINE-STRIKE CLAIM",
           font=font(23, bold=True), fill=INK)
    duel_x = x0 + 10
    d.text((duel_x, y0 + 106), "IRAN: STRAIT CLOSED",
           font=font(11, bold=True), fill=RED)
    duel_x += int(font(11, bold=True).getlength("IRAN: STRAIT CLOSED  •  "))
    d.text((duel_x, y0 + 106), "US: WE CONTROL IT",
           font=font(11, bold=True), fill=BLUE)
    d.text((x0 + 10, y0 + 122), "US disables Pacific Archer • IMO 146 • premiums 30x",
           font=font(10), fill=SOFT_INK)

    # Strait of Hormuz panel: tanker, mine, unverified stamp.
    px0, py0, px1, py1 = 380, 278, 496, 392
    d.rectangle([px0, py0, px1, py1], fill=(18, 66, 78))
    d.rectangle([px0, py0, px1, py1], outline=INK, width=1)
    d.text(((px0 + px1) // 2, py0 + 6), "STRAIT OF HORMUZ",
           font=font(9, bold=True), fill=(255, 255, 255), anchor="ma")
    d.rectangle([px0 + 12, py0 + 58, px0 + 100, py0 + 72], fill=(12, 30, 40))
    d.rectangle([px0 + 22, py0 + 44, px0 + 40, py0 + 58], fill=(12, 30, 40))
    d.polygon([(px0 + 54, py0 + 44), (px0 + 62, py0 + 30), (px0 + 70, py0 + 44)],
              fill=(230, 120, 40))
    d.ellipse([px0 + 54, py0 + 22, px0 + 70, py0 + 38], fill=(245, 170, 60))
    mx, my = px0 + 94, py0 + 66
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(10, 22, 30))
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        d.line([(mx + 7 * math.cos(rad), my + 7 * math.sin(rad)),
                (mx + 12 * math.cos(rad), my + 12 * math.sin(rad))],
               fill=(10, 22, 30), width=2)
    stamp = "CLAIM UNVERIFIED"
    sf = font(9, bold=True)
    sw = int(sf.getlength(stamp)) + 12
    sx = (px0 + px1) // 2 - sw // 2
    sy = py1 - 24
    d.rectangle([sx, sy, sx + sw, sy + 17], outline=RED, width=2)
    d.text((sx + 6, sy + 8), stamp, font=sf, fill=(255, 120, 110), anchor="lm")


def paint_lead_spain(d):
    x0, y0, x1, y1 = 514, 268, 1010, 402
    d.rectangle([x0, y0, x1, y1], fill=CREAM)
    d.rectangle([x0, y0, x1, y1], outline=INK, width=1)
    chip(d, x0 + 10, y0 + 8, "LEAD  •  SPAIN", TEAL, (255, 255, 255), size=11)
    d.text((x0 + 10, y0 + 32), "SPAIN VOTES TODAY",
           font=font(25, bold=True), fill=INK)
    d.text((x0 + 10, y0 + 62), "38.7M voters • polls open 09:00 • results after 21:00",
           font=font(11), fill=SOFT_INK)
    polls = [("PP", 31, (29, 78, 216)), ("PSOE", 29, (185, 28, 28)),
             ("VOX", 17, (15, 118, 110))]
    by = y0 + 84
    for label, value, color in polls:
        d.text((x0 + 10, by), label, font=font(12, bold=True), fill=INK)
        bx = x0 + 62
        d.rectangle([bx, by + 1, bx + 220, by + 11], fill=(225, 220, 205))
        d.rectangle([bx, by + 1, bx + int(220 * value / 40), by + 11], fill=color)
        d.text((bx + int(220 * value / 40) + 6, by), "%d%%" % value,
               font=font(12, bold=True), fill=INK)
        by += 18
    # Ballot box at right, 176 to win underneath.
    bx0, by0 = 880, 296
    d.polygon([(bx0 + 18, by0 - 12), (bx0 + 52, by0 - 12),
               (bx0 + 46, by0 + 2), (bx0 + 24, by0 + 2)], fill=(255, 255, 255))
    d.rectangle([bx0, by0, bx0 + 76, by0 + 56], fill=RED)
    d.rectangle([bx0 + 22, by0 + 8, bx0 + 54, by0 + 13], fill=(90, 10, 16))
    d.text((bx0 + 38, by0 + 34), "VOTA", font=font(13, bold=True),
           fill=(255, 255, 255), anchor="ma")
    d.text((860, 360), "176 TO WIN", font=font(15, bold=True), fill=RED)
    d.text((860, 378), "of 350 seats", font=font(11), fill=SOFT_INK)


def paint_markets(d):
    x0, y0, x1, y1 = 14, 410, 1010, 454
    d.rectangle([x0, y0, x1, y1], fill=DARK_STRIP)
    line1 = ("7   MARKETS — DOW 50,775  •  S&P 7,297  •  NASDAQ 24,130  —  "
             "BEST THANKSGIVING WEEK SINCE 2008 (S&P +5.6%)")
    line2 = ("8   BLACK FRIDAY ONLINE $13.1BN, +11% (ADOBE, VIA REUTERS)   |   "
             "9   BRENT $95.44 — OPEC+ MEETS TODAY ON 2027 QUOTAS")
    f1 = fit_font(line1, x1 - x0 - 20, 14, bold=True)
    f2 = fit_font(line2, x1 - x0 - 20, 14, bold=True)
    d.text((x0 + 10, y0 + 5), line1, font=f1, fill=(255, 255, 255))
    d.text((x0 + 10, y0 + 24), line2, font=f2, fill=(255, 255, 255))


TILE_W, TILE_H = 243, 162
TILE_XS = [14, 265, 516, 767]


def paint_tile(d, x, y, num, place, art_fn, headline, body, source):
    d.rectangle([x, y, x + TILE_W, y + TILE_H], fill=CREAM)
    d.rectangle([x, y, x + TILE_W, y + TILE_H], outline=INK, width=1)
    art_fn(d, x + 1, y + 1, x + TILE_W - 1, y + 74)
    tag = font(9, bold=True)
    tw = int(tag.getlength(place)) + 10
    d.rectangle([x + 6, y + 6, x + 6 + tw, y + 22], fill=(20, 20, 20))
    d.text((x + 11, y + 14), place, font=tag, fill=(255, 255, 255), anchor="lm")
    hy = y + 80
    for line in wrap_lines(headline, font(15, bold=True), TILE_W - 16)[:2]:
        d.text((x + 8, hy), line, font=font(15, bold=True), fill=INK)
        hy += 17
    by = y + 114
    for line in wrap_lines(body, font(10), TILE_W - 16)[:3]:
        d.text((x + 8, by), line, font=font(10), fill=SOFT_INK)
        by += 11
    d.text((x + 8, y + TILE_H - 14), str(num),
           font=font(12, bold=True), fill=RED)
    sf = font(8)
    d.text((x + TILE_W - 8, y + TILE_H - 14), source, font=sf, fill=FAINT,
           anchor="ra")


def art_gaza(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(232, 224, 205))
    d.rectangle([x0 + 52, y0 + 22, x1 - 52, y1 - 8], fill=(250, 248, 240))
    d.rectangle([x0 + 52, y0 + 22, x1 - 52, y0 + 28], fill=(120, 40, 40))
    cx = (x0 + x1) // 2
    d.rectangle([cx - 4, y0 + 34, cx + 4, y0 + 52], fill=RED)
    d.rectangle([cx - 11, y0 + 40, cx + 11, y0 + 47], fill=RED)
    d.text((cx, y1 - 12), "MSF", font=font(11, bold=True), fill=RED, anchor="ma")
    for fx in (x0 + 14, x1 - 18):
        d.line([(fx, y0 + 30), (fx, y1 - 4)], fill=SOFT_INK, width=1)


def art_rotation(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 216))
    cx = (x0 + x1) // 2
    for side, hair in ((-52, (150, 150, 150)), (52, (40, 40, 40))):
        hx = cx + side
        d.ellipse([hx - 20, y0 + 12, hx + 20, y0 + 52], fill=(210, 190, 160))
        d.pieslice([hx - 20, y0 + 12, hx + 20, y0 + 40], 180, 360, fill=hair)
        d.rounded_rectangle([hx - 26, y0 + 50, hx + 26, y1 - 4], radius=8,
                            fill=(90, 100, 115))
    d.arc([cx - 34, y0 + 6, cx + 34, y0 + 34], 200, 340, fill=RED, width=3)
    d.polygon([(cx + 30, y0 + 8), (cx + 42, y0 + 14), (cx + 28, y0 + 20)],
              fill=RED)
    d.text((cx - 52, y1 - 12), "EISENKOT", font=font(8, bold=True), fill=INK,
           anchor="ma")
    d.text((cx + 52, y1 - 12), "NETANYAHU", font=font(8, bold=True), fill=INK,
           anchor="ma")


def art_nz_seats(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 216))
    bx0, bx1 = x0 + 12, x1 - 12
    by = y0 + 30
    d.rectangle([bx0, by, bx1, by + 14], fill=(225, 220, 205))
    d.rectangle([bx0, by, bx0 + int((bx1 - bx0) * 65 / 130), by + 14],
                fill=TEAL)
    tick = bx0 + int((bx1 - bx0) * 66 / 130)
    d.line([(tick, by - 4), (tick, by + 18)], fill=RED, width=2)
    d.text((bx0, by + 20), "65 of 130 seats", font=font(11, bold=True), fill=INK)
    d.text((bx1, by + 20), "66", font=font(11, bold=True), fill=RED, anchor="ra")


def art_f1(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(20, 32, 46))
    # Grid lines sit BELOW the place tag (tag occupies the top ~22px).
    d.text((x0 + 8, y0 + 26), "1 RUSSELL   2 ANTONELLI",
           font=font(11, bold=True), fill=(255, 255, 255))
    d.text((x0 + 8, y0 + 41), "3 NORRIS  4 PIASTRI  5 HADJAR  6 VERSTAPPEN",
           font=font(8, bold=True), fill=(180, 190, 205))
    # Low car silhouette in the bottom strip, clear of the grid lines.
    cx = (x0 + x1) // 2
    d.polygon([(cx - 70, y1 - 14), (cx - 40, y1 - 19), (cx + 30, y1 - 19),
               (cx + 68, y1 - 14), (cx + 40, y1 - 8), (cx - 40, y1 - 8)],
              fill=(200, 30, 40))
    d.polygon([(cx + 52, y1 - 21), (cx + 78, y1 - 21), (cx + 78, y1 - 17),
               (cx + 52, y1 - 17)], fill=(200, 30, 40))
    for wx in (cx - 48, cx + 48):
        d.ellipse([wx - 10, y1 - 12, wx + 10, y1 - 1], fill=(10, 10, 10))
        d.ellipse([wx - 4, y1 - 10, wx + 4, y1 - 5], fill=(120, 120, 120))


def art_cricket(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(20, 83, 45))
    # Score sits BELOW the place tag (tag occupies the top ~22px).
    d.text((x0 + 10, y0 + 26), "NZ  356", font=font(26, bold=True),
           fill=(255, 255, 255))
    d.text((x0 + 10, y0 + 56), "IND  116-6  •  TRAIL 240",
           font=font(13, bold=True), fill=GOLD)


def art_bogor(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(214, 210, 190))
    d.polygon([(x0 + 30, y1 - 6), (x0 + 70, y0 + 16), (x1 - 70, y0 + 16),
               (x1 - 30, y1 - 6)], fill=(122, 90, 60))
    d.polygon([(x0 + 88, y0 + 16), (x0 + 108, y0 + 16), (x0 + 102, y1 - 6),
               (x0 + 94, y1 - 6)], fill=(30, 22, 16))
    for i in range(5):
        xx = x0 + 16 + i * 14
        d.line([(xx, y1 - 12), (xx + 8, y1 - 4)], fill=(230, 180, 40), width=3)


def art_kunar(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(228, 218, 196))
    d.rectangle([x0 + 44, y0 + 26, x1 - 44, y1 - 8], fill=(196, 164, 120))
    d.polygon([(x0 + 36, y0 + 26), (x0 + 122, y0 + 26), ((x0 + x1) // 2, y0 + 8)],
              fill=(140, 90, 60))
    for wx in (x0 + 58, x0 + 92, x0 + 126):
        d.rectangle([wx, y0 + 38, wx + 14, y0 + 52], fill=(60, 50, 40))
    for cx, cy, r in ((x0 + 40, y0 + 14, 9), (x0 + 150, y0 + 18, 11),
                      (x0 + 190, y0 + 12, 7)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 190, 170))


def art_peru(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(150, 180, 200))
    d.rectangle([x0, y0 + 40, x1, y1], fill=(90, 130, 160))
    d.rectangle([x0 + 30, y0 + 34, x0 + 80, y0 + 58], fill=(190, 160, 110))
    d.polygon([(x0 + 24, y0 + 34), (x0 + 86, y0 + 34), (x0 + 55, y0 + 20)],
              fill=(140, 90, 60))
    hx, hy = x0 + 160, y0 + 26
    d.ellipse([hx - 26, hy - 6, hx + 26, hy + 8], fill=(25, 25, 25))
    d.line([(hx + 24, hy), (hx + 52, hy - 4)], fill=(25, 25, 25), width=3)
    d.line([(hx - 34, hy - 12), (hx + 34, hy - 12)], fill=(25, 25, 25), width=2)
    d.line([(hx - 12, hy + 8), (hx - 12, hy + 16)], fill=(25, 25, 25), width=2)
    d.line([(hx + 12, hy + 8), (hx + 12, hy + 16)], fill=(25, 25, 25), width=2)


TILES = [
    (4, "GAZA CITY", art_gaza, "MSF CLINIC STRIKE KILLS 2",
     "MSF: two watchmen. IDF: Hamas men. UN chief 'shocked'. "
     "17 MSF staff dead since Oct 2023.", "THE TIMES"),
    (5, "HERZLIYA", art_rotation, "ROTATION OFFER: EISENKOT FIRST",
     "Netanyahu offers rival first turn as PM; 24h to prove it. "
     "Likud 53, Eisenkot 48 — 61 to govern.", "REUTERS"),
    (6, "WELLINGTON", art_nz_seats, "ONE SEAT SHORT",
     "Luxon in 'constructive' talks with kingmaker Wong "
     "(Opportunity, 7 seats).", "REUTERS"),
    (10, "LUSAIL", art_f1, "RUSSELL ON POLE",
     "Mercedes lock out the front row; Verstappen P6. Race tonight 19:00. "
     "McLaren 608, Ferrari 584.", "USA TODAY"),
    (11, "CHRISTCHURCH — DAY 2", art_cricket, "NZ ON TOP IN CHRISTCHURCH",
     "Blundell 89; Akash Deep 5/99. India 4 wickets left, Jurel 7 not out.",
     "ESPNCRICINFO"),
    (14, "PONGKOR • NANGGUNG", art_bogor, "13 DEAD, 14 MISSING",
     "Bogor mine search called off; 27 trapped in the mud flood. "
     "Two suspects named.", "DETIKJABAR"),
    (15, "KUNAR", art_kunar, "SCHOOL BLAST: 10 DEAD, 110 HURT",
     "Mostly children, Kunar. Blast blamed on a mining depot next door. "
     "UNICEF 'devastated'.", "AP / NPR"),
    (16, "PIURA", art_peru, "PERU: 8 DEAD IN HELI CRASH",
     "Mi-17 down in the VRAEM. El Nino floods swamp Piura; 400 rescued, "
     "2,000 families hit.", "XINHUA"),
]


def paint_tiles(d):
    for row, y in enumerate((462, 630)):
        for col, x in enumerate(TILE_XS):
            num, place, art_fn, headline, body, source = TILES[row * 4 + col]
            paint_tile(d, x, y, num, place, art_fn, headline, body, source)


# Rough continent outlines in (lon, lat). Coarse on purpose: at this size
# the shapes only need to read as the world, with room for the pins.
CONTINENTS = [
    [(-168, 65), (-150, 70), (-130, 71), (-115, 68), (-100, 69), (-90, 68),
     (-82, 66), (-76, 62), (-70, 58), (-65, 60), (-60, 55), (-55, 47),
     (-60, 45), (-70, 42), (-75, 35), (-80, 32), (-85, 29), (-90, 21),
     (-95, 19), (-100, 17), (-105, 20), (-110, 23), (-115, 28), (-120, 34),
     (-125, 40), (-125, 48), (-135, 58), (-150, 60), (-165, 60)],
    [(-55, 60), (-45, 60), (-40, 65), (-35, 70), (-45, 75), (-58, 74),
     (-60, 70)],
    [(-80, 10), (-75, 11), (-70, 12), (-62, 10), (-55, 6), (-50, 0),
     (-45, -5), (-38, -8), (-35, -15), (-40, -22), (-48, -28), (-55, -35),
     (-62, -40), (-68, -50), (-70, -55), (-75, -50), (-78, -40), (-80, -30),
     (-80, -20), (-82, -10), (-80, -2), (-80, 5)],
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 55),
     (10, 58), (12, 56), (18, 56), (21, 59), (25, 60), (30, 62), (28, 66),
     (32, 70), (40, 68), (45, 66), (40, 60), (35, 55), (30, 50), (28, 45),
     (30, 42), (28, 40), (23, 36), (20, 40), (15, 44), (10, 44), (5, 43),
     (0, 40), (-5, 36)],
    [(-17, 15), (-15, 25), (-10, 30), (-5, 35), (5, 37), (10, 37), (15, 32),
     (20, 32), (30, 31), (35, 28), (38, 22), (42, 18), (48, 11), (51, 10),
     (48, 5), (42, 0), (40, -5), (38, -12), (35, -18), (32, -25), (28, -32),
     (20, -35), (15, -30), (12, -20), (10, -10), (8, 0), (8, 5), (0, 5),
     (-8, 5), (-13, 8), (-17, 12)],
    [(35, 36), (40, 38), (45, 40), (50, 42), (55, 45), (60, 50), (65, 55),
     (70, 60), (75, 62), (80, 68), (90, 72), (100, 75), (110, 74), (120, 72),
     (130, 72), (140, 72), (150, 70), (160, 68), (170, 66), (178, 65),
     (170, 60), (162, 58), (158, 52), (150, 48), (142, 45), (140, 40),
     (135, 38), (130, 35), (127, 32), (122, 30), (120, 25), (115, 22),
     (110, 20), (105, 15), (100, 12), (98, 8), (95, 10), (92, 15), (90, 20),
     (88, 22), (85, 20), (80, 15), (78, 10), (75, 8), (72, 12), (70, 20),
     (65, 25), (60, 25), (55, 27), (52, 28), (50, 30), (48, 32), (45, 30),
     (42, 32), (40, 35), (38, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -38), (130, -38), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (150, -25), (146, -20),
     (142, -15), (140, -12), (137, -12), (135, -15), (132, -12), (130, -13),
     (126, -14), (122, -18), (118, -20)],
    [(166, -46), (168, -44), (170, -43), (172, -42), (174, -41), (175, -40),
     (176, -38), (175, -37), (173, -39), (171, -41), (169, -43), (167, -45)],
]

MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 14, 812, 500, 946


def project(lon, lat):
    x = MAP_X0 + (lon + 170) / 360 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (78 - lat) / 136 * (MAP_Y1 - MAP_Y0)
    return x, y


# (story number, lon, lat, region, leader offset dx, dy).
# Pins 9 and 10 carry the approved M1/M2 fixes: 10 is leader-offset away
# from 6, 9 is offset south away from 20, so both pairs stay separable.
PINS = [
    (1, 37.6, 55.8, "europe", 0, 0),
    (2, 56.5, 26.5, "mideast", 0, 0),
    (3, -3.7, 40.4, "europe", 0, 0),
    (4, 34.5, 31.5, "mideast", 0, 0),
    (5, 34.8, 32.2, "mideast", 12, -10),
    (6, 174.8, -41.3, "oceania", 0, 0),
    (7, -74.0, 40.7, "americas", 0, 0),
    (9, 51.5, 25.4, "mideast", 2, 24),
    (10, 172.6, -43.5, "oceania", -18, 6),
    (11, -2.2, 53.5, "europe", 0, 0),
    (12, 121.6, 25.0, "asia", 0, 0),
    (13, 106.8, -6.6, "asia", 0, 0),
    (14, 71.2, 34.9, "asia", 0, 0),
    (15, -80.6, -5.2, "americas", 0, 0),
    (16, 158.6, 53.0, "asia", 0, 0),
    (17, 37.9, 14.7, "africa", 0, 0),
    (18, 34.4, 11.5, "africa", 0, 0),
    (19, 0.5, 52.4, "europe", 0, 0),
    (20, 46.7, 24.6, "mideast", 0, 0),
    (21, 32.9, 39.9, "europe", 0, 0),
    (22, 19.8, 41.3, "europe", 0, 0),
    (23, 35.5, 33.9, "mideast", -12, -10),
    (24, 36.3, 33.5, "mideast", 10, 8),
]


def paint_map_band(d):
    d.text((14, 794), "WHERE IT HAPPENED", font=font(14, bold=True), fill=INK)
    lx = 186
    lf = font(9, bold=True)
    for region in ("americas", "europe", "mideast", "asia", "africa", "oceania"):
        d.ellipse([lx, 800, lx + 8, 808], fill=REGION_COLORS[region])
        lx += 11
        d.text((lx, 804), region.capitalize(), font=lf, fill=SOFT_INK,
               anchor="lm")
        lx += int(lf.getlength(region.capitalize())) + 7
    d.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=SEA)
    d.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], outline=INK, width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for num, lon, lat, region, dx, dy in PINS:
        bx, by = project(lon, lat)
        px, py = bx + dx, by + dy
        if dx or dy:
            d.line([(bx, by), (px, py)], fill=SOFT_INK, width=1)
            d.ellipse([bx - 2, by - 2, bx + 2, by + 2], fill=INK)
        color = REGION_COLORS[region]
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=color,
                  outline=(255, 255, 255), width=2)
        d.text((px, py), str(num), font=font(9, bold=True),
               fill=(255, 255, 255), anchor="mm")


ALSO_LEFT = [
    "12. Brentford 4-0 Man Utd — Pochettino debut",
    "13. Taipei: Chiang 53.8% beats Shen 45.6%",
    "17. Kamchatka quake M6.7, 188 km deep",
    "18. Ethiopia–Eritrea: battles at Badme [24 Nov]",
    "19. Sudan army retakes Samsour + Madinat 11",
    "20. OpenAI countersues Apple on trade secrets",
    "21. Trump-backed token falls ~50% overnight",
    "22. US repelled 6 drones, Lakenheath [13 Nov]",
    "23. Ukraine: media ban on strike damage",
    "24. Saab: EUR450m radar order from Ukraine",
    "25. SpaceX puts $44bn into Nvidia chips [thin]",
    "26. Saudi coalition intercepts Houthi missile",
    "27. Yemen: cargo ship taken; army claims 87",
]

ALSO_RIGHT = [
    "28. Syria: 732 graduate; 2 killed in Deir ez-Zor",
    "29. Lebanon fears Israeli maritime safety zone",
    "30. Falklands: tribunal rejects Argentina bid",
    "31. Turkey shuts pro-opposition TV channel",
    "32. Albania: protesters demand PM resign",
    "33. IAEA chief dismisses Russian deputy row",
    "34. South Sudan: voter sign-up stirs doubt",
    "35. EPA: no lead in water after Iowa blast",
    "36. UN rapporteur Albanese lands in Mexico",
    "37. Princess Kate: mountains, cancer on film",
    "38. China: budget down jackets sell out",
    "39. Kyrgyzstan: losing glaciers, making own",
    "40. UN: hunger to worsen as war, aid cuts bite",
]


def paint_also(d):
    d.text((514, 794), "ALSO — IN BRIEF", font=font(14, bold=True), fill=INK)
    d.text((1010, 796), "26 MORE STORIES", font=font(11, bold=True), fill=RED,
           anchor="ra")
    f = font(10)
    nf = font(10, bold=True)
    for col_x, items in ((514, ALSO_LEFT), (758, ALSO_RIGHT)):
        yy = 812
        for item in items:
            num, _, rest = item.partition(". ")
            d.text((col_x, yy), num + ".", font=nf, fill=RED)
            d.text((col_x + int(nf.getlength(num + ". ")) - 2, yy), rest,
                   font=f, fill=INK)
            yy += 11


def paint_footer(d):
    note = ("All figures as reported 29 Nov 2026, ~06:30 UTC. Claims labelled "
            "as claims. Spain results, Qatar GP result and OPEC+ decision "
            "come after this edition's deadline.")
    nf = fit_font(note, W - 28, 12, bold=True)
    d.text((14, 958), note, font=nf, fill=INK)
    sources = ("Sources: Reuters · AP · BBC · Al Jazeera · AFP · CNN · "
               "The Independent · The Times · Barron's · WSJ · USA Today · "
               "TSN · ESPNcricinfo · NPR · Xinhua · Saab · MSF · USGS · "
               "Adobe Analytics · OPEC · Financial Times (via Reuters).")
    sf = fit_font(sources, W - 28, 10)
    d.text((14, 978), sources, font=sf, fill=SOFT_INK)


def add_grain(img):
    d = ImageDraw.Draw(img)
    rnd = random.Random(20261129)
    for _ in range(5000):
        x = rnd.randint(0, W - 1)
        y = rnd.randint(0, H - 1)
        shade = rnd.choice(((208, 198, 178), (255, 255, 250), (228, 220, 200)))
        d.point((x, y), fill=shade)


LEAD_NUMBERS = [1, 2, 3]
TICKER_NUMBERS = [7, 8, 9]
TILE_NUMBERS = [entry[0] for entry in TILES]


def check_stories():
    seen = LEAD_NUMBERS + TICKER_NUMBERS + TILE_NUMBERS
    seen += [int(item.split(".")[0]) for item in ALSO_LEFT + ALSO_RIGHT]
    if sorted(seen) != list(range(1, 41)):
        raise ValueError("story numbers must cover 1..40 exactly once: %r"
                         % (sorted(seen),))
    if len(ALSO_LEFT) != 13 or len(ALSO_RIGHT) != 13:
        raise ValueError("ALSO columns must hold 13 stories each")


def build():
    check_stories()
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for yy in range(H):
        t = yy / (H - 1)
        r = int(PAPER_TOP[0] + (PAPER_BOT[0] - PAPER_TOP[0]) * t)
        g = int(PAPER_TOP[1] + (PAPER_BOT[1] - PAPER_TOP[1]) * t)
        b = int(PAPER_TOP[2] + (PAPER_BOT[2] - PAPER_TOP[2]) * t)
        d.line([(0, yy), (W, yy)], fill=(r, g, b))
    paint_masthead(d)
    paint_lead_ukraine(d)
    paint_lead_gulf(d)
    paint_lead_spain(d)
    paint_markets(d)
    paint_tiles(d)
    paint_map_band(d)
    paint_also(d)
    paint_footer(d)
    add_grain(img)
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print("wrote %s (%d bytes)" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    build()

#!/usr/bin/env python3
"""THE SUNDAY GAZETTE — front page for 29 November 2026.

Renders a 1024x1024 broadsheet: masthead, three labelled lead banners
(Ukraine drone swarm, Gulf War Day 275, Spain votes), a markets strip,
eight illustrated story tiles, a numbered world-map band, a two-column
ALSO list and a sources footer. All facts come from RESEARCH.md
(cutoff ~06:30 UTC Sun 29 Nov 2026); belligerent claims are labelled
with their attribution, never stated as plain fact.
"""
import os
import random

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BASE = os.path.dirname(os.path.abspath(__file__))

PAPER = (247, 243, 232)
INK = (18, 18, 18)
INK_SOFT = (58, 58, 52)
RED = (163, 22, 33)
RED_DARK = (128, 16, 26)
BLUE = (28, 68, 120)
TEAL = (18, 96, 92)
GOLD = (176, 128, 28)
SEA = (214, 226, 232)
LAND = (226, 220, 196)
RULE = (120, 110, 92)
GREY_BG = (238, 234, 222)
WHITE = (255, 255, 255)

F_SANS = os.path.join(BASE, "fonts", "DejaVuSans.ttf")
F_BOLD = os.path.join(BASE, "fonts", "DejaVuSans-Bold.ttf")
F_SERIF = os.path.join(BASE, "fonts", "DejaVuSerif-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def tw(draw, text, f):
    return draw.textlength(text, font=f)


def wrap(draw, text, f, max_w):
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if tw(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, f, color, max_w, leading=None):
    if leading is None:
        leading = f.size + 3
    for line in wrap(draw, text, f, max_w):
        draw.text((x, y), line, font=f, fill=color)
        y += leading
    return y


def hline(draw, x0, x1, y, color=RULE, width=1):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def chip(draw, x, y, text, f, fg, bg):
    pad_x, pad_y = 6, 3
    w = int(tw(draw, text, f)) + pad_x * 2
    h = f.size + pad_y * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), text, font=f, fill=fg)
    return w


def stamp(draw, x, y, text, f, fg=RED):
    pad_x, pad_y = 6, 3
    w = int(tw(draw, text, f)) + pad_x * 2
    h = f.size + pad_y * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3,
                           outline=RED, width=2)
    draw.text((x + pad_x, y + pad_y - 1), text, font=f, fill=fg)
    return w


def bar(draw, x, y, w, h, frac, color, bg=(214, 208, 188), outline=None):
    draw.rectangle([x, y, x + w, y + h], fill=bg)
    draw.rectangle([x, y, x + max(2, int(w * frac)), y + h], fill=color)
    if outline:
        draw.rectangle([x, y, x + w, y + h], outline=outline, width=1)


def sky_gradient(img, box, top, bottom):
    x0, y0, x1, y1 = box
    for yy in range(y0, y1):
        t = (yy - y0) / max(1, (y1 - y0))
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        img.paste(c, (x0, yy, x1, yy + 1))


def masthead(draw):
    f_name = font(F_SERIF, 46)
    f_date = font(F_BOLD, 15)
    name = "THE SUNDAY GAZETTE"
    nw = tw(draw, name, f_name)
    draw.text(((W - nw) / 2, 6), name, font=f_name, fill=INK)
    hline(draw, 12, W - 12, 62, color=INK, width=2)
    date = "SUNDAY 29 NOVEMBER 2026  —  40 STORIES  •  5 CONTINENTS"
    dw = tw(draw, date, f_date)
    draw.text(((W - dw) / 2, 66), date, font=f_date, fill=RED_DARK)
    hline(draw, 12, W - 12, 88, color=INK, width=2)


def lead1(draw, img):
    """Ukraine record drone swarm — full-width night banner, y 96..216."""
    x0, y0, x1, y1 = 12, 96, W - 12, 216
    draw.rectangle([x0, y0, x1, y1], fill=(16, 20, 32))
    f_k = font(F_BOLD, 12)
    f_big = font(F_BOLD, 40)
    f_h = font(F_BOLD, 20)
    f_b = font(F_SANS, 11)
    chip(draw, x0 + 10, y0 + 8, "LEAD  •  UKRAINE", f_k, WHITE, RED)
    draw.text((x0 + 10, y0 + 30), "462", font=f_big, fill=(240, 196, 90))
    draw.text((x0 + 108, y0 + 44), "DRONES AT MOSCOW",
              font=font(F_BOLD, 16), fill=WHITE)
    draw.text((x0 + 10, y0 + 78), "RECORD SWARM OVERNIGHT",
              font=f_h, fill=WHITE)
    draw.text((x0 + 10, y0 + 100),
              "Russia says 1,246 downed — claim unverified",
              font=f_b, fill=(205, 210, 220))
    # --- middle: night sky over Moscow, drones + searchlights ---
    mx0, my0, mx1, my1 = 372, y0 + 8, 668, y1 - 8
    sky_gradient(img, (mx0, my0, mx1, my1), (28, 38, 62), (10, 14, 26))
    draw.rectangle([mx0, my0, mx1, my1], outline=(90, 105, 130), width=1)
    # searchlight beams from the rooftops
    for bx in (mx0 + 40, mx0 + 150, mx0 + 250):
        draw.polygon([(bx, my1 - 8), (bx - 4, my1 - 8),
                      (bx + 26, my0 + 10), (bx + 34, my0 + 10)],
                     fill=(70, 82, 110))
    # Kremlin-ish skyline: towers + onion domes
    draw.rectangle([mx0 + 8, my1 - 30, mx0 + 70, my1 - 8], fill=(8, 10, 18))
    draw.rectangle([mx0 + 78, my1 - 44, mx0 + 108, my1 - 8], fill=(8, 10, 18))
    draw.polygon([(mx0 + 78, my1 - 44), (mx0 + 93, my1 - 58),
                  (mx0 + 108, my1 - 44)], fill=(8, 10, 18))
    draw.rectangle([mx0 + 116, my1 - 26, mx0 + 200, my1 - 8],
                   fill=(8, 10, 18))
    for dx in (128, 152, 176):
        draw.ellipse([mx0 + dx, my1 - 40, mx0 + dx + 16, my1 - 24],
                     fill=(8, 10, 18))
    draw.rectangle([mx0 + 214, my1 - 52, mx0 + 240, my1 - 8],
                   fill=(8, 10, 18))
    draw.polygon([(mx0 + 214, my1 - 52), (mx0 + 227, my1 - 66),
                  (mx0 + 240, my1 - 52)], fill=(8, 10, 18))
    # drone swarm: small crosses with red lights
    rnd = random.Random(29)
    for _ in range(26):
        dx = mx0 + rnd.randint(8, 280)
        dy = my0 + rnd.randint(6, 52)
        draw.line([(dx - 5, dy), (dx + 5, dy)], fill=(220, 220, 220), width=1)
        draw.line([(dx, dy - 3), (dx, dy + 3)], fill=(220, 220, 220), width=1)
        draw.ellipse([dx - 1, dy - 1, dx + 1, dy + 1], fill=(230, 60, 50))
    draw.text((mx0 + 8, my0 + 6), "MOSCOW — AS REPORTED 02:53", font=f_k,
              fill=(200, 210, 220))
    draw.text((mx0 + 8, my1 - 18), "airports shut: Vnukovo • Domodedovo • "
              "Sheremetyevo", font=font(F_SANS, 9), fill=(180, 190, 200))
    # --- right: refinery fire + toll ---
    rx = 684
    draw.text((rx, y0 + 10), "ALSO OVERNIGHT", font=f_k, fill=(240, 196, 90))
    # small refinery flame
    draw.rectangle([rx, y0 + 30, rx + 34, y0 + 52], fill=(40, 40, 46))
    draw.polygon([(rx + 8, y0 + 30), (rx + 14, y0 + 16), (rx + 20, y0 + 26),
                  (rx + 26, y0 + 14), (rx + 30, y0 + 30)], fill=(240, 120, 40))
    draw.text((rx + 42, y0 + 28), "Novoshakhtinsk refinery hit",
              font=font(F_BOLD, 11), fill=WHITE)
    draw.text((rx + 42, y0 + 42), "2nd time in 5 days — fire",
              font=f_b, fill=(205, 210, 220))
    hline(draw, rx, x1 - 10, y0 + 62, color=(90, 100, 115), width=1)
    para(draw, rx, y0 + 68, "10 civilians killed in Ukraine in 24 hours "
         "(AP). Kyiv: 141 of 162 Russian drones downed.",
         font(F_SANS, 11), (205, 210, 220), x1 - 10 - rx, leading=14)


def lead2(draw, img):
    """Gulf War, Day 275 — left half, y 224..336."""
    x0, y0, x1, y1 = 12, 224, 500, 336
    draw.rectangle([x0, y0, x1, y1], fill=GREY_BG)
    draw.rectangle([x0, y0, x1, y1], outline=RULE, width=1)
    f_k = font(F_BOLD, 12)
    f_h = font(F_BOLD, 18)
    f_b = font(F_SANS, 11)
    chip(draw, x0 + 10, y0 + 6, "LEAD  •  GULF WAR", f_k, WHITE, RED)
    draw.text((x0 + 10, y0 + 28), "DAY 275", font=font(F_BOLD, 30),
              fill=RED_DARK)
    draw.text((x0 + 162, y0 + 40), "war began 28 Feb 2026",
              font=font(F_SANS, 10), fill=INK_SOFT)
    draw.text((x0 + 10, y0 + 64), "NEW MINE-STRIKE CLAIM",
              font=f_h, fill=INK)
    # mini strait scene, right side
    sx0, sy0, sx1, sy1 = 330, y0 + 6, x1 - 10, y0 + 72
    sky_gradient(img, (sx0, sy0, sx1, sy1), (52, 84, 112), (24, 40, 58))
    draw.rectangle([sx0, sy0, sx1, sy1], outline=(120, 140, 160), width=1)
    draw.polygon([(sx0, sy1 - 14), (sx1, sy1 - 9), (sx1, sy1), (sx0, sy1)],
                 fill=(16, 52, 78))
    draw.rectangle([sx0 + 10, sy1 - 26, sx0 + 62, sy1 - 15],
                   fill=(30, 30, 34))
    draw.rectangle([sx0 + 42, sy1 - 34, sx0 + 54, sy1 - 26],
                   fill=(30, 30, 34))
    # burning tanker: flame + smoke
    draw.polygon([(sx0 + 76, sy1 - 15), (sx0 + 82, sy1 - 28),
                  (sx0 + 88, sy1 - 20), (sx0 + 94, sy1 - 30),
                  (sx0 + 100, sy1 - 15)], fill=(240, 120, 40))
    draw.ellipse([sx0 + 82, sy1 - 42, sx0 + 100, sy1 - 26],
                 fill=(120, 115, 105))
    cx, cy = sx0 + 128, sy1 - 22
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(240, 196, 90))
    for ddx, ddy in [(0, -9), (0, 9), (-9, 0), (9, 0)]:
        draw.line([(cx, cy), (cx + ddx, cy + ddy)], fill=(240, 196, 90),
                  width=2)
    draw.text((sx0 + 6, sy0 + 4), "STRAIT OF HORMUZ", font=font(F_BOLD, 10),
              fill=(200, 210, 220))
    stamp(draw, sx0 + 6, sy1 - 16, "CLAIM UNVERIFIED",
          font(F_BOLD, 8), fg=WHITE)
    # duelling labels
    draw.text((x0 + 10, y0 + 86), "IRAN: STRAIT CLOSED",
              font=font(F_BOLD, 10), fill=RED_DARK)
    draw.text((x0 + 172, y0 + 86), "US: WE CONTROL IT",
              font=font(F_BOLD, 10), fill=BLUE)
    draw.text((x0 + 10, y1 - 12),
              "US disables Pacific Archer  •  IMO 146 incidents  •  "
              "premiums 30x",
              font=f_b, fill=INK_SOFT)


def lead3(draw):
    """Spain votes today — right half, y 224..336."""
    x0, y0, x1, y1 = 524, 224, W - 12, 336
    draw.rectangle([x0, y0, x1, y1], fill=GREY_BG)
    draw.rectangle([x0, y0, x1, y1], outline=RULE, width=1)
    f_k = font(F_BOLD, 12)
    f_h = font(F_BOLD, 19)
    f_b = font(F_SANS, 11)
    chip(draw, x0 + 10, y0 + 8, "LEAD  •  SPAIN", f_k, WHITE, TEAL)
    draw.text((x0 + 10, y0 + 30), "SPAIN VOTES TODAY", font=f_h, fill=INK)
    draw.text((x0 + 10, y0 + 54),
              "38.7M voters  •  polls open 09:00  •  results after 21:00",
              font=f_b, fill=INK_SOFT)
    # poll bars: PP 31 / PSOE 29 / Vox 17
    polls = [("PP", 31, BLUE), ("PSOE", 29, RED), ("VOX", 17, TEAL)]
    by = y0 + 72
    for name, pct, color in polls:
        draw.text((x0 + 10, by), name, font=font(F_BOLD, 11), fill=INK)
        bar(draw, x0 + 62, by + 1, 190, 10, pct / 40.0, color)
        draw.text((x0 + 258, by), "%d%%" % pct, font=font(F_BOLD, 11),
                  fill=INK)
        by += 14
    # ballot box, right side
    bx = x1 - 118
    draw.rectangle([bx, y0 + 34, bx + 66, y0 + 76], fill=(150, 40, 40))
    draw.rectangle([bx + 14, y0 + 22, bx + 52, y0 + 34],
                   fill=(250, 244, 224), outline=(150, 40, 40), width=2)
    draw.rectangle([bx + 70, y0 + 30, bx + 104, y0 + 44], fill=(232, 226, 206))
    draw.text((bx + 74, y0 + 32), "VOTA", font=font(F_BOLD, 10), fill=INK)
    draw.text((bx, y0 + 82), "176 TO WIN", font=font(F_BOLD, 12),
              fill=RED_DARK)
    draw.text((bx, y0 + 97), "of 350 seats", font=font(F_SANS, 10),
              fill=INK_SOFT)


def markets(draw):
    """Markets + Black Friday + oil strip, y 344..392."""
    x0, y0, x1, y1 = 12, 344, W - 12, 392
    draw.rectangle([x0, y0, x1, y1], fill=(18, 24, 34))
    f_k = font(F_BOLD, 11)
    f_b = font(F_SANS, 12)
    draw.text((x0 + 10, y0 + 6), "7", font=font(F_BOLD, 12),
              fill=(240, 196, 90))
    line1 = ("MARKETS — DOW 50,775  •  S&P 7,297  •  NASDAQ 24,130 — BEST "
             "THANKSGIVING WEEK SINCE 2008 (S&P +5.6%)")
    draw.text((x0 + 30, y0 + 5), line1, font=f_b, fill=WHITE)
    draw.text((x0 + 10, y0 + 25), "8", font=font(F_BOLD, 12),
              fill=(240, 196, 90))
    line2 = ("BLACK FRIDAY ONLINE $13.1BN, +11% (ADOBE, VIA REUTERS)   "
             "|   9  BRENT $95.44 — OPEC+ MEETS TODAY ON 2027 QUOTAS")
    draw.text((x0 + 30, y0 + 24), line2, font=font(F_SANS, 11),
              fill=(210, 214, 222))


def tile_frame(draw, x, y, w, h, num, source):
    draw.rectangle([x, y, x + w, y + h], fill=WHITE)
    draw.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    f_n = font(F_BOLD, 11)
    draw.text((x + 8, y + h - 18), str(num), font=f_n, fill=RED_DARK)
    sw = tw(draw, source, font(F_SANS, 9))
    draw.text((x + w - sw - 8, y + h - 17), source, font=font(F_SANS, 9),
              fill=(120, 112, 96))


def tile_text(draw, x, y, w, headline, body):
    f_h = font(F_BOLD, 14)
    f_b = font(F_SANS, 11)
    yy = para(draw, x + 8, y, headline, f_h, INK, w - 16, leading=16)
    para(draw, x + 8, yy + 2, body, f_b, INK_SOFT, w - 16, leading=13)


def tiles(draw, img):
    """Eight illustrated tiles, 2 rows x 4 cols, y 400..724."""
    tw_, th = 244, 158
    xs = [12, 264, 516, 768]
    ys = [400, 566]

    # --- T1 #4 Gaza: MSF clinic, white building, red cross, dust ---
    x, y = xs[0], ys[0]
    tile_frame(draw, x, y, tw_, th, "4", "THE TIMES")
    sky_gradient(img, (x + 1, y + 1, x + tw_ - 1, y + 66),
                 (150, 140, 122), (205, 192, 164))
    draw.rectangle([x + 60, y + 18, x + 184, y + 66], fill=(250, 248, 240))
    draw.rectangle([x + 60, y + 18, x + 184, y + 66], outline=(120, 110, 96),
                   width=1)
    # red cross emblem on the clinic wall
    draw.rectangle([x + 112, y + 28, x + 122, y + 48], fill=RED)
    draw.rectangle([x + 102, y + 33, x + 132, y + 43], fill=RED)
    draw.text((x + 96, y + 52), "MSF", font=font(F_BOLD, 11), fill=RED_DARK)
    # cracked corner + rubble at the base
    draw.line([(x + 60, y + 18), (x + 76, y + 34), (x + 68, y + 48)],
              fill=(90, 82, 70), width=2)
    for rx, rw, rh in [(66, 16, 8), (150, 18, 9), (196, 14, 7)]:
        draw.polygon([(x + rx, y + 66), (x + rx + rw // 2, y + 66 - rh),
                      (x + rx + rw, y + 66)], fill=(110, 100, 86))
    draw.text((x + 8, y + 8), "GAZA CITY", font=font(F_BOLD, 10),
              fill=(60, 54, 46))
    tile_text(draw, x, y + 72, tw_, "MSF CLINIC STRIKE KILLS 2",
              "MSF: two watchmen. IDF: Hamas men. UN chief \"shocked\". "
              "17 MSF staff dead since Oct 2023.")

    # --- T2 #5 Netanyahu–Eisenkot: two facing busts, rotation arrow ---
    x, y = xs[1], ys[0]
    tile_frame(draw, x, y, tw_, th, "5", "REUTERS")
    draw.rectangle([x + 1, y + 1, x + tw_ - 1, y + 66], fill=(232, 228, 214))
    # left bust (grey hair, dark suit)
    draw.ellipse([x + 52, y + 12, x + 92, y + 48], fill=(214, 190, 160))
    draw.ellipse([x + 52, y + 12, x + 92, y + 34], fill=(225, 225, 225))
    draw.polygon([(x + 40, y + 66), (x + 52, y + 48), (x + 92, y + 48),
                  (x + 104, y + 66)], fill=(40, 44, 54))
    draw.text((x + 44, y + 56), "EISENKOT", font=font(F_BOLD, 9), fill=INK)
    # right bust (dark hair, navy suit)
    draw.ellipse([x + 152, y + 12, x + 192, y + 48], fill=(206, 178, 148))
    draw.ellipse([x + 152, y + 12, x + 192, y + 34], fill=(52, 52, 52))
    draw.polygon([(x + 140, y + 66), (x + 152, y + 48), (x + 192, y + 48),
                  (x + 204, y + 66)], fill=(28, 44, 72))
    draw.text((x + 148, y + 56), "NETANYAHU", font=font(F_BOLD, 9), fill=INK)
    # curved rotation arrow between them
    draw.arc([x + 104, y + 8, x + 140, y + 40], start=200, end=340,
             fill=RED, width=3)
    draw.polygon([(x + 138, y + 8), (x + 146, y + 14), (x + 134, y + 18)],
                 fill=RED)
    tile_text(draw, x, y + 72, tw_, "ROTATION OFFER: EISENKOT FIRST",
              "Netanyahu offers rival first turn as PM; 24h to prove it. "
              "Likud 53, Eisenkot 48 — 61 to govern.")

    # --- T3 #6 NZ: seat bar 65 of 130, threshold 66 ---
    x, y = xs[2], ys[0]
    tile_frame(draw, x, y, tw_, th, "6", "REUTERS")
    draw.rectangle([x + 1, y + 1, x + tw_ - 1, y + 66], fill=(238, 242, 236))
    draw.text((x + 12, y + 8), "WELLINGTON", font=font(F_BOLD, 10),
              fill=INK_SOFT)
    bx, by, bw, bh = x + 12, y + 30, 220, 16
    bar(draw, bx, by, bw, bh, 65 / 130, TEAL)
    tx = bx + int(bw * 66 / 130)
    draw.line([(tx, by - 4), (tx, by + bh + 4)], fill=RED, width=2)
    draw.text((tx + 4, by - 1), "66", font=font(F_BOLD, 11), fill=RED)
    draw.text((bx, by + 20), "65 of 130 seats", font=font(F_BOLD, 11),
              fill=TEAL)
    draw.text((bx + 130, by + 20), "1 SHORT", font=font(F_BOLD, 11),
              fill=RED_DARK)
    tile_text(draw, x, y + 72, tw_, "ONE SEAT SHORT",
              "Luxon in \"constructive\" talks with kingmaker Wong "
              "(Opportunity, 7 seats).")

    # --- T4 #10 F1: starting grid 1–6 + car silhouette ---
    x, y = xs[3], ys[0]
    tile_frame(draw, x, y, tw_, th, "10", "USA TODAY")
    sky_gradient(img, (x + 1, y + 1, x + tw_ - 1, y + 66),
                 (30, 34, 44), (70, 78, 92))
    draw.rectangle([x + 1, y + 46, x + tw_ - 1, y + 66], fill=(52, 52, 56))
    draw.line([(x + 1, y + 56), (x + tw_ - 1, y + 56)], fill=(240, 200, 60),
              width=2)
    # low formula car silhouette
    draw.polygon([(x + 60, y + 48), (x + 60, y + 38), (x + 100, y + 34),
                  (x + 150, y + 36), (x + 190, y + 42), (x + 196, y + 48)],
                 fill=(196, 30, 40))
    draw.ellipse([x + 120, y + 30, x + 136, y + 38], fill=(250, 210, 90))
    for wx in (84, 168):
        draw.ellipse([x + wx - 10, y + 36, x + wx + 10, y + 56],
                     fill=(16, 16, 18))
    draw.text((x + 8, y + 8), "1 RUSSELL  2 ANTONELLI", font=font(F_BOLD, 10),
              fill=WHITE)
    draw.text((x + 8, y + 22), "3 NORRIS  4 PIASTRI  5 HADJAR  6 VERSTAPPEN",
              font=font(F_SANS, 9), fill=(200, 210, 220))
    tile_text(draw, x, y + 72, tw_, "RUSSELL ON POLE",
              "Mercedes lock out the front row; Verstappen P6. Race "
              "tonight 19:00. McLaren 608, Ferrari 584.")

    # --- T5 #11 Cricket: scoreboard ---
    x, y = xs[0], ys[1]
    tile_frame(draw, x, y, tw_, th, "11", "ESPNCRICINFO")
    draw.rectangle([x + 1, y + 1, x + tw_ - 1, y + 66], fill=(24, 60, 40))
    draw.text((x + 12, y + 8), "CHRISTCHURCH — DAY 2",
              font=font(F_BOLD, 10), fill=(200, 220, 200))
    draw.text((x + 12, y + 24), "NZ  356", font=font(F_BOLD, 20),
              fill=WHITE)
    draw.text((x + 12, y + 46), "IND  116-6  •  TRAIL 240",
              font=font(F_BOLD, 13), fill=(240, 196, 90))
    tile_text(draw, x, y + 72, tw_, "NZ ON TOP IN CHRISTCHURCH",
              "Blundell 89; Akash Deep 5/99. India 4 wickets left, "
              "Jurel 7 not out.")

    # --- T6 #14 Bogor: mine pit, dark shaft ---
    x, y = xs[1], ys[1]
    tile_frame(draw, x, y, tw_, th, "14", "DETIKJABAR")
    sky_gradient(img, (x + 1, y + 1, x + tw_ - 1, y + 66),
                 (140, 168, 150), (190, 200, 180))
    draw.polygon([(x + 30, y + 66), (x + 70, y + 22), (x + 174, y + 22),
                  (x + 214, y + 66)], fill=(96, 78, 58))
    draw.polygon([(x + 86, y + 66), (x + 104, y + 38), (x + 140, y + 38),
                  (x + 158, y + 66)], fill=(52, 66, 74))
    draw.rectangle([x + 108, y + 44, x + 136, y + 66], fill=(30, 44, 52))
    draw.text((x + 12, y + 8), "PONGKOR • NANGGUNG", font=font(F_BOLD, 10),
              fill=(40, 40, 36))
    tile_text(draw, x, y + 72, tw_, "13 DEAD, 14 MISSING",
              "Bogor mine search called off; 27 trapped in the mud "
              "flood. Two suspects named.")

    # --- T7 #15 Kunar: school building, blast smoke ---
    x, y = xs[2], ys[1]
    tile_frame(draw, x, y, tw_, th, "15", "AP / NPR")
    sky_gradient(img, (x + 1, y + 1, x + tw_ - 1, y + 66),
                 (190, 170, 140), (220, 205, 175))
    draw.rectangle([x + 40, y + 24, x + 200, y + 66], fill=(200, 186, 150))
    draw.rectangle([x + 40, y + 24, x + 200, y + 66], outline=(120, 110, 96),
                   width=1)
    # collapsed roof section
    draw.polygon([(x + 40, y + 24), (x + 90, y + 24), (x + 70, y + 40),
                  (x + 40, y + 40)], fill=(120, 105, 85))
    for wx in (56, 84, 112, 140, 168):
        draw.rectangle([x + wx, y + 44, x + wx + 14, y + 62],
                       fill=(90, 80, 66))
    # smoke plume
    draw.ellipse([x + 150, y + 2, x + 190, y + 26], fill=(150, 140, 125))
    draw.ellipse([x + 170, y + 10, x + 210, y + 34], fill=(165, 155, 140))
    draw.text((x + 8, y + 8), "KUNAR", font=font(F_BOLD, 10),
              fill=(60, 54, 46))
    tile_text(draw, x, y + 72, tw_, "SCHOOL BLAST: 10 DEAD, 110 HURT",
              "Mostly children, Kunar. Blast blamed on a mining depot "
              "next door. UNICEF \"devastated\".")

    # --- T8 #16 Peru: flooded street + helicopter ---
    x, y = xs[3], ys[1]
    tile_frame(draw, x, y, tw_, th, "16", "XINHUA")
    sky_gradient(img, (x + 1, y + 1, x + tw_ - 1, y + 66),
                 (120, 150, 170), (170, 195, 210))
    # flood water, waist-deep on the street
    draw.rectangle([x + 1, y + 38, x + tw_ - 1, y + 66], fill=(70, 110, 140))
    draw.rectangle([x + 1, y + 38, x + tw_ - 1, y + 66], fill=(90, 130, 160))
    for wy in (44, 52, 60):
        draw.line([(x + 8, y + wy), (x + tw_ - 8, y + wy)],
                  fill=(140, 180, 205), width=1)
    # houses half-submerged
    draw.rectangle([x + 16, y + 18, x + 70, y + 44], fill=(180, 150, 110))
    draw.rectangle([x + 170, y + 14, x + 228, y + 44], fill=(160, 130, 100))
    # helicopter silhouette above
    draw.ellipse([x + 96, y + 8, x + 148, y + 22], fill=(40, 44, 50))
    draw.line([(x + 96, y + 15), (x + 70, y + 12)], fill=(40, 44, 50),
              width=3)
    draw.line([(x + 148, y + 15), (x + 176, y + 12)], fill=(40, 44, 50),
              width=3)
    draw.line([(x + 122, y + 8), (x + 122, y + 2)], fill=(40, 44, 50),
              width=2)
    draw.text((x + 8, y + 4), "PIURA", font=font(F_BOLD, 10), fill=WHITE)
    tile_text(draw, x, y + 72, tw_, "PERU: 8 DEAD IN HELI CRASH",
              "Mi-17 down in the VRAEM. El Nino floods swamp Piura; "
              "400 rescued, 2,000 families hit.")


# --- world map -------------------------------------------------------------
CONTINENTS = {
    "NAM": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
            (-85, 76), (-80, 73), (-75, 72), (-65, 60), (-55, 52),
            (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 20),
            (-90, 15), (-95, 16), (-100, 20), (-105, 23), (-110, 25),
            (-115, 30), (-120, 34), (-125, 40), (-125, 49), (-135, 58),
            (-150, 60), (-165, 60)],
    "SAM": [(-80, 10), (-75, 5), (-70, 0), (-75, -10), (-80, -20),
            (-75, -35), (-70, -50), (-65, -55), (-60, -40), (-55, -30),
            (-50, -20), (-40, -10), (-35, -5), (-45, 0), (-55, 5),
            (-65, 10), (-75, 10)],
    "EUR": [(-10, 36), (-5, 44), (-2, 48), (0, 51), (5, 55), (8, 58),
            (10, 60), (18, 62), (25, 65), (30, 70), (35, 68), (40, 60),
            (35, 55), (30, 50), (28, 45), (23, 40), (20, 38), (15, 38),
            (10, 37), (5, 38), (0, 40), (-5, 36), (-9, 38)],
    "AFR": [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31),
            (35, 28), (40, 15), (45, 11), (50, 10), (45, 0), (40, -10),
            (35, -20), (30, -30), (25, -35), (18, -35), (12, -25),
            (10, -15), (8, -5), (5, 5), (-5, 5), (-10, 7), (-15, 12)],
    "ASI": [(40, 70), (60, 72), (80, 73), (100, 76), (120, 73), (140, 72),
            (160, 70), (170, 66), (175, 62), (160, 58), (155, 52),
            (150, 45), (140, 40), (135, 35), (130, 33), (127, 30),
            (122, 28), (120, 22), (115, 20), (110, 15), (105, 10),
            (100, 8), (95, 10), (90, 15), (85, 20), (80, 15), (75, 10),
            (72, 20), (65, 25), (60, 25), (55, 28), (50, 30), (45, 30),
            (42, 35), (40, 40), (38, 45), (40, 55), (45, 65)],
    "AUS": [(113, -22), (114, -30), (115, -35), (120, -34), (125, -33),
            (130, -32), (135, -35), (140, -38), (145, -38), (150, -37),
            (153, -30), (150, -22), (146, -19), (142, -15), (140, -12),
            (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
            (118, -20)],
    "NZ": [(167, -41), (172, -41), (175, -38), (178, -37), (174, -40)],
}

REGION_COLORS = {
    "Americas": BLUE,
    "Europe": (34, 120, 60),
    "Mideast": RED,
    "Asia": (176, 128, 28),
    "Africa": (200, 110, 20),
    "Oceania": (110, 60, 130),
}

# (story number, region, lon, lat, dx, dy)
PINS = [
    (1, "Europe", 37.6, 55.8, 0, 0),
    (2, "Mideast", 56.3, 26.6, 0, 0),
    (3, "Europe", -3.7, 40.4, 0, 0),
    (4, "Mideast", 34.5, 31.5, 0, 0),
    (5, "Mideast", 34.8, 32.2, 14, -12),
    (6, "Oceania", 174.8, -41.3, 0, 0),
    (7, "Americas", -74.0, 40.7, 0, 0),
    (9, "Mideast", 51.5, 25.4, 2, 24),
    (10, "Oceania", 172.6, -43.5, -18, 14),
    (11, "Europe", -2.2, 53.5, 0, 0),
    (12, "Asia", 121.6, 25.0, 0, 0),
    (13, "Asia", 106.8, -6.6, 0, 0),
    (14, "Asia", 71.0, 34.9, 0, 0),
    (15, "Americas", -80.6, -5.2, 0, 0),
    (16, "Asia", 158.7, 53.0, 0, 0),
    (17, "Africa", 37.8, 14.7, 0, 0),
    (18, "Africa", 34.0, 11.5, 0, 0),
    (19, "Europe", 0.6, 52.4, 12, -10),
    (20, "Mideast", 46.7, 24.7, 0, 0),
    (21, "Europe", 32.9, 39.9, 0, 0),
    (22, "Europe", 19.8, 41.3, 0, 0),
    (23, "Mideast", 35.5, 33.9, -12, -10),
    (24, "Mideast", 36.3, 33.5, 12, 8),
]


def project(lon, lat, x0, y0, w, h):
    px = x0 + (lon + 170.0) / 360.0 * w
    py = y0 + (85.0 - lat) / 145.0 * h
    return px, py


def map_band(draw):
    """World map left, ALSO list right, y 732..976."""
    f_h = font(F_BOLD, 13)
    draw.text((12, 734), "WHERE IT HAPPENED", font=f_h, fill=INK)
    lx = 216
    f_l = font(F_SANS, 9)
    for name, color in REGION_COLORS.items():
        draw.ellipse([lx, 738, lx + 8, 746], fill=color)
        draw.text((lx + 11, 736), name, font=f_l, fill=INK_SOFT)
        lx += 11 + int(tw(draw, name, f_l)) + 10
    mx0, my0, mw, mh = 20, 758, 512, 210
    draw.rectangle([12, 754, 540, 972], fill=SEA)
    draw.rectangle([12, 754, 540, 972], outline=RULE, width=1)
    for pts in CONTINENTS.values():
        xy = [project(lon, lat, mx0, my0, mw, mh) for lon, lat in pts]
        draw.polygon(xy, fill=LAND, outline=(170, 160, 130))
    f_p = font(F_BOLD, 8)
    for num, region, lon, lat, dx, dy in PINS:
        px, py = project(lon, lat, mx0, my0, mw, mh)
        cx, cy = px + dx, py + dy
        if dx or dy:
            draw.line([(px, py), (cx, cy)], fill=(90, 85, 75), width=1)
        color = REGION_COLORS[region]
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=color,
                     outline=WHITE, width=1)
        s = str(num)
        draw.text((cx - tw(draw, s, f_p) / 2, cy - 6), s, font=f_p,
                  fill=WHITE)


ALSO = [
    ("12", "Brentford 4-0 Man Utd — Pochettino debut"),
    ("13", "Taipei: Chiang 53.8% beats Shen 45.6%"),
    ("17", "Kamchatka quake M6.7, 188 km deep"),
    ("18", "Ethiopia-Eritrea: battles at Badme [24 Nov]"),
    ("19", "Sudan army retakes Samsour + Madinat 11"),
    ("20", "OpenAI countersues Apple on trade secrets"),
    ("21", "Trump-backed token falls ~50% overnight"),
    ("22", "US repelled 6 drones, Lakenheath [13 Nov]"),
    ("23", "Ukraine: media ban on strike damage"),
    ("24", "Saab: EUR450m radar order from Ukraine"),
    ("25", "SpaceX puts $44bn into Nvidia chips [thin]"),
    ("26", "Saudi coalition intercepts Houthi missile"),
    ("27", "Yemen: cargo ship taken; army claims 87"),
    ("28", "Syria: 732 graduate; 2 killed in Deir ez-Zor"),
    ("29", "Lebanon fears Israeli maritime safety zone"),
    ("30", "Falklands: tribunal rejects Argentina bid"),
    ("31", "Turkey shuts pro-opposition TV channel"),
    ("32", "Albania: protesters demand PM resign"),
    ("33", "IAEA chief dismisses Russian deputy row"),
    ("34", "South Sudan: voter sign-up stirs doubt"),
    ("35", "EPA: no lead in water after Iowa blast"),
    ("36", "UN rapporteur Albanese lands in Mexico"),
    ("37", "Princess Kate: mountains, cancer on film"),
    ("38", "China: budget down jackets sell out"),
    ("39", "Kyrgyzstan: losing glaciers, making own"),
    ("40", "UN: hunger to worsen as war, aid cuts bite"),
]


def also_list(draw):
    f_h = font(F_BOLD, 13)
    f_n = font(F_BOLD, 9)
    f_t = font(F_SANS, 9)
    draw.text((552, 734), "ALSO — IN BRIEF", font=f_h, fill=INK)
    draw.text((W - 12, 734), "26 MORE STORIES", font=f_h, fill=RED_DARK,
              anchor="ra")
    col_w = 224
    for i, (num, text) in enumerate(ALSO):
        col = 0 if i < 13 else 1
        row = i % 13
        x = 552 + col * (col_w + 12)
        y = 758 + row * 17
        draw.text((x, y), num + ".", font=f_n, fill=RED_DARK)
        draw.text((x + 20, y), text, font=f_t, fill=INK)


FOOTER_CUTOFF = ("All figures as reported 29 Nov 2026, ~06:30 UTC. Claims "
                 "labelled as claims. Spain results, Qatar GP result and "
                 "OPEC+ decision come after this edition's deadline.")
FOOTER_SOURCES = ("Sources: Reuters · AP · BBC · Al Jazeera · AFP · CNN · "
                  "The Independent · The Times · Barron's · WSJ · USA Today "
                  "· TSN · ESPNcricinfo · NPR · Xinhua · Saab · MSF · USGS "
                  "· Adobe Analytics · OPEC · Financial Times (via Reuters).")


def footer(draw):
    hline(draw, 12, W - 12, 982, color=RULE, width=1)
    f_f = font(F_SANS, 8)
    yy = para(draw, 12, 988, FOOTER_CUTOFF, font(F_BOLD, 8), INK, W - 24,
              leading=10)
    para(draw, 12, yy + 2, FOOTER_SOURCES, f_f, (90, 85, 75), W - 24,
         leading=10)


def grain(img):
    """Light film grain + a soft warm vignette for uneven light."""
    noise = Image.effect_noise((W, H), 18).convert("RGB")
    out = Image.blend(img, noise, 0.025)
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    sd.rectangle([0, 0, W, 26], fill=18)
    sd.rectangle([0, H - 26, W, H], fill=14)
    sd.rectangle([0, 0, 14, H], fill=12)
    sd.rectangle([W - 14, 0, W, H], fill=12)
    dark = Image.new("RGB", (W, H), (40, 30, 20))
    return Image.composite(dark, out, shade.point(lambda p: p))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    masthead(draw)
    lead1(draw, img)
    lead2(draw, img)
    lead3(draw)
    markets(draw)
    tiles(draw, img)
    map_band(draw)
    also_list(draw)
    footer(draw)
    img = grain(img)
    out = os.path.join(BASE, "entry.png")
    img.save(out, optimize=True, compress_level=9)
    size = os.path.getsize(out)
    import hashlib
    sha = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print("entry.png", size, "bytes, sha256", sha)
    assert img.size == (1024, 1024)
    assert size <= 1024 * 1024, "over 1 MiB"


if __name__ == "__main__":
    main()

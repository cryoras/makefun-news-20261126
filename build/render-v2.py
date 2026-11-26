#!/usr/bin/env python3
"""Render v2 of 'The World in One Day' (26 Nov 2026) with Pillow only.

Design (anti-slop redesign of the v1 6-identical-cards grid):
  * masthead, then a large sketch world map with numbered markers 1-6
    (numbers match the stories below; Middle-East cluster uses leader
    lines because Kyiv / Gaza / Cairo / Hormuz sit close together);
  * one full-width LEAD story (SpaceX, no. 6) with a large drawn
    satellite / orbit / Earth illustration and a real scale stat;
  * two MEDIUM stories (Trade with a real tariff bar chart, Kyiv with a
    large drawn missile + blast) with a wide illustration band on top;
  * three SMALL stories (Energy tanker, Gaza schematic map, Egypt fuel
    truck + flame) with a wide illustration band at the bottom.
Palette stays paper / ink / red; headlines stay serif; footer keeps
'Compiled from wire reports'. All six headlines are the verified v1
headlines; the tariff deck is corrected (China 20% under deal, up to
40% if the truce lapses) and items that happened on 25 Nov carry a
date tag. Sources: Reuters, AP, CNN, 25-26 Nov 2026.
Run:  python3 build/render-v2.py   (writes entry.png, 1024x1024)
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "entry.png"

W = H = 1024
MX = 36                      # side margin
RX = W - MX                   # 988
PAPER = (247, 243, 234)
MAPSEA = (242, 237, 224)
INK = (20, 20, 20)
RED = (179, 32, 44)
GREY = (107, 101, 88)
FAINT = (214, 208, 192)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def tracked(draw, x, y, s, f, fill, tracking=1.0, anchor_left=True):
    """Draw text with letter spacing; returns width used."""
    cx = x
    for ch in s:
        draw.text((cx, y), ch, font=f, fill=fill)
        cx += draw.textlength(ch, font=f) + tracking
    return cx - x - tracking


def text_width_tracked(draw, s, f, tracking=1.0):
    return sum(draw.textlength(c, font=f) + tracking for c in s) - tracking


def centered_tracked(draw, cx, y, s, f, fill, tracking=1.0):
    w = text_width_tracked(draw, s, f, tracking)
    tracked(draw, cx - w / 2, y, s, f, fill, tracking)


def wrap(draw, s, f, max_w):
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def check_lines(draw, lines, f, max_w, label):
    for ln in lines:
        w = draw.textlength(ln, font=f)
        assert w <= max_w, f"{label}: line too wide ({w:.0f} > {max_w}): {ln!r}"


def rule(draw, x1, x2, y, width=1, fill=INK):
    draw.line([(x1, y), (x2, y)], fill=fill, width=width)


def vline(draw, x, y1, y2, width=1, fill=INK):
    draw.line([(x, y1), (x, y2)], fill=fill, width=width)


def chip(draw, x, y, s, h=22):
    """Red kicker chip; returns right edge x."""
    f = font(SANS_B, 11)
    w = text_width_tracked(draw, s, f, 1.3) + 16
    draw.rectangle([x, y, x + w, y + h], fill=RED)
    tracked(draw, x + 8, y + 5, s, f, PAPER, 1.3)
    return x + w


def badge(draw, cx, cy, n, r=12):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    f = font(SANS_B, 14)
    draw.text((cx, cy), str(n), font=f, fill=PAPER, anchor="mm")


def blast(draw, cx, cy, r, fill=RED):
    import math
    pts = []
    for i in range(16):
        ang = math.pi * i / 8 - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)


# ---------------------------------------------------------------- map data
# Coarse sketch coastlines as (lon, lat). Deliberately simplified;
# the image labels the map a sketch, not to scale.
NORTH_AMERICA = [(-168, 66), (-156, 71), (-140, 70), (-128, 71), (-115, 68),
    (-100, 68), (-90, 69), (-82, 66), (-76, 62), (-68, 58), (-60, 55),
    (-55, 52), (-60, 47), (-65, 44), (-70, 42), (-74, 39), (-76, 35),
    (-80, 32), (-81, 26), (-85, 29), (-90, 21), (-97, 26), (-97, 22),
    (-94, 17), (-88, 15), (-83, 9), (-80, 9), (-85, 12), (-90, 14),
    (-97, 16), (-105, 22), (-110, 28), (-115, 32), (-120, 35), (-124, 42),
    (-128, 50), (-135, 58), (-150, 60), (-165, 60)]
SOUTH_AMERICA = [(-80, 9), (-75, 11), (-72, 12), (-64, 10), (-60, 8),
    (-55, 6), (-52, 4), (-50, 0), (-44, -3), (-38, -5), (-35, -8),
    (-38, -15), (-40, -22), (-48, -28), (-52, -33), (-58, -38), (-62, -41),
    (-65, -45), (-68, -50), (-70, -54), (-72, -50), (-73, -44), (-72, -37),
    (-70, -30), (-70, -20), (-75, -15), (-80, -6), (-81, 0), (-80, 6)]
AFRICA = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
    (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (12, 6), (9, 0),
    (12, -4), (13, -10), (12, -17), (14, -22), (16, -28), (18, -34),
    (20, -35), (26, -34), (32, -29), (35, -24), (38, -18), (40, -12),
    (42, -5), (46, -2), (50, 0), (51, 10), (48, 11), (44, 11), (40, 15),
    (38, 18), (37, 22), (34, 27), (32, 31), (25, 32), (20, 32), (15, 33),
    (10, 34), (5, 37), (0, 36)]
EURASIA = [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50),
    (2, 51), (5, 53), (8, 55), (8, 57), (10, 59), (6, 60), (6, 62),
    (12, 64), (18, 66), (21, 69), (25, 71), (30, 70), (35, 67), (40, 68),
    (45, 68), (50, 68), (55, 68), (60, 69), (65, 69), (70, 72), (75, 73),
    (80, 73), (85, 74), (90, 75), (95, 76), (100, 76), (105, 77),
    (110, 74), (115, 73), (120, 73), (125, 72), (130, 72), (135, 72),
    (140, 72), (145, 72), (150, 70), (155, 69), (160, 69), (165, 66),
    (170, 66), (178, 65), (178, 62), (170, 60), (162, 58), (158, 52),
    (156, 50), (150, 59), (142, 55), (141, 50), (140, 45), (135, 43),
    (130, 42), (127, 40), (126, 38), (122, 38), (120, 35), (122, 30),
    (120, 26), (115, 22), (110, 20), (108, 18), (106, 10), (104, 9),
    (101, 7), (99, 10), (97, 15), (94, 17), (92, 21), (89, 22), (87, 21),
    (84, 19), (81, 16), (80, 13), (78, 9), (76, 10), (74, 14), (73, 19),
    (71, 21), (68, 23), (66, 25), (62, 25), (58, 26), (56, 27), (54, 26),
    (52, 27), (50, 29), (48, 30), (50, 26), (54, 24), (57, 25), (59, 22),
    (55, 17), (52, 15), (48, 14), (44, 13), (42, 15), (40, 17), (39, 20),
    (38, 24), (36, 28), (35, 31), (36, 36), (33, 36), (30, 36), (27, 37),
    (24, 36), (22, 37), (20, 39), (18, 40), (19, 42), (15, 44), (12, 44),
    (10, 44), (8, 44), (6, 43), (3, 43), (0, 40), (-2, 37), (-6, 36)]
AUSTRALIA = [(113, -22), (114, -30), (115, -34), (118, -35), (124, -33),
    (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38),
    (150, -37), (153, -32), (153, -27), (150, -23), (146, -19), (142, -15),
    (142, -11), (139, -15), (136, -12), (132, -12), (130, -13), (126, -14),
    (122, -17), (118, -20)]
GREENLAND = [(-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74),
    (-25, 77), (-35, 77), (-45, 75), (-55, 72), (-58, 68), (-53, 64),
    (-48, 61)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38),
    (141, 41), (142, 44), (141, 43), (139, 40), (137, 37), (135, 34)]
NEW_ZEALAND = [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38),
    (175, -41), (172, -43), (169, -46)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24),
    (44, -25), (43, -21)]
# (lon, lat, rx_deg, ry_deg) island blobs
ISLANDS = [(114, 1, 5, 3), (102, 0, 4, 2), (110, -7, 5, 1.5), (141, -5, 6, 2.5),
    (122, 13, 2, 3), (47, -19, 1.5, 3), (81, 7, 1.5, 2), (121, 24, 1, 2),
    (-79, 21, 2, 1.5), (104, 2, 1.5, 1.5)]

MAP = (MX, 164, RX, 348)  # map box


def ll_to_xy(lon, lat):
    x0, y0, x1, y1 = MAP
    x = x0 + (lon + 170) / 360 * (x1 - x0)
    y = y0 + (75 - lat) / 130 * (y1 - y0)
    return (x, y)


def draw_map(draw):
    x0, y0, x1, y1 = MAP
    draw.rectangle([x0, y0, x1, y1], fill=MAPSEA, outline=INK, width=1)
    # graticule
    for lon in range(-150, 181, 30):
        xa, _ = ll_to_xy(lon, 0)
        draw.line([(xa, y0), (xa, y1)], fill=FAINT, width=1)
    for lat in (60, 30, 0, -30):
        _, ya = ll_to_xy(0, lat)
        draw.line([(x0, ya), (x1, ya)], fill=FAINT, width=1)
    for poly in (EURASIA, AFRICA, NORTH_AMERICA, SOUTH_AMERICA, AUSTRALIA,
                 GREENLAND, UK, JAPAN, NEW_ZEALAND, MADAGASCAR):
        draw.polygon([ll_to_xy(lo, la) for lo, la in poly], fill=INK)
    for lon, lat, rx, ry in ISLANDS:
        cx, cy = ll_to_xy(lon, lat)
        sx = rx / 360 * (x1 - x0)
        sy = ry / 130 * (y1 - y0)
        draw.ellipse([cx - sx, cy - sy, cx + sx, cy + sy], fill=INK)
    # sea labels
    f = font(SERIF_I, 12)
    for s, lon, lat in (("PACIFIC", -138, 8), ("ATLANTIC", -35, 2),
                        ("INDIAN OCEAN", 82, -28)):
        cx, cy = ll_to_xy(lon, lat)
        draw.text((cx, cy), s, font=f, fill=GREY, anchor="mm")
    draw.text((x1 - 8, y1 - 8), "Sketch map — not to scale", font=font(SANS_R, 9),
              fill=GREY, anchor="rb")


def map_marker(draw, n, lon, lat, badge_xy, label=None, label_xy=None):
    """Red dot at the true place, numbered badge offset with leader line."""
    dx, dy = ll_to_xy(lon, lat)
    bx, by = badge_xy
    draw.line([(dx, dy), (bx, by)], fill=INK, width=1)
    draw.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=RED,
                 outline=PAPER, width=1)
    badge(draw, bx, by, n, r=11)
    if label and label_xy:
        # paper tag behind the label so it reads on black land and sea alike
        f_lab = font(SANS_B, 9)
        bbox = draw.textbbox(label_xy, label, font=f_lab)
        draw.rectangle([bbox[0] - 3, bbox[1] - 2, bbox[2] + 3, bbox[3] + 2],
                       fill=PAPER)
        draw.text(label_xy, label, font=f_lab, fill=INK)


def draw_satellite(draw, cx, cy, s=1.0):
    """Large readable satellite: body + panel wings + dish. s = scale."""
    bw, bh = 66 * s, 30 * s
    ww, wh = 84 * s, 24 * s
    gap = 6 * s
    # wings with panel grid lines
    for sign in (-1, 1):
        x_a = cx + sign * (bw / 2 + gap) if sign > 0 else cx - bw / 2 - gap - ww
        x_b = x_a + ww
        draw.rectangle([x_a, cy - wh / 2, x_b, cy + wh / 2], fill=INK)
        for i in range(1, 4):
            lx = x_a + ww * i / 4
            draw.line([(lx, cy - wh / 2), (lx, cy + wh / 2)], fill=PAPER, width=1)
        draw.line([(x_a, cy), (x_b, cy)], fill=PAPER, width=1)
    draw.rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], fill=INK)
    draw.rectangle([cx - bw / 2, cy - 3 * s, cx + bw / 2, cy + 3 * s], fill=RED)
    # dish on top + antenna
    draw.line([(cx + bw * 0.18, cy - bh / 2), (cx + bw * 0.32, cy - bh / 2 - 16 * s)],
              fill=INK, width=2)
    draw.ellipse([cx + bw * 0.32 - 7 * s, cy - bh / 2 - 24 * s,
                  cx + bw * 0.32 + 7 * s, cy - bh / 2 - 10 * s],
                 outline=RED, width=2)
    draw.line([(cx - bw * 0.3, cy - bh / 2), (cx - bw * 0.3, cy - bh / 2 - 12 * s)],
              fill=INK, width=2)
    draw.ellipse([cx - bw * 0.3 - 2.5 * s, cy - bh / 2 - 15 * s,
                  cx - bw * 0.3 + 2.5 * s, cy - bh / 2 - 10 * s], fill=RED)


def dashed_arc(draw, box, start_deg, end_deg, fill, width=2, step=6, on=7):
    """Dashed elliptical arc; angles in Pillow convention (deg, 3 o'clock, cw)."""
    import math
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    a = start_deg
    while a < end_deg:
        b = min(a + on, end_deg)
        pts = []
        t = a
        while t <= b:
            r = math.radians(t)
            pts.append((cx + rx * math.cos(r), cy + ry * math.sin(r)))
            t += step
        if len(pts) > 1:
            draw.line(pts, fill=fill, width=width)
        a = b + on


def draw_missile(draw, x, y, w, h):
    """Ballistic missile in flight, nose right, with blast + smoke trail.
    Drawn for the Kyiv headline ('Russian missiles strike Kyiv'), which
    is about missiles — a jet silhouette read as a paper dart before."""
    cy = y + h * 0.50
    body_h = h * 0.26
    nose_x = x + w * 0.96
    # body: long cylinder with a tapered nose cone
    draw.polygon([(x, cy - body_h / 2), (x + w * 0.72, cy - body_h / 2),
                  (nose_x, cy), (x + w * 0.72, cy + body_h / 2),
                  (x, cy + body_h / 2)], fill=INK)
    # red nose tip so the body reads at small size (a full-height paper
    # band across the body read as a gap splitting it in two, so no band)
    draw.polygon([(x + w * 0.86, cy - body_h * 0.28), (nose_x, cy),
                  (x + w * 0.86, cy + body_h * 0.28)], fill=RED)
    # tail fins: one up, one down, clearly separate from the body
    draw.polygon([(x + w * 0.06, cy - body_h / 2), (x + w * 0.16, cy - body_h / 2),
                  (x + w * 0.02, cy - h * 0.46)], fill=INK)
    draw.polygon([(x + w * 0.06, cy + body_h / 2), (x + w * 0.16, cy + body_h / 2),
                  (x + w * 0.02, cy + h * 0.46)], fill=INK)
    # exhaust flame at the rear + smoke trail curving behind
    draw.polygon([(x, cy - body_h * 0.32), (x - w * 0.11, cy),
                  (x, cy + body_h * 0.32)], fill=RED)
    for i in range(5):
        tx = x - w * 0.13 - i * 15
        ty = cy + (i % 2) * 5 - 2
        r = 3 - i * 0.4
        draw.ellipse([tx - r, ty - r, tx + r, ty + r], fill=GREY)
    # blast where the nose strikes
    blast(draw, nose_x + w * 0.05, cy, 13, fill=RED)


def draw_tanker(draw, x, y, w, h):
    """Supertanker side view with a mine blast at the bow."""
    hull_top = y + h * 0.42
    hull_bot = y + h * 0.78
    draw.polygon([(x, hull_top), (x + w * 0.86, hull_top),
                  (x + w * 0.97, hull_top + (hull_bot - hull_top) * 0.45),
                  (x + w * 0.90, hull_bot), (x + w * 0.04, hull_bot),
                  (x, hull_top + (hull_bot - hull_top) * 0.45)], fill=INK)
    draw.rectangle([x, hull_top, x + w, hull_top + 3], fill=RED)
    # bridge tower at stern (left), funnel, deck pipes
    draw.rectangle([x + w * 0.05, y + h * 0.10, x + w * 0.16, hull_top], fill=INK)
    draw.rectangle([x + w * 0.06, y + h * 0.10, x + w * 0.15, y + h * 0.18],
                   fill=PAPER)
    draw.rectangle([x + w * 0.20, y + h * 0.22, x + w * 0.24, hull_top], fill=INK)
    draw.rectangle([x + w * 0.20, y + h * 0.22, x + w * 0.24, y + h * 0.28],
                   fill=RED)
    for fx in (0.38, 0.55, 0.72):
        draw.rectangle([x + w * fx, y + h * 0.30, x + w * (fx + 0.05), hull_top],
                       fill=INK)
    # waves + mine + blast near the bow
    for wy, ww in ((hull_bot + 4, 1), (hull_bot + 9, 1)):
        pts = [(x + i * 8, y + wy + (3 if (i // 2) % 2 else -3))
               for i in range(int(w / 8) + 1)]
        draw.line(pts, fill=INK, width=ww)
    mx, my = x + w * 0.86, hull_bot + 8
    draw.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=RED)
    blast(draw, x + w * 0.97, y + h * 0.30, 11, fill=RED)


def draw_gaza_map(draw, x, y, w, h):
    """Schematic Gaza coast: sea left, land right, red Gaza strip."""
    sea_w = w * 0.34
    coast = [(x + sea_w, y + 2), (x + sea_w + 8, y + h * 0.35),
             (x + sea_w - 4, y + h * 0.7), (x + sea_w + 6, y + h - 2)]
    draw.line(coast, fill=INK, width=2)
    for wy in (y + h * 0.25, y + h * 0.55, y + h * 0.85):
        pts = [(x + 4 + i * 7, wy + (2 if (i // 2) % 2 else -2))
               for i in range(int(sea_w / 7))]
        draw.line(pts, fill=GREY, width=1)
    f = font(SANS_B, 8)
    draw.text((x + 4, y + 2), "MEDITERRANEAN", font=f, fill=GREY)
    draw.text((x + 4, y + 13), "SEA", font=f, fill=GREY)
    # Gaza strip: red band along the coast
    strip = [(x + sea_w + 2, y + h * 0.30), (x + sea_w + 16, y + h * 0.28),
             (x + sea_w + 12, y + h * 0.62), (x + sea_w - 2, y + h * 0.64)]
    draw.polygon(strip, fill=RED)
    draw.text((x + sea_w + 22, y + h * 0.36), "GAZA", font=font(SANS_B, 11),
              fill=INK)
    draw.text((x + sea_w + 22, y + h * 0.36 + 13), "STRIP", font=font(SANS_B, 8),
              fill=GREY)
    draw.text((x + w - 52, y + 2), "ISRAEL", font=f, fill=GREY)
    draw.text((x + w - 52, y + h - 11), "EGYPT", font=f, fill=GREY)
    draw.ellipse([x + sea_w + 6, y + h * 0.44, x + sea_w + 12, y + h * 0.44 + 6],
                 fill=PAPER, outline=INK, width=1)


def draw_truck_fire(draw, x, y, w, h):
    """Fuel tanker truck with a large flame over the tank."""
    road = y + h - 8
    draw.line([(x, road), (x + w, road)], fill=INK, width=2)
    # tank (rounded by ellipse ends)
    tx0, tx1 = x + w * 0.30, x + w * 0.92
    ty0, ty1 = y + h * 0.34, y + h * 0.72
    draw.rectangle([tx0, ty0, tx1, ty1], fill=INK)
    draw.ellipse([tx0 - 8, ty0, tx0 + 8, ty1], fill=INK)
    draw.rectangle([tx0, ty0 + (ty1 - ty0) * 0.38, tx1, ty0 + (ty1 - ty0) * 0.58],
                   fill=RED)
    # cab
    draw.rectangle([x + w * 0.04, y + h * 0.42, x + w * 0.28, y + h * 0.72],
                   fill=INK)
    draw.rectangle([x + w * 0.06, y + h * 0.46, x + w * 0.16, y + h * 0.58],
                   fill=PAPER)
    draw.rectangle([x + w * 0.18, y + h * 0.46, x + w * 0.26, y + h * 0.58],
                   fill=PAPER)
    # wheels
    for wx in (0.12, 0.42, 0.62, 0.84):
        cx = x + w * wx
        draw.ellipse([cx - 7, road - 12, cx + 7, road + 2], fill=INK)
        draw.ellipse([cx - 2.5, road - 7.5, cx + 2.5, road - 2.5], fill=PAPER)
    # flame over the tank: tall teardrop (narrow tip, wide base)
    fx = x + w * 0.62
    flame = [(fx, y - 6), (fx + 6, y + 2), (fx + 12, y + h * 0.24),
             (fx + 9, y + h * 0.36), (fx - 9, y + h * 0.36),
             (fx - 12, y + h * 0.24), (fx - 6, y + 2)]
    draw.polygon(flame, fill=RED)
    inner = [(fx, y + h * 0.12), (fx + 5, y + h * 0.30), (fx - 5, y + h * 0.30)]
    draw.polygon(inner, fill=PAPER)
    draw.text((x + w * 0.30, road + 3), "", font=font(SANS_R, 8), fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    f_top = font(SANS_B, 11)
    tracked(d, MX, 20, "THE DAILY PICTURE", f_top, INK, 1.8)
    s = "6 STORIES · 1 WORLD"
    tracked(d, RX - text_width_tracked(d, s, f_top, 1.8), 20, s, f_top, INK, 1.8)
    d.text((W / 2, 66), "THE WORLD IN ONE DAY", font=font(SERIF_B, 40),
           fill=INK, anchor="mm")
    d.text((W / 2, 104), "26 NOVEMBER 2026", font=font(SERIF_B, 36),
           fill=RED, anchor="mm")
    centered_tracked(d, W / 2, 126, "WORLD NEWS — THURSDAY 26 NOVEMBER 2026",
                     font(SANS_B, 11), INK, 1.6)
    rule(d, MX, RX, 140, 3)
    rule(d, MX, RX, 145, 1)

    # ---- world map -----------------------------------------------------
    f_sec = font(SANS_B, 11)
    tracked(d, MX, 152, "THE DAY ON THE MAP", f_sec, INK, 1.4)
    s2 = "NUMBERS MATCH THE STORIES BELOW"
    tracked(d, RX - text_width_tracked(d, s2, f_sec, 1.2), 152, s2, f_sec, RED, 1.2)
    draw_map(d)
    map_marker(d, 1, -77, 38.9, (282, 188), "WASHINGTON", (250, 202))
    map_marker(d, 2, 30.5, 50.4, (536, 182), "KYIV", (560, 168))
    map_marker(d, 3, 56.3, 26.6, (672, 222), "HORMUZ", (688, 212))
    map_marker(d, 4, 34.45, 31.5, (546, 254), "GAZA", (508, 246))
    map_marker(d, 5, 31.24, 30.06, (604, 260), "CAIRO", (618, 252))
    # SpaceX: orbit arc + mini satellite over the Pacific, badge 6
    dashed_arc(d, (620, 168, 970, 268), 195, 345, RED, width=2)
    draw_satellite(d, 878, 184, s=0.34)
    badge(d, 936, 182, 6, r=11)
    d.text((948, 172), "SPACE", font=font(SANS_B, 9), fill=INK)

    # ---- lead story: SpaceX (no. 6), full width -----------------------
    rule(d, MX, RX, 358, 3)
    LX0, LX1 = MX, 620
    badge(d, MX + 13, 384, 6, r=13)
    chip(d, MX + 32, 373, "SPACE")
    d.text((MX + 32 + 78, 378), "LEAD STORY · CLEARED WED 25 NOV",
           font=font(SANS_B, 10), fill=RED)
    head = ["SpaceX cleared for", "one million satellites"]
    f_head = font(SERIF_B, 38)
    check_lines(d, head, f_head, LX1 - LX0, "lead headline")
    y = 406
    for ln in head:
        d.text((LX0, y), ln, font=f_head, fill=INK)
        y += 46
    deck = ["FCC approves \u2018Starmind\u2019, a record orbital",
            "data-centre constellation; first satellite 2033."]
    f_deck = font(SANS_R, 16)
    check_lines(d, deck, f_deck, LX1 - LX0, "lead deck")
    y = 494
    for ln in deck:
        d.text((LX0, y), ln, font=f_deck, fill=INK)
        y += 22
    # scale stat: real, Reuters — ~60x all satellites now in orbit
    d.text((LX0, 538), "1,000,000", font=font(SERIF_B, 22), fill=RED)
    w_stat = d.textlength("1,000,000", font=font(SERIF_B, 22))
    d.text((LX0 + w_stat + 10, 542),
           "satellites — about 60\u00d7 all satellites in orbit today",
           font=font(SANS_R, 13), fill=INK)
    # lead illustration: Earth arc + big satellite + orbit.
    # The Earth disc is painted on its own layer and pasted only inside
    # the lead panel (x 640-988, y 366-560) so it can never cover the
    # stories below the lead.
    cx, cy = 814, 452
    earth = Image.new("RGB", (W, H), PAPER)
    ed = ImageDraw.Draw(earth)
    ed.ellipse([cx - 190, 505, cx + 190, 885], fill=INK)  # Earth arc
    ed.arc([cx - 190, 505, cx + 190, 885], 180, 360, fill=RED, width=2)
    for sx, sy in ((760, 545), (850, 540), (810, 552)):
        ed.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=PAPER)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rectangle([640, 366, RX, 560], fill=255)
    img.paste(earth, (0, 0), mask)
    dashed_arc(d, (668, 388, 960, 500), 180, 360, RED, width=2)
    for ax, ay in ((700, 409), (928, 409)):
        d.rectangle([ax - 4, ay - 4, ax + 4, ay + 4], fill=INK)
    draw_satellite(d, cx, cy, s=1.0)

    # ---- medium row: Trade (1) + Kyiv (2) ----------------------------
    rule(d, MX, RX, 566, 1)
    med_y = 574
    col_w = (RX - MX - 24) // 2  # 464
    for ci, (num, kicker, tag, hlines, dlines, kind) in enumerate([
        (1, "TRADE", "ANNOUNCED WED 25 NOV",
         ["Trump unveils new tariffs", "on 14 economies"],
         ["China 20% under deal, up to 40% if truce",
          "lapses; hearing set for 25 January."], "chart"),
        (2, "UKRAINE WAR", None,
         ["Russian missiles strike Kyiv;", "seven wounded"],
         ["Ukraine says it damaged five Russian jets",
          "at an airbase east of Moscow."], "jet"),
    ]):
        x0 = MX + ci * (col_w + 24)
        x1 = x0 + col_w
        # illustration band on top
        iy0, iy1 = med_y, med_y + 56
        if kind == "chart":
            _tariff_chart(d, x0, iy0, col_w, iy1 - iy0)
        else:
            draw_missile(d, x0 + 130, iy0 + 4, 210, 48)
        # kicker row
        ky = med_y + 64
        badge(d, x0 + 11, ky + 11, num, r=11)
        r_edge = chip(d, x0 + 28, ky, kicker, h=22)
        if tag:
            d.text((r_edge + 10, ky + 5), tag, font=font(SANS_B, 10), fill=RED)
        f_h = font(SERIF_B, 26)
        check_lines(d, hlines, f_h, col_w, f"medium {num} headline")
        y = ky + 28
        for ln in hlines:
            d.text((x0, y), ln, font=f_h, fill=INK)
            y += 29
        f_dd = font(SANS_R, 15)
        check_lines(d, dlines, f_dd, col_w, f"medium {num} deck")
        for ln in dlines:
            d.text((x0, y), ln, font=f_dd, fill=INK)
            y += 19
    vline(d, MX + col_w + 12, med_y, 756, 1, GREY)
    rule(d, MX, RX, 762, 1)

    # ---- small row: Energy (3), Gaza (4), Egypt (5) ------------------
    sm_y = 772
    sm_w = (RX - MX - 2 * 20) // 3  # 304
    small = [
        (3, "ENERGY", None,
         ["Tankers hit by mines", "near the Strait of Hormuz"],
         ["A supertanker carrying over",
          "2 million barrels was struck."], "tanker"),
        (4, "GAZA", None,
         ["Israeli strikes kill at least", "nine in Gaza"],
         ["A third straight night of attacks",
          "despite a year-old ceasefire."], "gaza"),
        (5, "EGYPT", "WED NIGHT 25 NOV",
         ["Fuel tanker fire kills 31", "near Cairo"],
         ["The blaze on the Ring Road chars",
          "27 vehicles; the driver is arrested."], "truck"),
    ]
    for ci, (num, kicker, tag, hlines, dlines, kind) in enumerate(small):
        x0 = MX + ci * (sm_w + 20)
        x1 = x0 + sm_w
        badge(d, x0 + 11, sm_y + 11, num, r=11)
        r_edge = chip(d, x0 + 28, sm_y, kicker, h=22)
        if tag:
            d.text((r_edge + 8, sm_y + 5), tag, font=font(SANS_B, 9), fill=RED)
        f_h = font(SERIF_B, 21)
        check_lines(d, hlines, f_h, sm_w, f"small {num} headline")
        y = sm_y + 46
        for ln in hlines:
            d.text((x0, y), ln, font=f_h, fill=INK)
            y += 24
        f_dd = font(SANS_R, 13)
        check_lines(d, dlines, f_dd, sm_w, f"small {num} deck")
        for ln in dlines:
            d.text((x0, y), ln, font=f_dd, fill=INK)
            y += 17
        iy0 = sm_y + 126
        if kind == "tanker":
            draw_tanker(d, x0, iy0, sm_w, 44)
        elif kind == "gaza":
            draw_gaza_map(d, x0, iy0, sm_w, 44)
        else:
            draw_truck_fire(d, x0, iy0, sm_w, 44)
        if ci < 2:
            vline(d, x1 + 10, sm_y, sm_y + 170, 1, GREY)

    # ---- sources line + footer ----------------------------------------
    d.text((MX, 952), "Sources: Reuters, AP, CNN \u2014 25\u201326 Nov 2026",
           font=font(SANS_R, 10), fill=GREY)
    d.rectangle([MX, 964, RX, 1004], fill=INK)
    d.text((W / 2, 984),
           "Six stories from Thursday 26 November 2026 \u00b7 Compiled from wire reports",
           font=font(SANS_R, 13), fill=PAPER, anchor="mm")

    img.save(OUT, optimize=True)
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")
    assert OUT.stat().st_size <= 1048576, "over 1 MiB"


def _tariff_chart(draw, x0, y0, w, h):
    """Horizontal bars, real proposed tariffs (USTR via Reuters, 25 Nov):
    China 20% under deal (dashed extension to 40% if the truce lapses),
    Vietnam 35% without a deal, EU / Japan / Korea 15%.
    Scale: 40% = 200 px, so 1% = 5 px."""
    bar_x = x0 + 84
    scale = 5.0
    rows = [("CHINA", 20, RED, 40), ("VIETNAM", 35, INK, None),
            ("EU \u00b7 JP \u00b7 KR", 15, INK, None)]
    f_n = font(SANS_B, 9)
    f_v = font(SANS_B, 10)
    for i, (name, val, color, dashed_to) in enumerate(rows):
        ry = y0 + 3 + i * 18
        lw = draw.textlength(name, font=f_n)
        draw.text((bar_x - 8 - lw, ry + 1), name, font=f_n, fill=INK)
        bar_len = val * scale
        draw.rectangle([bar_x, ry, bar_x + bar_len, ry + 11], fill=color)
        if dashed_to:
            # dashed red outline for the extension 20% -> 40%
            dx0, dx1 = bar_x + bar_len, bar_x + dashed_to * scale
            for xx in range(int(dx0), int(dx1), 6):
                draw.line([(xx, ry), (min(xx + 3, dx1), ry)], fill=RED, width=2)
                draw.line([(xx, ry + 11), (min(xx + 3, dx1), ry + 11)],
                          fill=RED, width=2)
            for yy in range(int(ry), int(ry + 11), 4):
                draw.line([(dx1, yy), (dx1, min(yy + 2, ry + 11))], fill=RED,
                          width=2)
            draw.text((bar_x + bar_len / 2, ry + 1), f"{val}%", font=f_v,
                      fill=PAPER)
            draw.text((dx1 + 6, ry + 1), "40% if truce lapses", font=f_v,
                      fill=RED)
        else:
            draw.text((bar_x + bar_len + 6, ry + 1), f"{val}%", font=f_v,
                      fill=INK)


if __name__ == "__main__":
    main()

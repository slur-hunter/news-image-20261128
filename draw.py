#!/usr/bin/env python3
"""Draw entry.png: a professional newspaper front page summing up
Saturday 28 November 2026 world news. 1024x1024, deterministic.

Layout order: masthead -> big-number strip -> region bars ->
4 full lead stories (2x2 grid) -> also-on list -> numbered world map
-> date-check box.

FIX RULE (v2): every illustration lives inside its own bordered box at
the bottom of its story cell, strictly below ALL text of that story.
No illustration element may touch, overlap or clip any text glyph.
Map pins are pushed apart until no two touch, with leader lines to
their true positions where a pin was moved.
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (176, 42, 42)
NAVY = (31, 58, 95)
GREY = (112, 109, 100)
LIGHT = (233, 228, 215)
OCEAN = (214, 226, 232)
LAND = (216, 209, 190)
LAND_EDGE = (150, 143, 125)
WHITE = (252, 250, 244)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_center(draw, cx, y, text, fnt, fill=INK):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return w


# ---------------------------------------------------------------- masthead
def masthead(d):
    d.line([(24, 18), (1000, 18)], fill=INK, width=2)
    draw_center(d, 512, 26, "THE WORLD IN ONE DAY", font(SERIF_B, 46), INK)
    draw_center(
        d, 512, 80,
        "Saturday 28 November 2026  ·  18 stories  ·  7 regions",
        font(SANS, 16), GREY,
    )
    d.line([(24, 104), (1000, 104)], fill=INK, width=3)
    d.line([(24, 109), (1000, 109)], fill=INK, width=1)


# ------------------------------------------------------------ number strip
STRIP = [
    ("7", "pupils killed in Afghan school blast"),
    ("33", "warplanes sent near Taiwan"),
    ("5.0", "quake rattles Los Angeles"),
    ("$13.1bn", "Black Friday online spend"),
    ("€556bn", "German budget for 2027"),
]


def number_strip(d):
    y0, y1 = 118, 168
    cell_w = 976 / 5
    for i, (num, label) in enumerate(STRIP):
        cx = 24 + cell_w * (i + 0.5)
        draw_center(d, cx, y0, num, font(SERIF_B, 30), RED if i % 2 == 0 else NAVY)
        draw_center(d, cx, y0 + 34, label, font(SANS, 11), GREY)
        if i:
            x = 24 + cell_w * i
            d.line([(x, y0 + 4), (x, y1 - 6)], fill=LIGHT, width=1)
    d.line([(24, y1), (1000, y1)], fill=INK, width=1)


# -------------------------------------------------------------- region bars
REGIONS = [
    ("ASIA", 4), ("EUROPE", 4), ("N. AMERICA", 4), ("MIDDLE EAST", 3),
    ("AFRICA", 1), ("S. AMERICA", 1), ("OCEANIA", 1),
]


def region_bars(d):
    y0 = 178
    cell_w = 976 / 7
    for i, (name, count) in enumerate(REGIONS):
        x = 24 + cell_w * i
        d.text((x + 4, y0), name, font=font(SANS_B, 11), fill=INK)
        d.text((x + cell_w - 22, y0), str(count), font=font(SANS_B, 11), fill=RED)
        bar_w = (cell_w - 26) * count / 4
        d.rectangle([x + 4, y0 + 16, x + 4 + bar_w, y0 + 24], fill=NAVY)
        d.rectangle([x + 4, y0 + 16, x + cell_w - 22, y0 + 24], outline=GREY, width=1)
    d.line([(24, 210), (1000, 210)], fill=INK, width=1)


# ------------------------------------------------------------ lead stories
# Each cell: headline (max 2 lines) + dateline/source + body (max 3 lines)
# + illustration box at the bottom. Text never enters the box; the box
# never reaches the text. All illustration drawing stays inside the box
# inset by 6 px, so no drawn element can touch a glyph.
STORIES = [
    {
        "headline": "BLAST BESIDE AFGHAN SCHOOL KILLS 7 PUPILS",
        "dateline": "ASADABAD, KUNAR — AP / REUTERS",
        "body": ("A blast beside a school in Asadabad killed seven pupils and "
                 "wounded others, officials said, as families gathered outside "
                 "the gates."),
        "art": "school",
    },
    {
        "headline": "TAIWAN VOTES AS CHINA SENDS 33 WARPLANES",
        "dateline": "TAIPEI — REUTERS",
        "body": ("Taiwan voted in local polls as China sent 33 warplanes near "
                 "the island, Taipei said, in the largest show of force on "
                 "polling day."),
        "art": "ballot",
    },
    {
        "headline": "5.0 QUAKE RATTLES LOS ANGELES",
        "dateline": "LOS ANGELES — CNN / USGS",
        "body": ("A magnitude 5.0 quake rattled Los Angeles, shaking buildings "
                 "across the city. No major damage or injuries were reported, "
                 "officials said."),
        "art": "skyline",
    },
    {
        "headline": "BLACK FRIDAY ONLINE SPEND HITS $13.1BN",
        "dateline": "NEW YORK — REUTERS / ADOBE",
        "body": ("US shoppers spent $13.1bn online on Black Friday, Adobe said, "
                 "a record for the day as discounts drew crowds to stores and "
                 "screens."),
        "art": "store",
    },
]


def draw_school(d, bx, by, bw, bh):
    """School facade, blast cloud kept to the right half of the box."""
    # ground
    d.line([(bx + 4, by + bh - 8), (bx + bw - 4, by + bh - 8)], fill=GREY, width=2)
    # school building, left half
    x0, y0 = bx + 10, by + bh - 34
    w, h = 62, 26
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(233, 224, 200), outline=INK, width=2)
    d.polygon([(x0 - 4, y0), (x0 + w / 2, y0 - 12), (x0 + w + 4, y0)], fill=RED, outline=INK)
    d.rectangle([x0 + 26, y0 + 12, x0 + 36, y0 + h], fill=NAVY, outline=INK)
    for wx in (x0 + 8, x0 + 44):
        d.rectangle([wx, y0 + 6, wx + 10, y0 + 12], fill=(180, 210, 225), outline=INK)
    # flag pole
    d.line([(x0 + w + 12, y0 - 12), (x0 + w + 12, y0 + h)], fill=INK, width=2)
    d.polygon([(x0 + w + 12, y0 - 12), (x0 + w + 24, y0 - 8), (x0 + w + 12, y0 - 4)],
              fill=RED, outline=INK)
    # tree and low fence fill the middle of the box, clear of the cloud
    tx0 = bx + 150
    d.line([(tx0, by + bh - 22), (tx0, by + bh - 8)], fill=(90, 70, 40), width=3)
    d.ellipse([tx0 - 12, by + bh - 36, tx0 + 12, by + bh - 18], fill=(70, 130, 70), outline=INK)
    d.ellipse([tx0 - 6, by + bh - 44, tx0 + 10, by + bh - 30], fill=(90, 150, 80), outline=INK)
    for fx in range(bx + 190, bx + 250, 10):
        d.line([(fx, by + bh - 16), (fx, by + bh - 8)], fill=INK, width=2)
    d.line([(bx + 188, by + bh - 13), (bx + 252, by + bh - 13)], fill=INK, width=1)
    # blast cloud, right half only, clear of the building and the box edge
    cx, cy = bx + bw - 42, by + 22
    for ox, oy, r, col in [(-14, 6, 11, (120, 120, 118)), (0, -2, 14, (150, 148, 142)),
                           (14, 6, 11, (120, 120, 118)), (0, 8, 12, (90, 88, 84)),
                           (-6, -10, 9, (200, 120, 60)), (8, -8, 8, (220, 150, 70))]:
        d.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r], fill=col, outline=INK)
    # debris dots below the cloud
    for ox, oy in [(-20, 26), (-8, 30), (6, 28), (18, 24)]:
        d.ellipse([cx + ox - 2, cy + oy - 2, cx + ox + 2, cy + oy + 2], fill=INK)


def draw_ballot(d, bx, by, bw, bh):
    """Ballot box centre-left, red sun top-right corner of the box."""
    # red sun, top-right, fully inside the box
    sx, sy, sr = bx + bw - 26, by + 24, 11
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=RED, outline=INK, width=2)
    for ang in range(0, 360, 45):
        import math
        x1 = sx + int(15 * math.cos(math.radians(ang)))
        y1 = sy + int(15 * math.sin(math.radians(ang)))
        x2 = sx + int(19 * math.cos(math.radians(ang)))
        y2 = sy + int(19 * math.sin(math.radians(ang)))
        d.line([(x1, y1), (x2, y2)], fill=RED, width=2)
    # ballot box, centre-left
    x0, y0 = bx + 16, by + bh - 30
    w, h = 56, 22
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=NAVY, outline=INK, width=2)
    d.rectangle([x0 + 20, y0 + 4, x0 + 36, y0 + 8], fill=PAPER, outline=INK)
    # ballot paper sliding into the slot
    d.polygon([(x0 + 24, y0 - 16), (x0 + 34, y0 - 16), (x0 + 32, y0 + 4), (x0 + 26, y0 + 4)],
              fill=WHITE, outline=INK)
    d.line([(x0 + 26, y0 - 10), (x0 + 32, y0 - 10)], fill=INK, width=1)
    d.line([(x0 + 26, y0 - 6), (x0 + 32, y0 - 6)], fill=INK, width=1)
    # small tick mark on the box front
    d.line([(x0 + 8, y0 + 12), (x0 + 12, y0 + 17), (x0 + 18, y0 + 7)], fill=WHITE, width=2)
    # second, smaller ballot box mid-box with its own ballot paper
    x1, y1 = bx + 130, by + bh - 24
    d.rectangle([x1, y1, x1 + 40, y1 + 16], fill=(90, 110, 150), outline=INK, width=2)
    d.rectangle([x1 + 14, y1 + 3, x1 + 26, y1 + 6], fill=PAPER, outline=INK)
    d.polygon([(x1 + 16, y1 - 12), (x1 + 26, y1 - 12), (x1 + 24, y1 + 3), (x1 + 18, y1 + 3)],
              fill=WHITE, outline=INK)


def draw_skyline(d, bx, by, bw, bh):
    """Shaking skyline: buildings of varied height with motion marks."""
    base = by + bh - 8
    d.line([(bx + 4, base), (bx + bw - 4, base)], fill=GREY, width=2)
    heights = [24, 34, 20, 38, 28, 18, 32, 26, 36, 22, 30]
    x = bx + 10
    for i, hgt in enumerate(heights):
        wdt = 20
        col = (190, 184, 168) if i % 2 == 0 else (160, 155, 140)
        d.rectangle([x, base - hgt, x + wdt, base], fill=col, outline=INK, width=2)
        for wy in range(base - hgt + 6, base - 4, 9):
            d.rectangle([x + 4, wy, x + 8, wy + 4], fill=(255, 230, 120))
            d.rectangle([x + 12, wy, x + 16, wy + 4], fill=(255, 230, 120))
        x += wdt + 6
    # shake marks in the gaps between buildings, inside the box
    for sx in (bx + 59, bx + 111, bx + 163, bx + 215, bx + 267):
        d.line([(sx, by + 6), (sx + 5, by + 10), (sx, by + 14), (sx + 5, by + 18)],
               fill=RED, width=2)


def draw_store(d, bx, by, bw, bh):
    """Black Friday storefront: awning, window, door, $13.1bn poster board,
    shopping bag. All inside the box."""
    # shop front, left and centre of the box
    x0, y0 = bx + 12, by + 5
    w, h = 170, 42
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(233, 224, 200), outline=INK, width=2)
    # striped awning
    for i in range(8):
        col = RED if i % 2 == 0 else WHITE
        d.rectangle([x0 + 2 + i * 21, y0 + 2, x0 + 2 + (i + 1) * 21, y0 + 11],
                    fill=col, outline=INK)
    # window
    d.rectangle([x0 + 8, y0 + 15, x0 + 70, y0 + 38], fill=(180, 210, 225), outline=INK)
    # door
    dx0 = x0 + 78
    d.rectangle([dx0, y0 + 15, dx0 + 34, y0 + 38], fill=NAVY, outline=INK)
    d.ellipse([dx0 + 28, y0 + 30, dx0 + 31, y0 + 33], fill=(255, 230, 120))
    # poster board with the $13.1bn figure, right of the door.
    # Its text is part of the drawing, centred inside the board,
    # clear of every other text element on the page.
    sign = "$13.1bn"
    sf = font(SANS_B, 10)
    sw = d.textlength(sign, font=sf)
    px0, py0 = x0 + 118, y0 + 15
    pw, ph = 48, 23
    d.rectangle([px0, py0, px0 + pw, py0 + ph], fill=(255, 230, 120), outline=INK)
    d.text((px0 + (pw - sw) / 2, py0 + 5), sign, font=sf, fill=INK)
    # shopping bag, right of the shop front
    bx0, by0 = bx + bw - 44, by + bh - 30
    d.polygon([(bx0, by0 + 6), (bx0 + 30, by0 + 6), (bx0 + 26, by0 + 24), (bx0 + 4, by0 + 24)],
              fill=RED, outline=INK)
    d.arc([bx0 + 8, by0 - 6, bx0 + 22, by0 + 10], 180, 360, fill=INK, width=2)
    # sale bunting across the empty middle of the box
    byy = by + 10
    d.line([(bx + 200, byy), (bx + bw - 60, byy)], fill=INK, width=1)
    for i, fx in enumerate(range(bx + 205, bx + bw - 60, 22)):
        col = RED if i % 2 == 0 else NAVY
        d.polygon([(fx, byy), (fx + 14, byy), (fx + 7, byy + 11)], fill=col, outline=INK)


ART = {"school": draw_school, "ballot": draw_ballot,
       "skyline": draw_skyline, "store": draw_store}


def lead_stories(d):
    cell_w, cell_h = 480, 200
    gap = 16
    origins = [(24, 218), (24 + cell_w + gap, 218),
               (24, 218 + cell_h + 12), (24 + cell_w + gap, 218 + cell_h + 12)]
    for story, (x, y) in zip(STORIES, origins):
        d.rectangle([x, y, x + cell_w, y + cell_h], outline=GREY, width=1)
        tx = x + 12
        tw = cell_w - 24
        # headline, max 2 lines
        lines = wrap(d, story["headline"], font(SERIF_B, 19), tw)[:2]
        hy = y + 8
        for line in lines:
            d.text((tx, hy), line, font=font(SERIF_B, 19), fill=INK)
            hy += 24
        # dateline / source
        dy = y + 8 + 2 * 24 + 2
        d.text((tx, dy), story["dateline"], font=font(SANS_B, 11), fill=RED)
        # body, max 3 lines
        by = dy + 17
        for line in wrap(d, story["body"], font(SANS, 12), tw)[:3]:
            d.text((tx, by), line, font=font(SANS, 12), fill=INK)
            by += 16
        text_bottom = by
        # illustration box: strictly below all text, with a clear gap
        box_y0 = y + cell_h - 62
        assert text_bottom + 4 <= box_y0, "text would touch the illustration box"
        box = (x + 10, box_y0, cell_w - 20, 52)
        d.rectangle([box[0], box[1], box[0] + box[2], box[1] + box[3]],
                    fill=WHITE, outline=GREY, width=1)
        ART[story["art"]](d, box[0], box[1], box[2], box[3])
    d.line([(24, 642), (1000, 642)], fill=INK, width=1)


# --------------------------------------------------------------- also-on
ALSO_ON = [
    (5, "Myanmar air strikes kill dozens, 20 at a wedding", "Reuters"),
    (6, "Saudi defences down Houthi missile aimed at Riyadh", "Reuters"),
    (7, "Conservatives end 12 years of Labor rule in Victoria", "Reuters"),
    (8, "Germany passes record €556bn budget for 2027", "Reuters"),
    (9, "US disables ship it says breached Iran blockade, Gulf of Oman", "Reuters"),
    (10, "Israeli strike kills two MSF staff in Gaza City", "MSF"),
    (11, "Peru helicopter crash kills eight in VRAEM valley", "AP"),
    (12, "Fourteen migrants found dead on boat off Canary Islands", "Reuters"),
    (13, "Canada top court upholds Quebec religious-symbols ban", "Reuters"),
    (14, "Norse Atlantic files for bankruptcy, halts flights", "Reuters"),
    (15, "OpenAI counter-sues Apple over trade secrets", "Reuters"),
    (16, "N. Korean hackers launder $6.3bn crypto haul", "Reuters"),
    (17, "Uganda starts Africa's first mRNA Ebola vaccine trial", "Reuters"),
    (18, "Brentford thrash Man Utd 4–0 on Pochettino's home debut", "Reuters"),
]


def also_on(d):
    d.text((24, 652), "ALSO ON — THE REST OF THE DAY", font=font(SANS_B, 13), fill=INK)
    d.line([(24, 670), (1000, 670)], fill=GREY, width=1)
    fnt = font(SANS, 11)
    row_h = 15
    for col in range(2):
        x = 24 + col * 488
        for row in range(7):
            n, text, src = ALSO_ON[col * 7 + row]
            line = f"{n}. {text} — {src}"
            y = 678 + row * row_h
            # one line each; shrink the font only if a line would overflow
            f = fnt
            while d.textlength(line, font=f) > 476 and f.size > 9:
                f = font(SANS, f.size - 1)
            d.text((x, y), line, font=f, fill=INK)
    d.line([(24, 790), (1000, 790)], fill=INK, width=1)


# ------------------------------------------------------------------- map
# Rough continent outlines in (lon, lat). Recognisable, not precise.
CONTINENTS = [
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 58),
     (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
     (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9),
     (-80, 8), (-77, 7), (-79, 9), (-82, 12), (-84, 16), (-87, 21),
     (-90, 21), (-91, 19), (-97, 26), (-93, 30), (-89, 30), (-84, 30),
     (-81, 26), (-80, 32), (-76, 35), (-75, 39), (-74, 40), (-70, 42),
     (-68, 44), (-65, 44), (-60, 47), (-55, 47), (-60, 50), (-65, 50),
     (-68, 52), (-70, 55), (-75, 58), (-78, 62), (-85, 66), (-90, 66),
     (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68)],
    [(-58, 64), (-52, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70),
     (-20, 74), (-25, 76), (-40, 78), (-55, 76), (-60, 74), (-58, 70)],
    [(-77, 7), (-75, 10), (-72, 12), (-64, 10), (-60, 8), (-55, 6),
     (-52, 5), (-50, 0), (-44, -3), (-38, -5), (-35, -8), (-38, -13),
     (-40, -20), (-48, -25), (-52, -32), (-58, -38), (-65, -41), (-68, -50),
     (-70, -54), (-74, -50), (-73, -40), (-72, -30), (-70, -20), (-77, -12),
     (-80, -6), (-81, -2), (-80, 1), (-77, 4)],
    [(-17, 15), (-16, 20), (-13, 27), (-10, 31), (-5, 35), (0, 36),
     (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (37, 22),
     (39, 18), (40, 15), (43, 11), (48, 11), (51, 10), (46, 5), (42, 0),
     (40, -5), (40, -10), (36, -18), (32, -26), (28, -33), (20, -35),
     (17, -32), (15, -27), (12, -18), (12, -10), (9, -1), (9, 4),
     (-8, 4), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-1, 49),
     (2, 51), (5, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62),
     (10, 64), (13, 66), (18, 69), (25, 71), (30, 70), (35, 68), (40, 68),
     (45, 68), (50, 69), (55, 68), (60, 69), (68, 73), (75, 73), (80, 73),
     (90, 75), (100, 76), (110, 74), (120, 73), (130, 72), (140, 72),
     (150, 70), (160, 70), (170, 67), (178, 65), (178, 62), (170, 60),
     (162, 58), (158, 52), (150, 59), (142, 55), (140, 50), (135, 44),
     (130, 42), (127, 40), (122, 38), (120, 34), (122, 30), (120, 25),
     (115, 22), (110, 20), (108, 18), (105, 10), (103, 8), (100, 6),
     (98, 10), (95, 15), (92, 21), (88, 22), (85, 19), (80, 15), (77, 8),
     (75, 12), (72, 20), (68, 22), (65, 25), (60, 25), (57, 26), (54, 26),
     (52, 28), (50, 29), (48, 30), (44, 29), (42, 27), (40, 31), (38, 36),
     (35, 36), (32, 36), (30, 36), (26, 38), (23, 36), (22, 37), (19, 40),
     (16, 38), (12, 42), (10, 44), (8, 44), (3, 43), (0, 40), (-2, 37),
     (-6, 36), (-9, 37)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-3, 50)],
    [(113, -22), (114, -30), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (136, -12), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
     (141, 42), (143, 44), (145, 44), (142, 42), (140, 39), (138, 36),
     (136, 34), (133, 34), (131, 32)],
    [(167, -45), (170, -43), (174, -41), (175, -38), (177, -38), (174, -36),
     (173, -35), (168, -46)],
]

# story number -> (lon, lat) of its place
PINS = {
    1: (71.15, 34.87),    # Asadabad, Kunar
    2: (121.56, 25.03),   # Taipei
    3: (-118.24, 34.05),  # Los Angeles
    4: (-74.0, 40.7),     # New York
    5: (96.0, 20.0),      # Myanmar
    6: (46.7, 24.7),      # Riyadh
    7: (144.96, -37.8),   # Melbourne, Victoria
    8: (13.4, 52.5),      # Berlin
    9: (58.0, 24.5),      # Gulf of Oman
    10: (34.47, 31.5),    # Gaza City
    11: (-73.8, -12.5),   # VRAEM valley, Peru
    12: (-15.6, 28.3),    # Canary Islands
    13: (-75.7, 45.4),    # Ottawa
    14: (10.75, 59.9),    # Oslo
    15: (-122.03, 37.32), # Cupertino
    16: (125.75, 39.03),  # Pyongyang
    17: (32.58, 0.35),    # Kampala, Uganda
    18: (-0.3, 51.48),    # Brentford, London
}

MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 24, 812, 1000, 948
LAT_TOP, LAT_BOT = 84.0, -58.0
PIN_R = 8
PIN_MIN_SEP = 26


def project(lon, lat):
    x = MAP_X0 + (lon + 180.0) / 360.0 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * (MAP_Y1 - MAP_Y0)
    return [x, y]


def separate_pins(pos):
    """Push pins apart until every pair is >= PIN_MIN_SEP apart.
    Returns {n: (x, y)} display positions; true positions kept for
    leader lines."""
    import math
    pts = {n: project(lon, lat) for n, (lon, lat) in pos.items()}
    for _ in range(300):
        moved = False
        nums = sorted(pts)
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                a, b = nums[i], nums[j]
                dx = pts[b][0] - pts[a][0]
                dy = pts[b][1] - pts[a][1]
                dist = math.hypot(dx, dy)
                if dist < PIN_MIN_SEP and dist > 0.01:
                    push = (PIN_MIN_SEP - dist) / 2 + 0.5
                    ux, uy = dx / dist, dy / dist
                    pts[a][0] -= ux * push
                    pts[a][1] -= uy * push
                    pts[b][0] += ux * push
                    pts[b][1] += uy * push
                    moved = True
                elif dist <= 0.01:
                    pts[b][0] += PIN_MIN_SEP
                    moved = True
        # clamp inside the map frame
        for n in pts:
            pts[n][0] = max(MAP_X0 + PIN_R + 1, min(MAP_X1 - PIN_R - 1, pts[n][0]))
            pts[n][1] = max(MAP_Y0 + PIN_R + 1, min(MAP_Y1 - PIN_R - 1, pts[n][1]))
        if not moved:
            break
    return pts


def world_map(d):
    d.text((24, 798), "THE WORLD IN NUMBERS — 18 STORIES, 7 REGIONS",
           font=font(SANS_B, 13), fill=INK)
    d.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=OCEAN, outline=GREY, width=1)
    for poly in CONTINENTS:
        pts = [tuple(project(lon, lat)) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    true_pos = {n: project(lon, lat) for n, (lon, lat) in PINS.items()}
    disp = separate_pins(PINS)
    # verify the separation holds (hard fail in the build, not silent)
    import math
    nums = sorted(disp)
    min_sep = min(
        math.hypot(disp[a][0] - disp[b][0], disp[a][1] - disp[b][1])
        for i, a in enumerate(nums) for b in nums[i + 1:]
    )
    assert min_sep >= PIN_MIN_SEP - 0.5, f"pins too close: {min_sep:.1f}px"
    # leader lines first (under the pins)
    for n in nums:
        tx, ty = true_pos[n]
        dx, dy = disp[n]
        if math.hypot(dx - tx, dy - ty) > 4:
            d.line([(tx, ty), (dx, dy)], fill=GREY, width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=RED)
    # pins on top
    nf = font(SANS_B, 10)
    for n in nums:
        x, y = disp[n]
        d.ellipse([x - PIN_R, y - PIN_R, x + PIN_R, y + PIN_R],
                  fill=WHITE, outline=RED, width=2)
        label = str(n)
        w = d.textlength(label, font=nf)
        d.text((x - w / 2, y - 6), label, font=nf, fill=INK)
    return min_sep


# ------------------------------------------------------------ date check
def date_check(d):
    y0, y1 = 958, 1012
    d.rectangle([24, y0, 1000, y1], outline=RED, width=2)
    d.text((36, y0 + 6), "DATE CHECK — NOT 28 NOVEMBER",
           font=font(SANS_B, 11), fill=RED)
    text = ("Left out on purpose: Argentina's central-bank ban (Thu 26 Nov)  ·  "
            "the Iowa Army blast (Wed 25 Nov)  ·  Spain's snap election "
            "(Sun 29 Nov). These belong to other days, not this one.")
    fnt = font(SANS, 11)
    for i, line in enumerate(wrap(d, text, fnt, 976 - 24)):
        d.text((36, y0 + 24 + i * 15), line, font=fnt, fill=INK)


# ------------------------------------------------------------------ main
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    masthead(d)
    number_strip(d)
    region_bars(d)
    lead_stories(d)
    also_on(d)
    min_sep = world_map(d)
    date_check(d)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    size = os.path.getsize(out)
    assert size <= 1048576, f"entry.png too large: {size} bytes"
    print(f"entry.png: {W}x{H}, {size} bytes, min pin separation {min_sep:.1f}px")
    print("sha256:", hashlib.sha256(open(out, "rb").read()).hexdigest())


if __name__ == "__main__":
    build()

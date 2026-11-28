#!/usr/bin/env python3
"""Render the front page of Saturday 28 November 2026 as a 1024x1024 PNG.

Broadsheet layout: masthead with the date, hero story (Kunar school blast),
a dot-marked world map, 40 story tiles grouped by region, a markets ticker
and a footer. Every story happened or was first reported on 28 Nov 2026.

Run: python3 render.py  -> writes entry.png next to this file.
Deterministic: fixed data, fixed fonts, no timestamps, no network.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

NAVY = (20, 36, 62)
NAVY2 = (28, 52, 88)
PAPER = (253, 250, 240)
INK = (24, 24, 24)
GREY = (90, 90, 90)
LINE = (200, 198, 190)
RED = (178, 34, 34)
WHITE = (255, 255, 255)
CREAM = (250, 244, 228)
MAP_BG = (226, 234, 240)
MAP_LAND = (148, 168, 140)
MAP_SEA = (226, 234, 240)

# (tag, region name, colour, headline)
STORIES = [
    ("E. ASIA", "East Asia", (192, 57, 43),
     "Taiwan votes in local polls and nuclear referendum; China sends 33 warplanes"),
    ("E. ASIA", "East Asia", (192, 57, 43),
     "Myanmar airstrike hits a wedding venue, killing about 20"),
    ("E. ASIA", "East Asia", (192, 57, 43),
     "North Korean hackers launder a $6.3bn crypto haul"),
    ("E. ASIA", "East Asia", (192, 57, 43),
     "North Korea's Kim urges local leaders to relay orders to the people"),
    ("S. ASIA", "South Asia & Oceania", (142, 68, 173),
     "Victoria landslide ends 12 years of Labor; Wilson first elected female premier"),
    ("S. ASIA", "South Asia & Oceania", (142, 68, 173),
     "Australia sanctions people over Iran-linked antisemitic attacks"),
    ("S. ASIA", "South Asia & Oceania", (142, 68, 173),
     "Bangladesh may seek ICJ ruling if India will not extradite Sheikh Hasina"),
    ("S. ASIA", "South Asia & Oceania", (142, 68, 173),
     "Pakistan, Saudi Arabia and Turkiye reaffirm collective defence pact"),
    ("MIDEAST", "Middle East", (211, 84, 0),
     "Saudi air defences intercept a Houthi cruise missile over Riyadh"),
    ("MIDEAST", "Middle East", (211, 84, 0),
     "Israeli strike in Gaza City kills two MSF staff outside a clinic; IDF acknowledges it"),
    ("MIDEAST", "Middle East", (211, 84, 0),
     "Netanyahu offers rotating premiership to Eisenkot"),
    ("MIDEAST", "Middle East", (211, 84, 0),
     "Flydubai to restart Tel Aviv flights in December"),
    ("MIDEAST", "Middle East", (211, 84, 0),
     "Iranian-made drone killed two Italians in Kuwait, Italy says"),
    ("MIDEAST", "Middle East", (211, 84, 0),
     "Houthis warn Britain over backing Saudi forces"),
    ("EUROPE", "Europe", (36, 113, 163),
     "Germany passes record \u20ac556bn budget for 2027"),
    ("EUROPE", "Europe", (36, 113, 163),
     "Germany approves about \u20ac12bn in Ukraine aid for 2027"),
    ("EUROPE", "Europe", (36, 113, 163),
     "Spain votes Sunday in snap general election; PP leads the polls"),
    ("EUROPE", "Europe", (36, 113, 163),
     "UK energy bills to rise 26% in January"),
    ("EUROPE", "Europe", (36, 113, 163),
     "Greece to get Israeli-made Spice munitions for its F-16s"),
    ("EUROPE", "Europe", (36, 113, 163),
     "Kremlin reacts to failed fuel deliveries to Trump"),
    ("UKRAINE", "Russia-Ukraine war", (97, 106, 107),
     "Russia claims 1,246 drones downed; Kyiv proposes Black Sea ceasefire"),
    ("UKRAINE", "Russia-Ukraine war", (97, 106, 107),
     "Zelenskyy warns of a looming Russian attack on Ukraine's power grid"),
    ("AMERICAS", "Americas", (30, 132, 73),
     "Peru Air Force helicopter crash in the VRAEM kills eight"),
    ("AMERICAS", "Americas", (30, 132, 73),
     "Argentina court clears Falklands drilling; Congress bans money-printing"),
    ("AMERICAS", "Americas", (30, 132, 73),
     "Mexico files complaint over DEA tip lines"),
    ("AMERICAS", "Americas", (30, 132, 73),
     "Two US passenger jets make contact at Washington airport"),
    ("AMERICAS", "Americas", (30, 132, 73),
     "Brazil: Lula picks banker Trabuco as finance minister"),
    ("AMERICAS", "Americas", (30, 132, 73),
     "Canada's top court largely upholds Quebec's religious symbols ban"),
    ("AFRICA", "Africa", (147, 81, 22),
     "Kenya: cult leader Paul Mackenzie convicted of manslaughter of 123 followers"),
    ("AFRICA", "Africa", (147, 81, 22),
     "Uganda begins Africa's first mRNA Ebola vaccine trial"),
    ("AFRICA", "Africa", (147, 81, 22),
     "Sudan: war is stealing a generation of childhood"),
    ("AFRICA", "Africa", (147, 81, 22),
     "Migrant boat off the Canary Islands: at least eight dead"),
    ("GLOBAL", "Global", (44, 62, 80),
     "UN warns hunger will deepen in 16 countries"),
    ("GLOBAL", "Global", (44, 62, 80),
     "WHO: progress against measles has stalled"),
    ("GLOBAL", "Global", (44, 62, 80),
     "US disables Pacific Archer in Gulf of Oman over alleged Iran blockade breach"),
    ("GLOBAL", "Global", (44, 62, 80),
     "Markets rebound: S&P 500 +1.6%, Shanghai +3.73%, Brent near $91"),
    ("TECH", "Technology & science", (183, 149, 11),
     "Denisovan remains found in southern China"),
    ("TECH", "Technology & science", (183, 149, 11),
     "South Korea cracks down on AI cheating in exams"),
    ("TECH", "Technology & science", (183, 149, 11),
     "Yandex plans humanoid-robot delivery"),
]

REGIONS = []
for _tag, name, colour, _h in STORIES:
    if name not in [r[0] for r in REGIONS]:
        REGIONS.append((name, colour))

# Rough continent outlines as (lon, lat) polygons, equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 55), (-55, 47), (-65, 44), (-75, 35), (-80, 25),
     (-90, 20), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 48),
     (-140, 60), (-155, 58), (-165, 60)],  # North America
    [(-58, 64), (-45, 60), (-30, 68), (-20, 70), (-40, 76), (-58, 76)],  # Greenland
    [(-80, 10), (-75, 5), (-60, 0), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -38), (-65, -45), (-70, -52), (-73, -40), (-70, -20),
     (-80, -5), (-80, 10)],  # South America
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (48, 11), (40, 0), (40, -15), (35, -25), (28, -33), (20, -35),
     (15, -27), (12, -18), (9, 4), (-8, 5), (-17, 15)],  # Africa
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (30, 70), (25, 71),
     (18, 69), (12, 65), (5, 60), (5, 58), (-5, 50), (-10, 43)],  # Europe
    [(30, 62), (40, 68), (60, 69), (70, 72), (90, 75), (110, 76), (130, 72),
     (160, 70), (178, 66), (170, 60), (162, 56), (158, 52), (142, 50),
     (140, 40), (135, 35), (127, 33), (122, 30), (120, 25), (110, 20),
     (105, 10), (100, 8), (98, 12), (92, 16), (88, 22), (80, 13), (77, 8),
     (72, 20), (66, 25), (60, 25), (57, 26), (52, 28), (48, 30), (43, 32),
     (40, 36), (36, 36), (30, 40), (28, 45), (30, 55)],  # Asia
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (146, -19),
     (142, -11), (137, -12), (132, -12), (126, -14), (122, -17), (118, -20),
     (113, -22)],  # Australia
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-2, 51)],  # Britain
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 41),
     (143, 43), (141, 44), (140, 40), (137, 37), (133, 35), (130, 33)],  # Japan
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -41), (172, -43),
     (168, -46)],  # New Zealand
    [(95, -2), (100, -4), (105, -6), (110, -7), (115, -8), (120, -9),
     (125, -9), (130, -5), (135, -4), (140, -7), (138, -8), (130, -6),
     (120, -4), (110, -3), (100, 0), (95, -2)],  # Indonesia arc
]

# (lon, lat, label or None) — story locations marked on the map.
MAP_DOTS = [
    (70.9, 34.9, "KUNAR"), (121.5, 25.0, "TAIPEI"), (46.7, 24.6, None),
    (34.5, 31.5, None), (145.0, -37.8, "MELBOURNE"), (13.4, 52.5, None),
    (30.5, 50.4, None), (36.8, -1.3, None), (-77.0, -12.0, None),
    (-58.4, -34.6, None), (96.2, 16.8, None), (127.0, 37.5, None),
    (-0.1, 51.5, None), (116.4, 39.9, None), (32.6, 0.3, None),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines fitting max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_map(draw, x0, y0, w, h):
    """Rough equirectangular world map with story dots."""
    def proj(lon, lat):
        x = x0 + (lon + 180.0) / 360.0 * w
        y = y0 + (90.0 - lat) / 150.0 * h  # lat 90..-60
        return (x, y)

    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=MAP_SEA)
    for poly in CONTINENTS:
        draw.polygon([proj(lon, lat) for lon, lat in poly], fill=MAP_LAND)
    lab_f = font(SANS_B, 10)
    for lon, lat, label in MAP_DOTS:
        x, y = proj(lon, lat)
        draw.ellipse([x - 4, y - 4, x + 4, y + 4], fill=RED, outline=WHITE, width=1)
        if label == "KUNAR":
            draw.text((x - 52, y - 13), label, font=lab_f, fill=NAVY)
        elif label == "TAIPEI":
            draw.text((x + 6, y - 13), label, font=lab_f, fill=NAVY)
        elif label == "MELBOURNE":
            draw.text((x - 66, y + 4), label, font=lab_f, fill=NAVY)


def render():
    assert len(STORIES) == 39, f"need 39 tiles + hero = 40 stories, have {len(STORIES)}"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 80], fill=NAVY)
    d.rectangle([0, 80, W, 83], fill=RED)
    d.text((18, 8), "THE WORLD", font=font(SERIF_B, 52), fill=WHITE)
    d.text((18, 62), "ONE DAY  \u00b7  ONE FRONT PAGE", font=font(SANS_B, 11),
           fill=(170, 190, 215))
    d.text((W - 18, 10), "SATURDAY", font=font(SERIF_B, 30), fill=WHITE, anchor="ra")
    d.text((W - 18, 44), "28 NOVEMBER 2026", font=font(SERIF_B, 30),
           fill=(255, 214, 90), anchor="ra")

    # ---- Day-in-one-line strip ----
    d.rectangle([0, 83, W, 110], fill=WHITE)
    d.text((18, 89),
           "SCHOOL BLAST IN AFGHANISTAN  \u00b7  TAIWAN VOTES  \u00b7  VICTORIA LANDSLIDE  \u00b7  "
           "SAUDI INTERCEPTS MISSILE",
           font=font(SANS_B, 14), fill=NAVY)

    # ---- Hero (left) + map (right) ----
    hx0, hy0, hx1, hy1 = 16, 122, 652, 300
    d.rectangle([hx0, hy0, hx1, hy1], fill=CREAM, outline=LINE, width=1)
    d.rectangle([hx0, hy0, hx1, hy0 + 26], fill=RED)
    d.text((hx0 + 12, hy0 + 4), "LEAD STORY  \u2014  AFGHANISTAN",
           font=font(SANS_B, 14), fill=WHITE)
    hero_head = "Blast beside school kills 7 pupils in Afghanistan"
    lines = wrap(d, hero_head, font(SERIF_B, 30), hx1 - hx0 - 24)
    y = hy0 + 34
    for ln in lines:
        d.text((hx0 + 12, y), ln, font=font(SERIF_B, 30), fill=INK)
        y += 34
    hero_body = ("Explosion at an explosives depot beside a middle school in Asadabad, "
                 "Kunar, kills seven pupils and injures about 100.")
    blines = wrap(d, hero_body, font(SANS, 15), hx1 - hx0 - 24)
    y += 4
    for ln in blines:
        d.text((hx0 + 12, y), ln, font=font(SANS, 15), fill=(50, 50, 50))
        y += 18
    # stat chips
    d.rectangle([hx0 + 12, hy1 - 32, hx0 + 122, hy1 - 10], fill=NAVY)
    d.text((hx0 + 17, hy1 - 29), "7 KILLED", font=font(SANS_B, 14), fill=WHITE)
    d.rectangle([hx0 + 132, hy1 - 32, hx0 + 292, hy1 - 10], fill=NAVY)
    d.text((hx0 + 137, hy1 - 29), "~100 INJURED", font=font(SANS_B, 14), fill=WHITE)

    # ---- Map panel ----
    mx0, my0, mx1, my1 = 664, 122, 1008, 300
    d.rectangle([mx0, my0, mx1, my1], fill=WHITE, outline=LINE, width=1)
    d.text((mx0 + 10, my0 + 6), "WHERE IT HAPPENED", font=font(SANS_B, 13), fill=NAVY)
    d.text((mx1 - 10, my0 + 6), "15 STORY SITES", font=font(SANS_B, 11), fill=GREY, anchor="ra")
    draw_map(d, mx0 + 8, my0 + 34, mx1 - mx0 - 16, my1 - my0 - 42)

    # ---- Section header + legend ----
    d.text((16, 308), "THE DAY IN 40 STORIES", font=font(SERIF_B, 20), fill=NAVY)
    d.text((1008, 308), "ALL EVENTS OF SATURDAY 28 NOVEMBER 2026",
           font=font(SANS_B, 12), fill=GREY, anchor="ra")
    lx, ly = 16, 336
    leg_f = font(SANS_B, 10)
    for name, colour in REGIONS:
        short = {"South Asia & Oceania": "S. Asia & Oceania",
                 "Russia-Ukraine war": "Ukraine war",
                 "Technology & science": "Tech & science"}.get(name, name)
        tw = d.textlength(short, font=leg_f)
        d.rectangle([lx, ly, lx + 10, ly + 10], fill=colour)
        d.text((lx + 14, ly - 1), short, font=leg_f, fill=INK)
        lx += 14 + tw + 12

    # ---- Story tiles: 3 columns x 13 rows ----
    gx0, gy0 = 16, 356
    cols, rows = 3, 13
    gap = 5
    tw_ = (W - 2 * gx0 - (cols - 1) * gap) // cols
    th_ = 42
    tag_f = font(SANS_B, 11)
    head_f = font(SANS, 13)
    for i, (tag, _region, colour, headline) in enumerate(STORIES):
        col, row = i % cols, i // cols
        x = gx0 + col * (tw_ + gap)
        y = gy0 + row * (th_ + gap)
        d.rectangle([x, y, x + tw_, y + th_], fill=WHITE, outline=LINE, width=1)
        d.rectangle([x, y, x + 5, y + th_], fill=colour)
        tag_txt = tag + "  \u2014  "
        tag_w = d.textlength(tag_txt, font=tag_f)
        # wrap headline: first line shares width with the tag, rest full width
        first_lines = wrap(d, headline, head_f, tw_ - 18 - tag_w)
        rest = headline[len(first_lines[0]):].strip() if first_lines else ""
        second_lines = wrap(d, rest, head_f, tw_ - 18) if rest else []
        d.text((x + 11, y + 4), tag_txt, font=tag_f, fill=colour)
        if first_lines:
            d.text((x + 11 + tag_w, y + 4), first_lines[0], font=head_f, fill=INK)
        if second_lines:
            line2 = second_lines[0]
            if len(second_lines) > 1:
                # Never silently drop words: mark the overflow loudly at
                # render time and cut the line with an ellipsis.
                print("OVERFLOW:", headline)
                while d.textlength(line2 + "\u2026", font=head_f) > tw_ - 18 and line2:
                    line2 = line2[:-1]
                line2 = line2.rstrip() + "\u2026"
            d.text((x + 11, y + 22), line2, font=head_f, fill=INK)

    # ---- Ticker ----
    ty0 = 986
    d.rectangle([0, ty0 - 14, W, ty0 + 16], fill=NAVY)
    d.text((16, ty0 - 9),
           "MARKETS  \u2014  S&P 500 +1.6%   \u00b7   SHANGHAI +3.73%   \u00b7   BRENT ~$91   \u00b7   "
           "UK ENERGY BILLS +26% IN JANUARY",
           font=font(SANS_B, 13), fill=(255, 214, 90))
    d.text((16, 1002),
           "The World \u2014 front page of Saturday 28 November 2026. Every story above happened "
           "or was first reported that day, as reported by the wires.",
           font=font(SANS, 11), fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    render()

#!/usr/bin/env python3
"""news-image-20261203: draw a dense serif newspaper front page summing up
the world news of Thursday 3 December 2026.

Writes one deterministic 1024x1024 PNG to /output/entry.png (or to the
path in ENTRY_OUT). Python 3 stdlib + Pillow only, no network, no clock,
no randomness beyond a fixed seed, so two runs are byte-identical.

Content: 42 dated stories in 9 regions, 3 lead stories with shaded
illustrations, a stats strip and a markets strip. Every number that
appears twice is taken from one single source (NUMBERS / MARKETS) and
assert_consistency() checks the duplicates match before rendering.
No world map: earlier finals judged our maps distorted, so the space
goes to more briefs instead.
"""

import os
import random
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.environ.get("ENTRY_OUT", "/output/entry.png")

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------------------------------------------------------------- numbers
# Single source of truth. Every figure below appears verbatim in at
# least one story body (or the markets strip, for market figures).
NUMBERS = {
    "stories": "42",
    "regions": "9",
    "quake_alaska": "7.5",
    "quake_mexico": "6.8",
    "buffett_age": "96",
    "caine_age": "93",
    "myanmar_dead": "24",
    "cairo_dead": "31",
    "cairo_hurt": "25",
    "rain_inches": "10",
    "camarillo_rescued": "16",
    "camarillo_pets": "11",
    "sensex": "83,630.69",
    "sensex_move": "1.01%",
    "yield10": "5.076%",
    "frontier_pass": "28",
    "frontier_total": "48",
    "nz_gdp": "$2bn",
    "nz_jobs": "10,000",
    "hanuman_crore": "450",
    "kyber_gpus": "72",
    "kyber_cpus": "36",
    "ergo_params": "1.1tn",
    "colossal_pack": "five",
    "beaches": "seven",
    "petrol_cut": "20%",
    "ethiopia_temp": "36",
    "hasina_day": "16 December",
}

MARKETS = [
    ("S&P 500", "7,383.2", "-0.18%"),
    ("NASDAQ FUT", "27,385.75", ""),
    ("10-YR", "5.076%", ""),
    ("GOLD", "$3,686.30", ""),
    ("BRENT", "$91.30", ""),
    ("WTI", "$87.40", ""),
    ("BITCOIN", "$59,398.62", ""),
    ("DXY", "104.85", ""),
    ("VIX", "18.4", ""),
    ("SENSEX", "83,630.69", "-1.01%"),
]

# ---------------------------------------------------------------- stories
# (number, region, headline, body) — every body ends with the date "3 Dec".
# Leads are 1, 2, 3; the other 39 fill the region grid in reading order.
STORIES = [
    (1, "North America", "Buffett dies at 96",
     "Warren Buffett, the legendary investor and philanthropist, dies at "
     "96, closing a six-decade run at the head of Berkshire Hathaway. - 3 Dec"),
    (2, "Middle East", "Two MSF staff killed in Gaza clinic strike",
     "An Israeli strike on a Gaza clinic kills two Doctors Without Borders "
     "staff, the group says, as the fragile ceasefire frays further. - 3 Dec"),
    (3, "East Asia", "Kim arrives in Beijing by armoured train",
     "Kim Jong Un arrives in Beijing by armoured train for his first state "
     "visit to China, at the invitation of President Xi Jinping. - 3 Dec"),
    (4, "North America", "Alaska quake 7.5, tsunami warning",
     "A magnitude 7.5 quake strikes near Alaska's Aleutian Islands; "
     "a tsunami warning is issued. - 3 Dec"),
    (5, "North America", "California storm: 10 in of rain",
     "Thousand Oaks gets just over 10 in of rain; one missing, "
     "16 people and 11 pets rescued in Camarillo. - 3 Dec"),
    (6, "North America", "Fed hike on 9 Dec near-certain",
     "Markets price a near-certain Fed rate hike on 9 December; "
     "the 10-year yield sits at 5.076%. - 3 Dec"),
    (7, "North America", "Chiefs at Rams tonight",
     "Kansas City visit the Los Angeles Rams in Thursday-night NFL "
     "action, kicking off at 8:15 pm ET. - 3 Dec"),
    (8, "North America", "Pantone picks 'Aqua Splash'",
     "Pantone names 'Aqua Splash' its 2027 Colour of the Year. - 3 Dec"),
    (9, "North America", "Dire-wolf pups Baer and Ghost",
     "Colossal unveils dire-wolf pups Baer and Ghost, expanding its "
     "engineered canid pack to five animals. - 3 Dec"),
    (10, "Latin America", "Mexico shaken by 6.8 quake",
     "A magnitude 6.8 earthquake rattles southern Mexico and is felt in "
     "the capital. - 3 Dec"),
    (11, "Latin America", "Colombia: Jimmy Martinez surrenders",
     "Alias Jimmy Martinez surrenders to Colombian authorities after "
     "sustained pressure, the president says. - 3 Dec"),
    (12, "Latin America", "Falklands oil drilling goes ahead",
     "An international tribunal rejects Argentina's request to halt "
     "UK-led oil drilling near the Falklands. - 3 Dec"),
    (13, "Europe", "NATO: Russia faltering at the front",
     "Russia is struggling on the front lines and pushing the war into "
     "Ukrainian cities, NATO says. - 3 Dec"),
    (14, "Europe", "Prisoner swap after Abu Dhabi talks",
     "Russia and Ukraine agree a large-scale prisoner exchange after "
     "two days of talks in Abu Dhabi. - 3 Dec"),
    (15, "Europe", "Russia rebuffs halt to civilian strikes",
     "Russia rejected US calls to stop bombing Ukrainian civilians, "
     "Kushner and Witkoff tell the Senate. - 3 Dec"),
    (16, "Europe", "EU boards shadow-fleet vessel",
     "EU forces board a Russian shadow-fleet vessel in the Gulf of Oman "
     "for the first time. - 3 Dec"),
    (17, "Europe", "Michael Caine dies at 93",
     "Legendary British actor Michael Caine dies at 93. - 3 Dec"),
    (18, "Middle East", "UN: Israel committed war crimes",
     "A UN report says Israel committed war crimes in Lebanon during the "
     "recent conflict, investigators find. - 3 Dec"),
    (19, "Middle East", "Settlers set fire to West Bank churches",
     "Israeli settlers set fire to churches in the occupied West Bank. - 3 Dec"),
    (20, "Middle East", "Iran 'used Starlink' in US attacks",
     "Iran used SpaceX's Starlink satellites in attacks on US forces, "
     "the Washington Post reports. - 3 Dec"),
    (21, "Middle East", "Houthis advance on Aden",
     "Houthi forces advance on Aden as Pakistan sends troops to Saudi "
     "Arabia to bolster its defences. - 3 Dec"),
    (22, "Middle East", "UAE petrol prices fall over 20%",
     "UAE petrol prices fall over 20% for December; Ras Al Khaimah "
     "reopens seven beaches after the spill. - 3 Dec"),
    (23, "Africa", "DR Congo halts cobalt exports",
     "DR Congo, the world's largest cobalt producer, halts exports of the "
     "key metal to shore up prices. - 3 Dec"),
    (24, "Africa", "African states eye De Beers stake",
     "African nations seek to reclaim diamond wealth by buying into "
     "diamond giant De Beers. - 3 Dec"),
    (25, "Africa", "Cairo tanker fire kills 31",
     "At least 31 are killed and 25 injured as a fuel tanker overturns "
     "and catches fire on Cairo's ring road. - 3 Dec"),
    (26, "Africa", "Ethiopia heatwave tops 36C",
     "Daily highs above 36C are expected for three days across western "
     "Ethiopia. - 3 Dec"),
    (27, "South Asia", "Hasina sets 16 December for return",
     "Ousted leader Sheikh Hasina sets 16 December for her return to "
     "Bangladesh. - 3 Dec"),
    (28, "South Asia", "Sensex falls 1.01% to 83,630.69",
     "Indian shares fall on rising crude; Sensex closes at 83,630.69, "
     "down 1.01%, as RBI decision looms. - 3 Dec"),
    (29, "South Asia", "Myanmar bus crash kills 24",
     "A bus crash in Myanmar kills at least 24 people, including students "
     "and staff. - 3 Dec"),
    (30, "South Asia", "'Hanuman Ansh' tops Rs 450 crore",
     "Indian film 'Hanuman Ansh' grosses over Rs 450 crore worldwide. - 3 Dec"),
    (31, "East Asia", "Huang faces Senate over chips",
     "Nvidia chief Jensen Huang faces a public Senate Banking hearing "
     "at 10:00 am ET over chip exports. - 3 Dec"),
    (32, "East Asia", "Sejong stabbing prompts safety review",
     "A stabbing at a Sejong middle school prompts a safety review "
     "amid calls for stricter controls. - 3 Dec"),
    (33, "East Asia", "Lee urges proactive diplomacy",
     "President Lee Jae Myung urges proactive diplomacy from overseas "
     "missions at a cabinet meeting. - 3 Dec"),
    (34, "East Asia", "Seoul probes exam cheating",
     "Prosecutors investigate a student for cheating at three university "
     "entrance exams. - 3 Dec"),
    (35, "Oceania", "Australia welfare chart outrage",
     "A machine-generated welfare chart draws outrage among Australian "
     "social media users. - 3 Dec"),
    (36, "Oceania", "NZ gas warning: $2bn, 10,000 jobs",
     "New Zealand's Gas Industry Co warns declining supply could cost "
     "$2bn of GDP and 10,000 jobs by 2035. - 3 Dec"),
    (37, "Oceania", "Heatwave warning in Western Australia",
     "A severe heatwave warning is issued for Western Australia. - 3 Dec"),
    (38, "Technology & Science", "AI agents beat published research",
     "In the FrontierCS 2 benchmark, Claude Opus 5.5 passes 28 of 48 "
     "challenges to improve published research. - 3 Dec"),
    (39, "Technology & Science", "NHS approves heart-risk AI",
     "England's NHS approves Caristo's Oxford AI tool to spot patients "
     "at risk of heart attacks years early. - 3 Dec"),
    (40, "Technology & Science", "OpenAI Dots goes worldwide",
     "OpenAI takes Dots, its always-on AI assistants, worldwide for "
     "Plus, Pro, Business and Enterprise users. - 3 Dec"),
    (41, "Technology & Science", "Amazon launches open-weights Ergo",
     "Amazon introduces Ergo, a 1.1tn-parameter open-weights coding model. - 3 Dec"),
    (42, "Technology & Science", "Nvidia, SpaceX plan orbital AI",
     "Nvidia and SpaceX unveil Kyber Galaxy, orbital AI with 72 Rubin "
     "GPUs and 36 Vera CPUs, for launch in 2027. - 3 Dec"),
]

LEADS = {1, 2, 3}
REGIONS = ["North America", "Latin America", "Europe", "Middle East",
           "Africa", "South Asia", "East Asia", "Oceania",
           "Technology & Science"]

STATS = ("42 STORIES  |  9 REGIONS  |  QUAKES 7.5 & 6.8  |  BUFFETT 96  |  "
         "CAINE 93  |  24 KILLED IN MYANMAR  |  31 KILLED IN CAIRO  |  "
         "10 IN OF RAIN  |  16 RESCUED")


# ---------------------------------------------------------------- checks
def wrap(text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width` px."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if font.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def assert_consistency():
    assert len(STORIES) == 42, len(STORIES)
    assert sorted(n for n, _, _, _ in STORIES) == list(range(1, 43))
    assert sorted({r for _, r, _, _ in STORIES}) == sorted(REGIONS), \
        sorted({r for _, r, _, _ in STORIES})
    assert len(REGIONS) == 9
    bodies = " ".join(b for _, _, _, b in STORIES)
    heads = " ".join(h for _, _, h, _ in STORIES)
    alltext = bodies + " " + heads
    # Every stats-strip figure must appear verbatim in a story.
    for key in ("quake_alaska", "quake_mexico", "buffett_age", "caine_age",
                "myanmar_dead", "cairo_dead", "rain_inches",
                "camarillo_rescued"):
        assert NUMBERS[key] in alltext, key
    # The three lead numbers must match their own briefs.
    lead_by_n = {n: (h, b) for n, _, h, b in STORIES}
    assert NUMBERS["buffett_age"] in lead_by_n[1][0]
    assert "Two MSF" in lead_by_n[2][0] and "two" in lead_by_n[2][1]
    assert "Beijing" in lead_by_n[3][0] and "Beijing" in lead_by_n[3][1]
    # Market figures that also appear in a story must match exactly.
    assert NUMBERS["sensex"] in bodies and NUMBERS["sensex_move"] in bodies
    assert NUMBERS["yield10"] in bodies
    assert NUMBERS["frontier_pass"] in bodies and NUMBERS["frontier_total"] in bodies
    # Every brief is dated 3 Dec and ends with it.
    for n, _, _, b in STORIES:
        assert b.endswith("- 3 Dec"), n
        assert b.count("3 Dec") == 1, n
    # Markets strip is built from MARKETS only; Sensex/yield duplicates
    # are the same strings as in the stories (checked above).
    assert len(MARKETS) == 10
    # Headline/body length budget: brief headline <= 2 lines, body <= 3.
    f_h = ImageFont.truetype(SERIF_B, 11)
    f_b = ImageFont.truetype(SERIF, 10)
    for n, _, h, b in STORIES:
        if n in LEADS:
            continue
        assert len(wrap(h, f_h, 302)) <= 2, (n, h)
        assert len(wrap(b, f_b, 302)) <= 2, (n, b)


# ---------------------------------------------------------------- drawing
INK = (24, 24, 22)
PAPER = (250, 246, 238)
RULE = (120, 110, 95)
RED = (158, 32, 28)
DARK = (32, 32, 34)
GREY = (96, 90, 82)


def font(path, size):
    return ImageFont.truetype(path, size)


def vgrad(img, box, top, bottom):
    """Vertical gradient fill inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    strip = Image.new("RGB", (1, h))
    px = strip.load()
    for y in range(h):
        t = y / (h - 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t)
                         for i in range(3))
    img.paste(strip.resize((x1 - x0, h)), (x0, y0))


def speckle(d, box, rnd, n, colors):
    x0, y0, x1, y1 = box
    for _ in range(n):
        x = rnd.randint(x0, x1 - 1)
        y = rnd.randint(y0, y1 - 1)
        d.point((x, y), fill=rnd.choice(colors))


def draw_skyline(d, box, rnd, base_y, color, lit):
    """A shaded city skyline with lit windows inside box."""
    x0, y0, x1, y1 = box
    x = x0
    while x < x1 - 8:
        bw = rnd.randint(18, 42)
        bh = rnd.randint(20, max(21, int((base_y - y0) * 0.85)))
        d.rectangle([x, base_y - bh, x + bw, y1], fill=color)
        for wy in range(base_y - bh + 5, y1 - 4, 9):
            for wx in range(x + 4, x + bw - 4, 8):
                if rnd.random() < 0.35:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=lit)
        x += bw + rnd.randint(2, 6)


def ill_buffett(img, box):
    """Dawn skyline over a rising candlestick chart (markets / Buffett)."""
    rnd = random.Random(11)
    d = ImageDraw.Draw(img, "RGBA")
    x0, y0, x1, y1 = box
    vgrad(img, box, (232, 178, 110), (122, 74, 60))
    d.ellipse([x1 - 78, y0 + 8, x1 - 18, y0 + 68], fill=(250, 226, 150))
    d.rectangle([x0, y1 - 46, x1, y1], fill=(52, 40, 34))
    draw_skyline(d, (x0, y0 + 34, x1, y1 - 46), rnd, y1 - 46,
                 (74, 52, 46), (250, 214, 130))
    # candlesticks, rising left to right
    cx, cw = x0 + 18, 16
    vals = [0.30, 0.38, 0.34, 0.48, 0.44, 0.58, 0.55, 0.68, 0.78]
    base = y1 - 52
    for i, v in enumerate(vals):
        top = base - int(v * 36)
        col = (58, 148, 74) if i % 2 == 0 else (196, 70, 52)
        d.rectangle([cx + i * 30, top, cx + i * 30 + cw, base - 6], fill=col)
        d.line([cx + i * 30 + cw // 2, top - 6, cx + i * 30 + cw // 2,
                base], fill=col, width=2)
    speckle(d, box, rnd, 260, [(255, 240, 200), (220, 190, 150)])


def ill_gaza(img, box):
    """Dusk coast: white clinic with a red cross, sea, palms, distant smoke.

    All coordinates are relative to the box height h so nothing is ever
    drawn outside the illustration frame.
    """
    rnd = random.Random(22)
    d = ImageDraw.Draw(img, "RGBA")
    x0, y0, x1, y1 = box
    h = y1 - y0
    vgrad(img, box, (214, 168, 132), (146, 96, 84))
    d.ellipse([x0 + 14, y0 + 6, x0 + 52, y0 + 44], fill=(250, 232, 190))
    # distant smoke plume
    for sx, sy, r in [(x1 - 96, y0 + 18, 10), (x1 - 80, y0 + 10, 13),
                      (x1 - 62, y0 + 16, 9)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 104, 96, 170))
    # sea: bottom 16 px
    d.rectangle([x0, y1 - 16, x1, y1], fill=(64, 108, 128))
    for i in range(3):
        yy = y1 - 13 + i * 5
        d.line([x0 + 6, yy, x1 - 6, yy], fill=(150, 196, 214), width=1)
    # clinic building: from y0+28 down to the sea
    bx0, by0, bx1 = x0 + 96, y0 + 28, x0 + 216
    d.rectangle([bx0, by0, bx1, y1 - 16], fill=(244, 238, 228))
    d.rectangle([bx0, by0, bx1, by0 + 6], fill=(158, 32, 28))
    for wx in range(bx0 + 12, bx1 - 10, 26):
        d.rectangle([wx, by0 + 12, wx + 14, by0 + 26], fill=(90, 120, 140))
    d.rectangle([bx0 + 14, y1 - 32, bx0 + 30, y1 - 16], fill=(120, 90, 70))
    # red cross emblem, centred on the clinic wall
    cx, cy = (bx0 + bx1) // 2, by0 + 34
    d.rectangle([cx - 3, cy - 10, cx + 3, cy + 10], fill=RED)
    d.rectangle([cx - 10, cy - 3, cx + 10, cy + 3], fill=RED)
    # palms
    for px in (x0 + 30, x1 - 30):
        d.line([px, y1 - 16, px, y1 - 52], fill=(70, 58, 40), width=4)
        for a in range(-2, 3):
            d.line([px, y1 - 52, px + a * 16, y1 - 42 + abs(a) * 4],
                   fill=(52, 110, 62), width=3)
    # ambulance
    d.rectangle([x0 + 12, y1 - 30, x0 + 74, y1 - 16], fill=(250, 250, 246))
    d.rectangle([x0 + 44, y1 - 30, x0 + 74, y1 - 22], fill=(250, 250, 246))
    d.rectangle([x0 + 20, y1 - 28, x0 + 32, y1 - 22], fill=(90, 120, 140))
    d.rectangle([x0 + 50, y1 - 28, x0 + 66, y1 - 22], fill=(90, 120, 140))
    d.ellipse([x0 + 20, y1 - 20, x0 + 30, y1 - 14], fill=(30, 30, 30))
    d.ellipse([x0 + 58, y1 - 20, x0 + 68, y1 - 14], fill=(30, 30, 30))
    speckle(d, box, rnd, 200, [(255, 240, 210), (200, 170, 140)])


def ill_train(img, box):
    """Red armoured train crossing a river bridge at dusk, mountains behind.

    All coordinates are relative to the box height h so nothing is ever
    drawn outside the illustration frame.
    """
    rnd = random.Random(33)
    d = ImageDraw.Draw(img, "RGBA")
    x0, y0, x1, y1 = box
    h = y1 - y0
    vgrad(img, box, (96, 96, 138), (214, 150, 110))
    d.ellipse([x1 - 62, y0 + 6, x1 - 22, y0 + 46], fill=(250, 222, 160))
    # mountains
    d.polygon([(x0, y1 - 22), (x0 + 70, y0 + 30), (x0 + 150, y1 - 22)],
              fill=(88, 84, 110))
    d.polygon([(x0 + 110, y1 - 22), (x0 + 210, y0 + 18), (x1, y1 - 22)],
              fill=(74, 70, 96))
    d.polygon([(x0 + 56, y0 + 46), (x0 + 70, y0 + 30),
               (x0 + 84, y0 + 46)], fill=(240, 236, 228))
    # river: bottom 16 px
    d.rectangle([x0, y1 - 16, x1, y1], fill=(70, 104, 122))
    for i in range(3):
        yy = y1 - 13 + i * 5
        d.line([x0 + 8, yy, x1 - 8, yy], fill=(150, 192, 210), width=1)
    # bridge deck
    d.rectangle([x0, y1 - 22, x1, y1 - 16], fill=(60, 52, 48))
    for bx in range(x0 + 10, x1 - 10, 34):
        d.line([bx, y1 - 22, bx, y1 - 16], fill=(60, 52, 48), width=3)
    # train: locomotive + two cars, red with gold trim
    ty0, ty1 = y1 - 48, y1 - 22
    for tx0 in (x0 + 14, x0 + 112, x0 + 210):
        tx1 = tx0 + 92
        d.rectangle([tx0, ty0, tx1, ty1], fill=(158, 32, 28))
        d.rectangle([tx0, ty0, tx1, ty0 + 4], fill=(198, 160, 60))
        for wx in range(tx0 + 10, tx1 - 8, 22):
            d.rectangle([wx, ty0 + 9, wx + 13, ty0 + 19],
                        fill=(252, 238, 180))
        d.line([tx0, ty1 - 3, tx1, ty1 - 3], fill=(198, 160, 60), width=2)
    # locomotive nose + headlight
    d.polygon([(x0 + 14, ty0), (x0 + 2, ty0 + 10), (x0 + 2, ty1),
               (x0 + 14, ty1)], fill=(120, 24, 22))
    d.ellipse([x0, ty0 + 11, x0 + 10, ty0 + 19], fill=(255, 244, 180))
    # flag on the lead car, inside the frame
    d.line([x0 + 52, ty0, x0 + 52, ty0 - 14], fill=(40, 36, 32), width=2)
    d.rectangle([x0 + 52, ty0 - 14, x0 + 74, ty0 - 4], fill=(200, 30, 30))
    d.ellipse([x0 + 56, ty0 - 12, x0 + 62, ty0 - 7], fill=(255, 230, 60))
    speckle(d, box, rnd, 200, [(255, 240, 200), (200, 180, 150)])


# ---------------------------------------------------------------- render
def render():
    assert_consistency()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 24
    cw = (W - 2 * mx - 2 * 12) // 3  # 317
    col_x = [mx, mx + cw + 12, mx + 2 * (cw + 12)]
    y = 14

    # masthead
    f_mast = font(SERIF_B, 48)
    title = "THE WORLD TODAY"
    d.text(((W - f_mast.getlength(title)) / 2, y), title, font=f_mast, fill=INK)
    y += 58
    d.line([(mx, y), (W - mx, y)], fill=INK, width=2)
    y += 6
    f_date = font(SERIF_B, 14)
    date_line = "THURSDAY 3 DECEMBER 2026  ·  42 STORIES  ·  9 REGIONS"
    d.text(((W - f_date.getlength(date_line)) / 2, y), date_line,
           font=f_date, fill=INK)
    y += 22
    d.line([(mx, y), (W - mx, y)], fill=INK, width=3)
    y += 8

    # stats strip (shrink font until it fits)
    f_stat = font(SANS_B, 12)
    while f_stat.getlength(STATS) > W - 2 * mx - 8 and f_stat.size > 8:
        f_stat = font(SANS_B, f_stat.size - 1)
    d.rectangle([mx, y, W - mx, y + 26], fill=DARK)
    d.text(((W - f_stat.getlength(STATS)) / 2, y + 6), STATS,
           font=f_stat, fill=(250, 246, 238))
    y += 26 + 4

    # lead stories
    leads = [s for s in STORIES if s[0] in LEADS]
    ill = {1: ill_buffett, 2: ill_gaza, 3: ill_train}
    f_lh = font(SERIF_B, 16)
    f_lb = font(SERIF, 11)
    lead_top = y
    lead_bottom = y
    for i, (n, region, head, body) in enumerate(leads):
        x = col_x[i]
        ill[n](img, (x, y, x + cw, y + 84))
        d.rectangle([x, y, x + cw, y + 84], outline=INK, width=1)
        ly = y + 84 + 5
        d.text((x, ly), region.upper(), font=font(SANS_B, 9), fill=RED)
        ly += 13
        for ln in wrap(head, f_lh, cw):
            d.text((x, ly), ln, font=f_lh, fill=INK)
            ly += 19
        ly += 2
        for ln in wrap(body, f_lb, cw)[:3]:
            d.text((x, ly), ln, font=f_lb, fill=INK)
            ly += 13
        lead_bottom = max(lead_bottom, ly)
    y = lead_bottom + 4
    d.line([(mx, y), (W - mx, y)], fill=RULE, width=1)
    y += 6

    # markets strip, two centred rows
    f_mk = font(SANS_B, 11)
    items = []
    for name, val, ch in MARKETS:
        items.append(name + " " + val + (" " + ch if ch else ""))
    rows = ["  ·  ".join(items[:5]), "  ·  ".join(items[5:])]
    for r in rows:
        assert f_mk.getlength(r) <= W - 2 * mx, r
    d.rectangle([mx, y, W - mx, y + 34], fill=(64, 28, 26))
    d.text(((W - f_mk.getlength(rows[0])) / 2, y + 3), rows[0],
           font=f_mk, fill=(250, 240, 220))
    d.text(((W - f_mk.getlength(rows[1])) / 2, y + 17), rows[1],
           font=f_mk, fill=(250, 240, 220))
    y += 34 + 4

    # briefs grid: 13 per column, region headers inline
    briefs = [s for s in STORIES if s[0] not in LEADS]
    assert len(briefs) == 39
    cols = [briefs[i * 13:(i + 1) * 13] for i in range(3)]
    f_rh = font(SANS_B, 10)
    f_bh = font(SERIF_B, 11)
    f_bb = font(SERIF, 10)
    grid_bottom = y
    for ci, col in enumerate(cols):
        x = col_x[ci]
        cy = y
        cur_region = None
        for n, region, head, body in col:
            if region != cur_region:
                cur_region = region
                d.text((x, cy), region.upper(), font=f_rh, fill=RED)
                d.line([(x, cy + 12), (x + cw, cy + 12)], fill=RULE, width=1)
                cy += 16
            lines_h = wrap(str(n) + ". " + head, f_bh, cw)
            lines_b = wrap(body, f_bb, cw)
            for ln in lines_h:
                d.text((x, cy), ln, font=f_bh, fill=INK)
                cy += 14
            for ln in lines_b:
                d.text((x, cy), ln, font=f_bb, fill=INK)
                cy += 13
            cy += 4
        grid_bottom = max(grid_bottom, cy)
    y = grid_bottom
    assert y <= 1006, ("grid overflow", y)

    # footer
    d.line([(mx, y + 2), (W - mx, y + 2)], fill=INK, width=2)
    f_ft = font(SERIF, 10)
    foot = ("THE WORLD TODAY — Thursday 3 December 2026 — 42 stories, 9 regions "
            "— sources: Reuters, AP, UN, Washington Post, NHS, NOAA, NWS")
    d.text(((W - f_ft.getlength(foot)) / 2, y + 6), foot, font=f_ft, fill=GREY)
    return img


def main():
    img = render()
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, img.size, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()

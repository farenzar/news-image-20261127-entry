#!/usr/bin/env python3
"""ONE DAY ON EARTH — the front page of Friday 27 November 2026, drawn in code.

A dense broadsheet: 36 dated stories, a UTC timeline, big numbers, region
and field counts, three hero stories, an eleven-story grid, a world map with
numbered pins, a 22-item "also on" list, and an explicit date check. Every
story is dated Friday 27 November 2026; stories from other days are named in
the date-check box, not hidden. All pictures are flat vector shapes drawn
with Pillow. No network, no files read, no randomness: two runs write
byte-identical PNGs.
"""

import os
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (26, 26, 26)
MUTED = (107, 101, 88)
RED = (176, 30, 36)
DARKRED = (140, 22, 28)
BLUE = (31, 58, 95)
LIGHT = (232, 226, 210)
TAN = (216, 205, 180)
SEA = (191, 217, 232)
RULE = (26, 26, 26)

REGION_COLORS = {
    "N America": (37, 99, 168),
    "S America": (46, 125, 50),
    "Europe": (200, 90, 23),
    "Africa": (141, 110, 99),
    "Middle East": (106, 27, 154),
    "S Asia": (173, 20, 87),
    "E Asia": (0, 131, 143),
    "Oceania": (69, 90, 100),
}
REGION_ORDER = ["N America", "S America", "Europe", "Africa",
                "Middle East", "S Asia", "E Asia", "Oceania"]

BADGE_FILL = {
    "CONFIRMED": (46, 125, 50),
    "OFFICIAL": (31, 58, 95),
    "REPORTED": (97, 97, 97),
    "CLAIM": (176, 30, 36),
    "FORECAST": (141, 110, 0),
}
BADGE_LETTER = {"CONFIRMED": "C", "OFFICIAL": "O", "REPORTED": "R",
                "CLAIM": "K", "FORECAST": "F"}

# ---------------------------------------------------------------- fonts
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
_CACHE = {}


def _font(name, size):
    key = (name, size)
    if key not in _CACHE:
        path = os.path.join(FONT_DIR, name)
        try:
            _CACHE[key] = ImageFont.truetype(path, size)
        except OSError:
            _CACHE[key] = ImageFont.load_default()
    return _CACHE[key]


def serif_b(size):
    return _font("DejaVuSerif-Bold.ttf", size)


def serif(size):
    return _font("DejaVuSerif.ttf", size)


def sans_b(size):
    return _font("DejaVuSans-Bold.ttf", size)


def sans(size):
    return _font("DejaVuSans.ttf", size)


def tw(fnt, text):
    return fnt.getlength(text)


def wrap(text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    words = text.split()
    if not words:
        return [""]
    lines, cur = [], words[0]
    for word in words[1:]:
        trial = cur + " " + word
        if tw(fnt, trial) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, fnt, fill, leading):
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- stories
# badge: CONFIRMED = 2+ outlets, OFFICIAL = on the record,
# REPORTED = one outlet, CLAIM = one side's account, FORECAST = scheduled.
HEROES = [
    dict(n=1, city="KUWAIT", region="Middle East", field="War",
         head="Drone strike kills two Italians in Kuwait",
         body="Kuwait says an Iranian drone hit a defence site, killing two "
              "Italian technicians; Iran denies any role.",
         why="First deadly strike on a Gulf ally's soil in this crisis.",
         badge="CLAIM", source="Reuters", scene="drone",
         lon=48.0, lat=29.0),
    dict(n=2, city="USA", region="N America", field="Economy",
         head="Black Friday opens: $12.9bn day ahead",
         body="Stores open at 06:00 as Adobe forecasts a record $12.9bn in US "
              "online spending and 126m Americans plan to shop.",
         why="The year's biggest shopping day tests the consumer.",
         badge="FORECAST", source="Adobe / NRF", scene="store",
         lon=-74.0, lat=41.0),
    dict(n=3, city="GAZA", region="Middle East", field="War",
         head="Hamas weighs reply after 10 die in Gaza",
         body="Israel kills 10 people in Gaza, Hamas says, as it weighs a "
              "response to the strike.",
         why="A fragile calm hangs on what Hamas decides next.",
         badge="REPORTED", source="Reuters", scene="dusk",
         lon=34.5, lat=31.5),
]

GRID = [
    dict(n=4, city="USA", region="N America", field="Weather",
         head="Thanksgiving storm cuts power",
         body="Storm leaves 900,000+ homes dark as 80 million travel.",
         badge="REPORTED", source="AP", scene="storm",
         lon=-90.0, lat=38.0),
    dict(n=5, city="GENEVA", region="Europe", field="Chess",
         head="Gukesh\u2013Sindarov Game 3 ends drawn",
         body="Marathon Game 3 ends level at 1\u00bd\u20131\u00bd; Game 4 is on "
              "Saturday.",
         badge="CONFIRMED", source="Reuters", scene="chess",
         lon=6.1, lat=46.2),
    dict(n=6, city="LONDON", region="Europe", field="Migration",
         head="UK net migration lowest since 1997",
         body="Net migration falls to 77,000, lowest since 1997.",
         badge="OFFICIAL", source="ONS", scene="chartdown",
         lon=-0.1, lat=51.5),
    dict(n=7, city="PARIS", region="Europe", field="Law",
         head="Depardieu to stand trial for rape",
         body="French court orders trial over alleged 2018 rape.",
         badge="CONFIRMED", source="AP", scene="court",
         lon=2.35, lat=48.85),
    dict(n=8, city="IBIZA", region="Europe", field="Environment",
         head="Tanker capsizes off Ibiza, one dead",
         body="Diesel tanker carrying up to 7,000 tonnes capsizes; one "
              "killed.",
         badge="REPORTED", source="Reuters", scene="tanker",
         lon=1.4, lat=38.98),
    dict(n=9, city="WASHINGTON", region="N America", field="Politics",
         head="Trump seeks probe into \u2018fake\u2019 GDP",
         body="Trump demands an inquiry after US growth is revised up to "
              "4.3%.",
         badge="CLAIM", source="Reuters", scene="chartup",
         lon=-77.0, lat=38.9),
    dict(n=10, city="WELLINGTON", region="Oceania", field="Politics",
         head="NZ final count lands today",
         body="Final results, with 400,000 special votes, decide a 67-seat "
              "majority.",
         badge="OFFICIAL", source="NZ Herald", scene="ballot",
         lon=174.8, lat=-41.3),
    dict(n=11, city="BERLIN", region="Europe", field="Labour",
         head="Amazon workers strike in 20 countries",
         body="Make Amazon Pay walkouts hit warehouses this weekend.",
         badge="REPORTED", source="Guardian", scene="warehouse",
         lon=13.4, lat=52.5),
    dict(n=12, city="KYIV", region="Europe", field="War",
         head="Zelensky: Starshield limits hurt drones",
         body="Zelensky tells the BBC Starshield limits hamper Ukraine's "
              "drones.",
         badge="REPORTED", source="BBC", scene="mic",
         lon=30.5, lat=50.4),
    dict(n=13, city="NEW DELHI", region="S Asia", field="Law",
         head="Court: PMLA bench needs a judge",
         body="Supreme Court: a judicial member must sit to confirm "
              "attachments.",
         badge="OFFICIAL", source="TOI", scene="scales",
         lon=77.2, lat=28.6),
    dict(n=14, city="HORMUZ", region="Middle East", field="Conflict",
         head="Two more tankers hit mines in Hormuz",
         body="IRGC says two tankers hit mines off Khasab port.",
         badge="CLAIM", source="IRGC / Reuters", scene="mines",
         lon=56.5, lat=26.5),
]

ALSO = [
    (15, "Karachi", "Building collapse kills 3", "S Asia", "Disaster",
     "REPORTED", "AP"),
    (16, "Riyadh", "Saudi downs two Houthi missiles", "Middle East", "War",
     "REPORTED", "Reuters"),
    (17, "Kyiv", "Russian missile hits capital", "Europe", "War",
     "REPORTED", "BBC"),
    (18, "Kathmandu", "Nepal floods kill 213", "S Asia", "Disaster",
     "REPORTED", "AP"),
    (19, "Pyongyang", "N Korea halts aid to Moscow", "E Asia", "War",
     "REPORTED", "Reuters"),
    (20, "Washington", "US tells citizens to leave Iran", "N America",
     "Diplomacy", "REPORTED", "AP"),
    (21, "London", "Tube strike runs 24 hours", "Europe", "Transport",
     "CONFIRMED", "BBC"),
    (22, "San Francisco", "Neuralink clears FDA trial", "N America", "Tech",
     "REPORTED", "Reuters"),
    (23, "Tbilisi", "Georgia pro-EU protests go on", "Europe", "Politics",
     "REPORTED", "BBC"),
    (24, "Washington", "F-16 aid deal worth $621.9m", "N America",
     "Defence", "OFFICIAL", "AP"),
    (25, "Bogot\u00e1", "76 hostages freed after siege", "S America", "Crime",
     "CONFIRMED", "Reuters"),
    (26, "Melbourne", "Sinner out of Australian Open", "Oceania", "Sport",
     "CONFIRMED", "Reuters"),
    (27, "Hong Kong", "A year since the tower fire", "E Asia", "Society",
     "REPORTED", "AP"),
    (28, "Pyongyang", "Kim: grow nuclear arsenal", "E Asia",
     "Conflict", "REPORTED", "KCNA"),
    (29, "Brussels", "EU split on budget, $49bn loan", "Europe", "Politics",
     "REPORTED", "Reuters"),
    (30, "New Delhi", "Cabinet clears \u20b911,000-cr plan", "S Asia",
     "Economy", "OFFICIAL", "Mint"),
    (31, "Vadodara", "India U-19 Women win opener", "S Asia", "Sport",
     "CONFIRMED", "TOI"),
    (32, "Niamey", "13 Niger guards killed in attack", "Africa", "Conflict",
     "REPORTED", "AP"),
    (33, "Nairobi", "Kenyan cult leader convicted", "Africa", "Law",
     "REPORTED", "Reuters"),
    (34, "Buenos Aires", "Argentina bans CB funding", "S America", "Economy",
     "REPORTED", "Reuters"),
    (35, "Seoul", "S Korea raises rates, lifts forecast", "E Asia", "Economy",
     "REPORTED", "Yonhap"),
    (36, "Dhaka", "Garment workers clash with police", "S Asia", "Labour",
     "REPORTED", "AP"),
]

ALL_STORIES = HEROES + GRID + [
    dict(n=n, city=c, region=r, field=f, badge=b, source=s)
    for (n, c, _h, r, f, b, s) in
    [(a[0], a[1], a[2], a[3], a[4], a[5], a[6]) for a in ALSO]
]

NUMBERS = [
    ("2", "ITALIANS KILLED IN KUWAIT"),
    ("$12.9B", "ADOBE FORECAST, BLACK FRIDAY ONLINE SALES"),
    ("126M", "AMERICANS PLAN TO SHOP TODAY (NRF)"),
    ("10", "KILLED IN GAZA"),
    ("7,000T", "DIESEL ON CAPSIZED TANKER"),
    ("77,000", "UK NET MIGRATION, LOWEST SINCE 1997"),
]

TIMELINE = [
    ("00:05", "This front page goes to press"),
    ("04:00", "NZ final election count lands"),
    ("05:00", "Amazon strikes begin in Germany (06:00 CET)"),
    ("10:00", "Rising Stars semi-final in Doha (13:00 local)"),
    ("11:00", "US stores open for Black Friday (06:00 ET)"),
]

LEFT_OUT = [
    "Macy's 100th parade postponed (26 Nov)",
    "SpaceX shares for every US child (26 Nov)",
    "De Cos to take the ECB's top job (26 Nov)",
    "Cairo tanker fire, 31 killed (25 Nov)",
    "Bangkok oil depot blast (26 Nov)",
    "Venezuela $3.7bn loan (26 Nov)",
    "COP31 ends without a pact (25 Nov)",
    "Houthi Red Sea tanker claim (25 Nov)",
]

# ---------------------------------------------------------------- scenes
SKY = (191, 217, 232)
NIGHT = (43, 58, 85)
DUSK = (232, 164, 96)


def _sky(d, x0, y0, x1, y1, color=SKY):
    d.rectangle([x0, y0, x1, y1], fill=color)


def _building(d, x, y0, y1, w, color, lit=True):
    y0, y1 = int(y0), int(y1)
    d.rectangle([x, y0, x + w, y1], fill=color)
    if lit:
        for wy in range(y0 + 5, y1 - 4, 8):
            for wx in range(x + 3, x + w - 3, 8):
                d.rectangle([wx, wy, wx + 3, wy + 4], fill=(245, 215, 110))


def scene(d, box, kind):
    """One flat-vector illustration inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    gy = y0 + int(h * 0.62)  # ground line

    if kind == "drone":
        _sky(d, x0, y0, x1, y1, NIGHT)
        d.rectangle([x0, gy, x1, y1], fill=(24, 28, 40))
        _building(d, x0 + 6, y0 + h * 0.42, y1, 16, (52, 58, 74))
        _building(d, x0 + 30, y0 + h * 0.28, y1, 20, (62, 68, 86))
        _building(d, x0 + 58, y0 + h * 0.48, y1, 14, (52, 58, 74))
        cx, cy = x0 + int(w * 0.68), y0 + int(h * 0.30)
        d.ellipse([cx - 7, cy - 4, cx + 7, cy + 4], fill=(20, 20, 20))
        d.line([cx - 14, cy - 7, cx + 14, cy - 7], fill=(20, 20, 20), width=2)
        d.line([cx - 14, cy + 7, cx + 14, cy + 7], fill=(20, 20, 20), width=2)
        ex, ey = x0 + int(w * 0.86), y0 + int(h * 0.55)
        d.ellipse([ex - 9, ey - 9, ex + 9, ey + 9], fill=(230, 90, 30))
        d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(245, 200, 60))
        d.ellipse([ex - 16, ey - 22, ex - 6, ey - 10], fill=(120, 120, 120))
        d.ellipse([ex - 12, ey - 30, ex - 2, ey - 18], fill=(150, 150, 150))
    elif kind == "store":
        _sky(d, x0, y0, x1, y1, (242, 216, 167))
        d.rectangle([x0, gy, x1, y1], fill=(120, 96, 70))
        d.rectangle([x0 + 8, y0 + h * 0.30, x1 - 8, y1], fill=RED)
        for i in range(6):
            ax = x0 + 8 + i * ((w - 16) // 6)
            d.polygon([(ax, y0 + h * 0.30), (ax + (w - 16) // 12, y0 + h * 0.30),
                       (ax + (w - 16) // 12, y0 + h * 0.48),
                       (ax, y0 + h * 0.48)], fill=(247, 242, 231))
        d.rectangle([x0 + int(w * 0.42), y0 + h * 0.55, x0 + int(w * 0.58), y1],
                    fill=(60, 30, 30))
        for bx, bc in ((0.16, (37, 99, 168)), (0.68, (46, 125, 50)),
                       (0.82, (200, 90, 23))):
            px = x0 + int(w * bx)
            d.rectangle([px, y0 + h * 0.72, px + 14, y0 + h * 0.92], fill=bc)
            d.line([px + 3, y0 + h * 0.72, px + 3, y0 + h * 0.64], fill=bc,
                   width=2)
            d.line([px + 11, y0 + h * 0.72, px + 11, y0 + h * 0.64], fill=bc,
                   width=2)
    elif kind == "dusk":
        _sky(d, x0, y0, x1, y1, DUSK)
        d.rectangle([x0, y0 + h * 0.30, x1, y1], fill=(90, 60, 50))
        d.rectangle([x0, gy, x1, y1], fill=(42, 42, 51))
        _building(d, x0 + 8, y0 + h * 0.45, y1, 18, (30, 30, 38), lit=False)
        _building(d, x0 + 34, y0 + h * 0.30, y1, 16, (30, 30, 38), lit=False)
        _building(d, x0 + 56, y0 + h * 0.52, y1, 20, (30, 30, 38), lit=False)
        d.polygon([(x0 + 44, y0 + h * 0.30), (x0 + 52, y0 + h * 0.10),
                   (x0 + 60, y0 + h * 0.30)], fill=(120, 120, 120))
        d.ellipse([x0 + int(w * 0.80), y0 + int(h * 0.12),
                   x0 + int(w * 0.80) + 12, y0 + int(h * 0.12) + 12],
                  fill=(245, 200, 60))
    elif kind == "storm":
        _sky(d, x0, y0, x1, y1, (70, 85, 110))
        d.ellipse([x0 + 6, y0 + 4, x0 + 34, y0 + 20], fill=(50, 60, 80))
        d.ellipse([x0 + 26, y0 + 2, x0 + 58, y0 + 18], fill=(60, 70, 92))
        d.ellipse([x0 + 48, y0 + 6, x0 + 76, y0 + 20], fill=(50, 60, 80))
        lx = x0 + int(w * 0.55)
        d.polygon([(lx, y0 + 16), (lx - 8, y0 + h * 0.55), (lx - 2, y0 + h * 0.55),
                   (lx - 10, y0 + h * 0.85), (lx + 4, y0 + h * 0.48),
                   (lx - 2, y0 + h * 0.48), (lx + 6, y0 + 16)],
                  fill=(245, 210, 60))
        for rx in range(6, w - 6, 12):
            d.line([x0 + rx, y0 + h * 0.55, x0 + rx - 5, y0 + h * 0.80],
                   fill=(180, 200, 220), width=1)
        d.rectangle([x0, gy, x1, y1], fill=(40, 48, 64))
    elif kind == "chess":
        sq = w // 8
        for r in range(4):
            for c in range(8):
                col = (247, 242, 231) if (r + c) % 2 == 0 else (40, 40, 40)
                d.rectangle([x0 + c * sq, y0 + r * (h // 4),
                             x0 + (c + 1) * sq, y0 + (r + 1) * (h // 4)],
                            fill=col)
        d.ellipse([x0 + 2 * sq, y0 + 2, x0 + 3 * sq, y0 + h // 4 - 2],
                  fill=(247, 242, 231), outline=(26, 26, 26))
        d.ellipse([x0 + 5 * sq, y0 + h // 2 + 2, x0 + 6 * sq,
                   y0 + 3 * h // 4 - 2], fill=(26, 26, 26),
                  outline=(247, 242, 231))
    elif kind in ("chartdown", "chartup"):
        _sky(d, x0, y0, x1, y1, PAPER)
        d.line([x0 + 6, y0 + 6, x0 + 6, y1 - 6], fill=INK, width=2)
        d.line([x0 + 6, y1 - 6, x1 - 4, y1 - 6], fill=INK, width=2)
        pts = [(0.12, 0.30), (0.32, 0.45), (0.52, 0.42), (0.72, 0.62),
               (0.90, 0.78)] if kind == "chartdown" else \
              [(0.12, 0.78), (0.32, 0.62), (0.52, 0.66), (0.72, 0.42),
               (0.90, 0.22)]
        col = RED if kind == "chartdown" else (46, 125, 50)
        xy = [(x0 + int(px * w), y0 + int(py * h)) for px, py in pts]
        d.line(xy, fill=col, width=3)
        for px, py in xy:
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col)
        ex, ey = xy[-1]
        d.polygon([(ex, ey - 6), (ex + 8, ey + 2), (ex - 2, ey + 6)],
                  fill=col)
    elif kind == "court":
        _sky(d, x0, y0, x1, y1, SKY)
        d.polygon([(x0 + 4, y0 + h * 0.42), (x0 + w // 2, y0 + h * 0.10),
                   (x1 - 4, y0 + h * 0.42)], fill=(90, 90, 100))
        for cx in (0.22, 0.42, 0.62, 0.80):
            px = x0 + int(w * cx)
            d.rectangle([px - 3, y0 + h * 0.44, px + 3, y0 + h * 0.82],
                        fill=(240, 240, 235))
        d.rectangle([x0 + 4, y0 + h * 0.82, x1 - 4, y0 + h * 0.90],
                    fill=(90, 90, 100))
        d.rectangle([x0, y0 + h * 0.90, x1, y1], fill=(120, 120, 120))
    elif kind == "tanker":
        _sky(d, x0, y0, x1, y1, SKY)
        d.rectangle([x0, gy, x1, y1], fill=(31, 90, 140))
        d.polygon([(x0 + int(w * 0.15), gy - 6), (x0 + int(w * 0.80), gy - 20),
                   (x0 + int(w * 0.88), gy - 8), (x0 + int(w * 0.25), gy + 8)],
                  fill=(176, 30, 36))
        d.rectangle([x0 + int(w * 0.62), gy - 26, x0 + int(w * 0.70), gy - 18],
                    fill=(60, 60, 60))
        for wx in range(4, w - 8, 14):
            d.arc([x0 + wx, gy + 2, x0 + wx + 12, gy + 12], 0, 180,
                  fill=(247, 242, 231), width=2)
        d.ellipse([x0 + int(w * 0.82), y0 + 4, x0 + int(w * 0.82) + 12,
                   y0 + 16], fill=(245, 200, 60))
    elif kind == "ballot":
        _sky(d, x0, y0, x1, y1, PAPER)
        d.rectangle([x0 + int(w * 0.30), y0 + h * 0.30, x0 + int(w * 0.75),
                     y0 + h * 0.88], fill=(120, 120, 120))
        d.rectangle([x0 + int(w * 0.30), y0 + h * 0.30, x0 + int(w * 0.75),
                     y0 + h * 0.42], fill=(80, 80, 80))
        d.rectangle([x0 + int(w * 0.44), y0 + h * 0.22, x0 + int(w * 0.60),
                     y0 + h * 0.32], fill=(247, 242, 231),
                    outline=(26, 26, 26))
        d.line([x0 + int(w * 0.10), y0 + h * 0.62, x0 + int(w * 0.22),
                y0 + h * 0.78, x0 + int(w * 0.30), y0 + h * 0.45],
               fill=(46, 125, 50), width=4)
        d.text((x0 + int(w * 0.78), y0 + h * 0.55), "67/131",
               font=sans_b(max(9, h // 4)), fill=RED)
    elif kind == "warehouse":
        _sky(d, x0, y0, x1, y1, SKY)
        d.rectangle([x0 + 6, y0 + h * 0.35, x1 - 6, y1], fill=(120, 110, 95))
        d.polygon([(x0 + 2, y0 + h * 0.35), (x0 + w // 2, y0 + h * 0.12),
                   (x1 - 2, y0 + h * 0.35)], fill=(80, 75, 65))
        for bx, by in ((0.14, 0.68), (0.34, 0.68), (0.24, 0.50)):
            px, py = x0 + int(w * bx), y0 + int(h * by)
            d.rectangle([px, py, px + 12, py + 10], fill=(200, 160, 90),
                        outline=(120, 90, 40))
        d.rectangle([x0 + int(w * 0.68), y0 + h * 0.42, x0 + int(w * 0.92),
                     y0 + h * 0.68], fill=(247, 242, 231),
                    outline=(176, 30, 36))
        d.line([x0 + int(w * 0.80), y0 + h * 0.42, x0 + int(w * 0.80),
                y0 + h * 0.86], fill=(120, 100, 80), width=2)
    elif kind == "mic":
        d.rectangle([x0, y0, x1, y0 + h // 2], fill=(0, 87, 184))
        d.rectangle([x0, y0 + h // 2, x1, y1], fill=(255, 213, 0))
        mx, my = x0 + w // 2, y0 + int(h * 0.42)
        d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(30, 30, 30))
        d.rectangle([mx - 2, my + 8, mx + 2, my + 18], fill=(30, 30, 30))
        d.rectangle([mx - 10, my + 18, mx + 10, my + 22], fill=(30, 30, 30))
    elif kind == "scales":
        _sky(d, x0, y0, x1, y1, PAPER)
        cx = x0 + w // 2
        d.line([cx, y0 + 4, cx, y1 - 6], fill=INK, width=2)
        d.line([cx - 16, y0 + 10, cx + 16, y0 + 10], fill=INK, width=2)
        for sx in (cx - 16, cx + 16):
            d.line([sx, y0 + 10, sx, y0 + 22], fill=INK, width=1)
            d.polygon([(sx - 8, y0 + 22), (sx + 8, y0 + 22), (sx, y0 + 32)],
                      fill=(200, 160, 90), outline=INK)
        d.ellipse([cx - 3, y0 + 2, cx + 3, y0 + 8], fill=(200, 160, 90))
    elif kind == "mines":
        _sky(d, x0, y0, x1, y1, SKY)
        d.rectangle([x0, gy, x1, y1], fill=(31, 90, 140))
        for tx in (0.18, 0.55):
            px = x0 + int(w * tx)
            d.rectangle([px, gy - 10, px + 26, gy - 2], fill=(120, 40, 40))
            d.rectangle([px + 6, gy - 16, px + 12, gy - 10], fill=(80, 80, 80))
        mx, my = x0 + int(w * 0.82), y0 + int(h * 0.30)
        for ang in range(0, 360, 45):
            import math
            ex = mx + int(9 * math.cos(math.radians(ang)))
            ey = my + int(9 * math.sin(math.radians(ang)))
            d.line([mx, my, ex, ey], fill=(30, 30, 30), width=2)
        d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=(30, 30, 30))
        d.ellipse([x0 + int(w * 0.42), y0 + 4, x0 + int(w * 0.42) + 10,
                   y0 + 14], fill=(230, 90, 30))


# ---------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 62),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-145, 60)],
    [(-80, 10), (-75, 5), (-60, -5), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-80, -20),
     (-80, -5)],
    [(-10, 36), (-9, 43), (0, 46), (5, 50), (8, 55), (18, 56), (21, 60),
     (30, 70), (40, 68), (45, 60), (30, 55), (25, 45), (20, 40), (12, 44),
     (3, 42), (-2, 37)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31), (43, 12),
     (51, 11), (48, 0), (40, -10), (35, -20), (32, -29), (25, -34),
     (18, -35), (12, -18), (9, 4), (-8, 5)],
    [(40, 68), (60, 70), (75, 73), (100, 77), (130, 72), (160, 70),
     (178, 65), (160, 60), (140, 55), (135, 43), (127, 40), (120, 30),
     (110, 20), (105, 8), (100, 8), (92, 15), (85, 20), (78, 8), (72, 20),
     (65, 25), (58, 26), (52, 28), (48, 30), (43, 35), (40, 45)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -11), (137, -12), (132, -12), (126, -14), (122, -17)],
]


def project(lon, lat, box):
    x0, y0, x1, y1 = box
    fx = (lon + 170.0) / 360.0
    fy = (85.0 - lat) / 145.0
    return (x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))


def draw_map(d, box, pins):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], fill=(238, 233, 218),
                outline=(120, 112, 95))
    for poly in CONTINENTS:
        pts = [project(lon, lat, box) for lon, lat in poly]
        d.polygon(pts, fill=TAN, outline=(150, 140, 120))
    # small islands: Britain, Japan, New Zealand
    for lon, lat, r in [(-2, 54, 3), (138, 38, 3), (172, -41, 3)]:
        px, py = project(lon, lat, box)
        d.ellipse([px - r, py - r, px + r, py + r], fill=TAN)
    fnt = sans_b(8)
    for st in pins:
        px, py = project(st["lon"], st["lat"], box)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255))
        label = str(st["n"])
        d.text((px - tw(fnt, label) / 2, py - 5), label, font=fnt,
               fill=(255, 255, 255))


# ---------------------------------------------------------------- badges
def badge_box(d, x, y, kind, size=9):
    """Small badge with the full word; returns width used."""
    fnt = sans_b(size)
    label = kind
    w = int(tw(fnt, label)) + 8
    d.rectangle([x, y, x + w, y + size + 5], fill=BADGE_FILL[kind])
    d.text((x + 4, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


def badge_letter(d, x, y, kind):
    fnt = sans_b(8)
    d.rectangle([x, y, x + 11, y + 11], fill=BADGE_FILL[kind])
    letter = BADGE_LETTER[kind]
    d.text((x + 5.5 - tw(fnt, letter) / 2, y + 1), letter, font=fnt,
           fill=(255, 255, 255))


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 6

    # ---- masthead band (counts computed from the story data)
    n_total = len(ALL_STORIES)
    regions = Counter(s["region"] for s in ALL_STORIES)
    fields = Counter(s["field"] for s in ALL_STORIES)
    sources = Counter(s["source"] for s in ALL_STORIES)
    assert sum(regions.values()) == n_total
    assert sum(fields.values()) == n_total
    mast = ("%d STORIES \u2022 %d REGIONS \u2022 %d SOURCES \u2022 %d FIELDS "
            "\u2022 EVERY ONE DATED FRIDAY 27 NOVEMBER 2026"
            % (n_total, len(regions), len(sources), len(fields)))
    d.rectangle([0, y, W, y + 26], fill=RED)
    d.text((10, y + 4), "ONE DAY ON EARTH", font=serif_b(19), fill=(255, 255, 255))
    mf = sans_b(11)
    d.text((W - 10 - tw(mf, mast), y + 7), mast, font=mf, fill=(255, 255, 255))
    y += 30

    # ---- giant date headline + dek
    d.text((8, y), "FRIDAY 27 NOVEMBER 2026", font=serif_b(52), fill=INK)
    y += 56
    d.text((8, y), "A drone strike kills two Italians in Kuwait, Black Friday opens, "
                   "and Hamas weighs its reply after 10 die in Gaza.",
           font=serif(17), fill=INK)
    y += 22

    # ---- UTC timeline (wrapped to two lines)
    tl = "THE DAY IN UTC  \u2022  " + "  \u2022  ".join(
        "%s  %s" % (t, s) for t, s in TIMELINE)
    for line in wrap(tl, sans(11), W - 16):
        d.text((8, y), line, font=sans(11), fill=MUTED)
        y += 14
    y += 2
    d.line([0, y, W, y], fill=RULE, width=2)
    y += 4

    # ---- big numbers strip
    cell_w = (W - 16) // len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cx = 8 + i * cell_w
        d.text((cx + 4, y), num, font=sans_b(26), fill=RED)
        for j, line in enumerate(wrap(label, sans_b(9), cell_w - 8)):
            d.text((cx + 4, y + 30 + j * 11), line, font=sans_b(9), fill=INK)
        if i:
            d.line([cx, y + 2, cx, y + 44], fill=(200, 192, 172), width=1)
    y += 50
    d.line([0, y, W, y], fill=RULE, width=1)
    y += 4

    # ---- regions bar
    d.text((8, y + 2), "REGIONS", font=sans_b(10), fill=INK)
    seg_w = (W - 16 - 70) // len(REGION_ORDER)
    for i, reg in enumerate(REGION_ORDER):
        sx = 8 + 70 + i * seg_w
        d.rectangle([sx, y, sx + seg_w - 2, y + 16],
                    fill=REGION_COLORS[reg])
        lab = "%s %d" % (reg, regions[reg])
        d.text((sx + (seg_w - 2 - tw(sans_b(9), lab)) / 2, y + 3), lab,
               font=sans_b(9), fill=(255, 255, 255))
    y += 20

    # ---- fields line
    field_txt = "FIELDS:  " + "  \u2022  ".join(
        "%s %d" % (f, c) for f, c in sorted(fields.items(),
                                            key=lambda kv: (-kv[1], kv[0])))
    for line in wrap(field_txt, sans(9), W - 16):
        d.text((8, y), line, font=sans(9), fill=MUTED)
        y += 12
    y += 2

    # ---- three heroes
    hero_w = (W - 16 - 16) // 3
    hero_y = y
    hero_h = 200
    for i, st in enumerate(HEROES):
        hx = 8 + i * (hero_w + 8)
        scene(d, (hx, hero_y, hx + hero_w, hero_y + 88), st["scene"])
        ky = hero_y + 92
        d.text((hx, ky), "%d \u2022 %s \u2022 %s" % (st["n"], st["city"],
               st["region"].upper()), font=sans_b(10), fill=RED)
        ky += 13
        ky = draw_lines(d, hx, ky, wrap(st["head"], serif_b(19), hero_w),
                        serif_b(19), INK, 22)
        ky = draw_lines(d, hx, ky + 2, wrap(st["body"], sans(11), hero_w),
                        sans(11), INK, 13)
        d.text((hx, ky + 3), "WHY IT MATTERS", font=sans_b(9), fill=RED)
        draw_lines(d, hx, ky + 15, wrap(st["why"], serif(10), hero_w),
                   serif(10), MUTED, 12)
        badge_box(d, hx + hero_w - 62, hero_y + 92, st["badge"])
    y = hero_y + hero_h + 6

    # ---- grid: row 1 has 6 cards, row 2 has 5
    rows = [GRID[:6], GRID[6:]]
    for row in rows:
        cw = (W - 16 - 8 * (len(row) - 1)) // len(row)
        row_h = 116
        for i, st in enumerate(row):
            gx = 8 + i * (cw + 8)
            scene(d, (gx, y, gx + cw, y + 42), st["scene"])
            badge_box(d, gx + cw - 64, y + 2, st["badge"], size=8)
            ky = y + 46
            d.text((gx, ky), "%d \u2022 %s \u2022 %s" % (st["n"], st["city"],
                   st["field"].upper()), font=sans_b(9), fill=RED)
            ky += 12
            ky = draw_lines(d, gx, ky, wrap(st["head"], serif_b(13), cw),
                            serif_b(13), INK, 15)
            ky = draw_lines(d, gx, ky + 1, wrap(st["body"], sans(9), cw),
                            sans(9), INK, 11)
        y += row_h + 4

    # ---- bottom: map (left) + ALSO ON (right)
    d.line([0, y, W, y], fill=RULE, width=1)
    y += 4
    d.text((8, y), "WHERE IT HAPPENED", font=sans_b(11), fill=INK)
    d.text((306, y), "ALSO ON FRIDAY 27 NOVEMBER \u2014 %d MORE STORIES"
           % len(ALSO), font=sans_b(11), fill=INK)
    y += 16
    map_box = (8, y, 296, y + 208)
    draw_map(d, map_box, HEROES + GRID)
    # also-on: 3 columns, one line each
    col_w = (W - 16 - 306 + 8 - 16) // 3
    af = sans(9)
    rows_n = (len(ALSO) + 2) // 3
    for idx, (n, city, head, _r, _f, badge, source) in enumerate(ALSO):
        col, row = idx // rows_n, idx % rows_n
        ax = 306 + col * (col_w + 8)
        ay = y + row * 15
        line = "%d %s \u2014 %s" % (n, city, head)
        d.text((ax, ay), line, font=af, fill=INK)
        bx = ax + col_w - 12
        badge_letter(d, bx, ay - 1, badge)
    y = y + 208 + 10

    # ---- date check
    d.rectangle([8, y, W - 8, y + 66], outline=RED, width=2)
    d.text((14, y + 4), "DATE CHECK", font=sans_b(12), fill=RED)
    dc = ("Every story here is dated Friday 27 November 2026. LEFT OUT "
          "(OTHER DAYS): " + " \u2022 ".join(LEFT_OUT) + ".")
    yy = draw_lines(d, 14, y + 20, wrap(dc, sans(10), W - 40), sans(10),
                    INK, 12)
    d.text((14, yy + 2), "HOW WE CHECKED \u2014 CONFIRMED = 2+ outlets "
                         "\u2022 OFFICIAL = on the record \u2022 REPORTED = "
                         "one outlet \u2022 CLAIM = one side's account "
                         "\u2022 FORECAST = scheduled for today",
           font=sans(9), fill=MUTED)
    y += 70

    # ---- footer
    foot = ("Sources: Reuters, AP, BBC, ONS, Adobe, NRF, NZ Electoral "
            "Commission, The Hindu, India Today, Yonhap, KCNA. Pictures and "
            "map: original, drawn in code. Built 27 November 2026.")
    d.text((8, y), foot, font=sans(8), fill=MUTED)

    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "entry.png")
    img.save(path, "PNG")
    return path


def main():
    path = build()
    size = os.path.getsize(path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Render the news-image-20261203 front page: "The World in One Day".

One-page newspaper for Thursday 3 December 2026: 13 illustrated cards +
28 one-line briefs = 41 stories, all first reported on 3 December 2026
(verified this morning from Reuters, BBC, AFP, AP roundups and morning
briefings). Structure follows the proven 28 Nov winner ("Clear Glyph",
1st place, judge 863747): stat strip, day timeline, numbered cards with
confidence badges, a world map with numbered pins, a date-check bar that
names what is NOT 3 Dec news, and a how-sure legend.

Drawn with Pillow and local Noto fonts only; no network. Deterministic:
same input bytes give the same entry.png every run.

Run:  python3 tools/make_image.py   (writes entry.png next to main.ts)
"""
import hashlib
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 246, 236)
INK = (24, 24, 24)
RED = (178, 34, 26)
DARKRED = (140, 24, 18)
BLUE = (31, 78, 121)
GREY = (96, 92, 84)
RULE = (24, 24, 24)
PANEL = (233, 238, 242)
GOLD = (176, 132, 0)
MAPBG = (226, 214, 180)
LAND = (198, 178, 138)
GREEN = (74, 120, 62)

FONT_DIR = "/usr/share/fonts/truetype/noto/"


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


SERIF = "NotoSerif-Bold.ttf"
SERIF_REG = "NotoSerif-Regular.ttf"
SERIF_IT = "NotoSerif-Italic.ttf"
SANS = "NotoSans-Regular.ttf"
SANS_B = "NotoSans-Bold.ttf"


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hrule(draw, x0, x1, y, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def badge(draw, x, y, text, fill=RED):
    """Small filled tag, returns width used."""
    fnt = font(SANS_B, 10)
    w = int(draw.textlength(text, font=fnt)) + 10
    draw.rectangle([x, y, x + w, y + 15], fill=fill)
    draw.text((x + 5, y + 2), text, font=fnt, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------- stories
# Confidence: OFFICIAL = authority's own record; CONFIRMED = 2+ outlets;
# REPORTED = one outlet or witnesses; CLAIM = one side, unverified.
SUBHEAD = ("Russian strikes kill 24 in Ukraine, Nvidia's chief faces the "
           "Senate, and a $35m Epstein settlement is approved")

STATS = [
    ("24", "killed in Russian strikes on Ukraine"),
    ("740,000", "credit-card records stolen in AI-agent hack"),
    ("$35m", "Epstein estate settlement approved"),
    ("160", "yen per dollar, breached"),
    ("$1.5tn", "Trump military budget ask"),
    ("6", "settler outposts demolished by Israel"),
]

TIMELINE = [
    ("OVERNIGHT", "Strikes hit Kyiv"),
    ("MORNING", "EU ministers on visas"),
    ("MIDDAY", "Huang testifies"),
    ("AFTERNOON", "Epstein deal approved"),
    ("EVENING", "Beirut protests, night 2"),
]

CARDS = [
    {
        "n": 1, "tag": "DRONE WAR", "region": "UKRAINE",
        "badge": "CONFIRMED",
        "headline": "Russian strikes kill 24, German embassy hit",
        "body": "Strikes kill 24 across Ukraine; the German embassy is damaged.",
        "source": "AFP · BBC · Reuters",
        "icon": "burst",
    },
    {
        "n": 2, "tag": "NATO SPLIT", "region": "BRUSSELS",
        "badge": "REPORTED",
        "headline": "NATO split over Russian missiles",
        "body": "Poland asks NATO to consider intercepting missiles over Ukraine.",
        "source": "Reuters",
        "icon": "shield",
    },
    {
        "n": 3, "tag": "CHIP FIGHT", "region": "WASHINGTON",
        "badge": "CONFIRMED",
        "headline": "Nvidia chief testifies; lawyer contradicts him",
        "body": "Huang faces the Senate over diverted AI chips.",
        "source": "Al Jazeera · Reuters",
        "icon": "chip",
    },
    {
        "n": 4, "tag": "RARE CRACKDOWN", "region": "WEST BANK",
        "badge": "OFFICIAL",
        "headline": "Israel demolishes six settler outposts",
        "body": "Troops raze six outposts blamed for attacks.",
        "source": "Israeli military",
        "icon": "house",
    },
    {
        "n": 5, "tag": "SYRIA", "region": "SYRIA",
        "badge": "OFFICIAL",
        "headline": "Trump clears Syria for US military aid",
        "body": "President finds Syria eligible for US military assistance.",
        "source": "White House · Reuters",
        "icon": "flag",
    },
    {
        "n": 6, "tag": "$35M DEAL", "region": "NEW YORK",
        "badge": "OFFICIAL",
        "headline": "Epstein estate's $35m settlement approved",
        "body": "A US judge approves the estate's $35 million settlement.",
        "source": "Reuters",
        "icon": "scale",
    },
    {
        "n": 7, "tag": "SUDAN WAR", "region": "KHARTOUM",
        "badge": "REPORTED",
        "headline": "UAE quits Sudan peace group",
        "body": "The UAE pulls out of the group trying to end Sudan's war.",
        "source": "Reuters",
        "icon": "sun",
    },
    {
        "n": 8, "tag": "WAR CRIMES", "region": "PARIS",
        "badge": "OFFICIAL",
        "headline": "Assad adviser extradited over sarin",
        "body": "Ex-general Bassam Hassan arrives in Paris to face charges.",
        "source": "DW · Euronews",
        "icon": "court",
    },
    {
        "n": 9, "tag": "VISAS", "region": "BRUSSELS",
        "badge": "REPORTED",
        "headline": "EU ministers meet on Russian visas",
        "body": "Interior ministers seek a common line on Russian visas.",
        "source": "Euronews",
        "icon": "passport",
    },
    {
        "n": 10, "tag": "RANSOM BAN", "region": "LONDON",
        "badge": "OFFICIAL",
        "headline": "Hospitals banned from paying ransoms",
        "body": "The UK will ban hospitals and schools from paying ransoms.",
        "source": "BBC",
        "icon": "hospital",
    },
    {
        "n": 11, "tag": "AI HEALTH", "region": "LONDON",
        "badge": "OFFICIAL",
        "headline": "NHS approves AI heart predictor",
        "body": "AI heart-attack predictor approved for NHS use.",
        "source": "BBC",
        "icon": "heart",
    },
    {
        "n": 12, "tag": "WORLD RECORD", "region": "BEIJING",
        "badge": "OFFICIAL",
        "headline": "Douglass first woman under 2:01 in 200 IM",
        "body": "Douglass wins a third straight world title, 2:00.55.",
        "source": "World Aquatics",
        "icon": "waves",
    },
    {
        "n": 13, "tag": "PHILIPPINES", "region": "MANILA",
        "badge": "REPORTED",
        "headline": "Creamline 12th title; Eala hits No. 15",
        "body": "Creamline sweep to a 12th title; Eala hits WTA No. 15.",
        "source": "CurrentPh",
        "icon": "ball",
    },
]

BRIEFS = [
    (14, "S. KOREA", "Ex-first lady's 5-year sentence upheld"),
    (15, "CHINA", "Kim Jong Un visits Tianjin"),
    (16, "IRAN", "Russian experts 'helping Iran build ICBM tech'"),
    (17, "CHINA", "Pentagon confirms China tested space weapon"),
    (18, "USA", "Supreme Court weighs state assault-rifle bans"),
    (19, "USA", "Epstein files bill heads to Trump's desk"),
    (20, "USA", "Rubio warns of war spillover dangers"),
    (21, "TAIWAN", "KMT, TPP and DPP each claim election gains"),
    (22, "MAURITANIA", "Hundreds feared dead in boat incident"),
    (23, "NORWAY", "Nobel Peace Prize body chief loses new term"),
    (24, "GERMANY", "Plans $7bn space defence package"),
    (25, "RUSSIA", "Petrol output falls 24% in November"),
    (26, "LATVIA", "Border stays open, checks tighten"),
    (27, "ISRAEL", "Bennett narrows Eisenkot's path to power"),
    (28, "ARMENIA", "Putin: choose EU or Moscow's union"),
    (29, "USA", "Senators question Nvidia accounting shift"),
    (30, "CHESS", "Gukesh draws Game 7; Sindarov leads by two"),
    (31, "SWIMMING", "Marchand smashes 200 IM record, 1:46.98"),
    (32, "SWIMMING", "Pallister first woman under 3:50, 400 free"),
    (33, "SWIMMING", "Walsh clips 50 fly world record, 23.62"),
    (34, "SKIING", "Klaebo equals Bjorgen record, 114th Cup win"),
    (35, "INDIA", "Rajya Sabha adjourned on bill"),
    (36, "USA", "Michigan State beats Minnesota 81-67"),
    (37, "SCIENCE", "Ancient mountain range traces found"),
    (38, "BRITAIN", "Parliament bans smart glasses"),
    (39, "TECH", "OpenAI reverses Cursor cutoff after SpaceX deal"),
    (40, "DISABILITY", "Disability Day marked worldwide"),
    (41, "USA", "AI firms find encryption weaknesses"),
]

# Map pins: (x fraction, y fraction) on the map panel, card number.
PINS = [
    (1, 0.55, 0.24), (2, 0.47, 0.22), (3, 0.17, 0.34),
    (4, 0.575, 0.40), (5, 0.60, 0.37), (6, 0.20, 0.30),
    (7, 0.54, 0.57), (8, 0.455, 0.25), (10, 0.445, 0.185),
    (12, 0.78, 0.38), (13, 0.82, 0.44),
]

MAP_LEGEND = [
    "1 Kyiv", "2 Brussels", "3 Washington", "4 West Bank",
    "5 Damascus", "6 New York", "7 Khartoum", "8 Paris",
    "9 Brussels", "10 London", "11 London", "12 Beijing",
    "13 Manila",
]

DATE_CHECK = ("Spain votes (Sun 29 Nov) · Black Friday (Fri 27 Nov) · "
              "Macy's 100th parade (Sun 29 Nov) · LA quake (Sat 28 Nov) · "
              "Myanmar wedding strike (Sun 29 Nov) · Davis Cup final (Sun 29 Nov)")


# ---------------------------------------------------------------- icons
def icon(draw, kind, cx, cy, s=24):
    """Small flat geometric motif, centred on (cx, cy), size s."""
    if kind == "burst":
        for a in range(8):
            ang = a * math.pi / 4
            x1 = cx + int(5 * math.cos(ang))
            y1 = cy + int(5 * math.sin(ang))
            x2 = cx + int(s // 2 * math.cos(ang))
            y2 = cy + int(s // 2 * math.sin(ang))
            draw.line([(x1, y1), (x2, y2)], fill=RED, width=3)
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)
    elif kind == "shield":
        draw.polygon([(cx - 10, cy - 11), (cx + 10, cy - 11), (cx + 10, cy + 2),
                      (cx, cy + 12), (cx - 10, cy + 2)], fill=BLUE)
        draw.polygon([(cx - 5, cy - 6), (cx + 5, cy - 6), (cx + 5, cy + 1),
                      (cx, cy + 7), (cx - 5, cy + 1)], fill=(255, 255, 255))
    elif kind == "chip":
        draw.rectangle([cx - 9, cy - 9, cx + 9, cy + 9], fill=INK)
        draw.rectangle([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)
        for dx in (-6, 0, 6):
            draw.line([(cx + dx, cy - 13), (cx + dx, cy - 9)], fill=INK, width=2)
            draw.line([(cx + dx, cy + 9), (cx + dx, cy + 13)], fill=INK, width=2)
        for dy in (-6, 0, 6):
            draw.line([(cx - 13, cy + dy), (cx - 9, cy + dy)], fill=INK, width=2)
            draw.line([(cx + 9, cy + dy), (cx + 13, cy + dy)], fill=INK, width=2)
    elif kind == "house":
        draw.polygon([(cx - 12, cy + 1), (cx, cy - 11), (cx + 12, cy + 1)],
                     fill=RED)
        draw.rectangle([cx - 9, cy + 1, cx + 9, cy + 12], fill=INK)
        draw.rectangle([cx - 3, cy + 4, cx + 3, cy + 12], fill=PAPER)
    elif kind == "flag":
        draw.line([(cx - 10, cy - 12), (cx - 10, cy + 12)], fill=INK, width=3)
        draw.polygon([(cx - 10, cy - 12), (cx + 11, cy - 7), (cx - 10, cy - 2)],
                     fill=RED)
    elif kind == "scale":
        draw.line([(cx, cy - 11), (cx, cy + 11)], fill=INK, width=3)
        draw.line([(cx - 11, cy - 8), (cx + 11, cy - 8)], fill=INK, width=3)
        draw.line([(cx - 11, cy - 8), (cx - 13, cy + 1)], fill=INK, width=2)
        draw.line([(cx - 11, cy - 8), (cx - 9, cy + 1)], fill=INK, width=2)
        draw.line([(cx + 11, cy - 8), (cx + 9, cy + 1)], fill=INK, width=2)
        draw.line([(cx + 11, cy - 8), (cx + 13, cy + 1)], fill=INK, width=2)
        draw.arc([cx - 16, cy - 2, cx - 6, cy + 8], 0, 180, fill=RED, width=2)
        draw.arc([cx + 6, cy - 2, cx + 16, cy + 8], 0, 180, fill=RED, width=2)
        draw.rectangle([cx - 7, cy + 11, cx + 7, cy + 13], fill=INK)
    elif kind == "sun":
        for a in range(8):
            ang = a * math.pi / 4
            x1 = cx + int(8 * math.cos(ang))
            y1 = cy + int(8 * math.sin(ang))
            x2 = cx + int(12 * math.cos(ang))
            y2 = cy + int(12 * math.sin(ang))
            draw.line([(x1, y1), (x2, y2)], fill=GOLD, width=2)
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=GOLD)
    elif kind == "court":
        for dx in (-9, 0, 9):
            draw.line([(cx + dx, cy - 6), (cx + dx, cy + 10)], fill=INK, width=3)
        draw.rectangle([cx - 13, cy - 9, cx + 13, cy - 6], fill=RED)
        draw.rectangle([cx - 13, cy + 10, cx + 13, cy + 13], fill=INK)
    elif kind == "passport":
        draw.rectangle([cx - 9, cy - 12, cx + 9, cy + 12], fill=BLUE)
        draw.ellipse([cx - 4, cy - 6, cx + 4, cy + 2], fill=(255, 255, 255))
        draw.line([(cx - 5, cy + 6), (cx + 5, cy + 6)], fill=(255, 255, 255),
                  width=2)
    elif kind == "hospital":
        draw.rectangle([cx - 11, cy - 11, cx + 11, cy + 11], fill=(255, 255, 255),
                       outline=RED, width=2)
        draw.rectangle([cx - 2, cy - 7, cx + 2, cy + 7], fill=RED)
        draw.rectangle([cx - 7, cy - 2, cx + 7, cy + 2], fill=RED)
    elif kind == "heart":
        draw.ellipse([cx - 10, cy - 8, cx - 1, cy + 1], fill=RED)
        draw.ellipse([cx + 1, cy - 8, cx + 10, cy + 1], fill=RED)
        draw.polygon([(cx - 10, cy - 3), (cx + 10, cy - 3), (cx, cy + 12)],
                     fill=RED)
        draw.line([(cx - 13, cy + 2), (cx - 5, cy + 2), (cx - 2, cy - 3),
                   (cx + 2, cy + 6), (cx + 5, cy + 2), (cx + 13, cy + 2)],
                  fill=(255, 255, 255), width=2)
    elif kind == "waves":
        for k, yy in enumerate((-6, 0, 6)):
            pts = []
            for t in range(0, 25, 2):
                pts.append((cx - 12 + t, yy + (3 if (t // 6) % 2 == 0 else -3)))
            draw.line(pts, fill=BLUE, width=2)
    elif kind == "ball":
        draw.ellipse([cx - 11, cy - 11, cx + 11, cy + 11],
                     outline=INK, width=3)
        draw.arc([cx - 11, cy - 11, cx + 11, cy + 11], 300, 60,
                 fill=RED, width=3)
        draw.arc([cx - 11, cy - 11, cx + 11, cy + 11], 120, 240,
                 fill=RED, width=3)


def scene(draw, card, x0, y0, x1, y1):
    """Flat symbolic scene strip at the top of a card."""
    draw.rectangle([x0, y0, x1, y1], fill=PANEL)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    kind = card["icon"]
    if kind == "burst":
        # Kyiv skyline at night under an explosion
        draw.rectangle([x0, y1 - 14, x1, y1], fill=(38, 44, 66))
        for bx, bh in ((x0 + 8, 22), (x0 + 34, 30), (x0 + 62, 18),
                       (x0 + 92, 26), (x0 + 122, 20)):
            draw.rectangle([bx, y1 - 14 - bh, bx + 22, y1 - 14],
                           fill=(24, 28, 46))
        for a in range(8):
            ang = a * math.pi / 4
            draw.line([(cx + int(6 * math.cos(ang)), cy - 8 + int(6 * math.sin(ang))),
                       (cx + int(15 * math.cos(ang)), cy - 8 + int(15 * math.sin(ang)))],
                      fill=(241, 191, 0), width=3)
        draw.ellipse([cx - 5, cy - 13, cx + 5, cy - 3], fill=(241, 191, 0))
    elif kind == "shield":
        draw.rectangle([x0, y0, x1, y1], fill=(52, 68, 96))
        for dx in (-52, -26, 0, 26, 52):
            draw.ellipse([cx + dx - 2, cy - 12, cx + dx + 2, cy - 8],
                         fill=(241, 191, 0))
        icon(draw, "shield", cx, cy + 2, 30)
    elif kind == "chip":
        draw.rectangle([x0, y0, x1, y1], fill=(20, 30, 44))
        icon(draw, "chip", cx, cy, 34)
        draw.text((x0 + 8, y0 + 6), "AI", font=font(SANS_B, 11),
                  fill=(120, 180, 220))
    elif kind == "house":
        draw.rectangle([x0, y0, x1, y1], fill=(232, 222, 200))
        for dx in (-46, -14, 18, 50):
            draw.polygon([(cx + dx - 14, cy + 8), (cx + dx, cy - 8),
                          (cx + dx + 14, cy + 8)], fill=(120, 100, 70))
            draw.rectangle([cx + dx - 11, cy + 8, cx + dx + 11, cy + 14],
                           fill=(150, 128, 92))
        icon(draw, "house", cx, cy - 4, 30)
    elif kind == "flag":
        draw.rectangle([x0, y0, x1, y1], fill=(206, 32, 40))
        for yy in (y0 + 12, y0 + 24, y0 + 36):
            draw.line([(x0, yy), (x1, yy)], fill=(255, 255, 255), width=5)
        draw.polygon([(x0, y0), (x0 + 52, y0), (x0, y1)], fill=(0, 122, 61))
    elif kind == "scale":
        draw.rectangle([x0, y0, x1, y1], fill=(44, 44, 48))
        draw.rectangle([x0, y0, x1, y0 + 8], fill=GOLD)
        icon(draw, "scale", cx, cy + 2, 34)
    elif kind == "sun":
        draw.rectangle([x0, y0, x1, y1], fill=(238, 214, 160))
        draw.ellipse([cx - 46, cy - 4, cx + 46, cy + 18], fill=(214, 164, 90))
        icon(draw, "sun", cx, cy - 2, 30)
    elif kind == "court":
        draw.rectangle([x0, y0, x1, y1], fill=(74, 88, 110))
        draw.polygon([(cx - 52, cy + 14), (cx, cy - 16), (cx + 52, cy + 14)],
                     fill=(210, 200, 170))
        for dx in (-38, -13, 13, 38):
            draw.line([(cx + dx, cy + 2), (cx + dx, cy + 14)], fill=(240, 236, 220),
                      width=4)
        draw.rectangle([cx - 58, cy + 14, cx + 58, cy + 18], fill=(240, 236, 220))
    elif kind == "passport":
        draw.rectangle([x0, y0, x1, y1], fill=(31, 78, 121))
        for dx in (-44, -16, 12, 40):
            draw.rectangle([cx + dx - 10, cy - 14, cx + dx + 10, cy + 14],
                           fill=(196, 40, 28))
            draw.ellipse([cx + dx - 4, cy - 8, cx + dx + 4, cy], fill=(255, 255, 255))
        draw.rectangle([x0, y0, x1, y0 + 4], fill=(241, 191, 0))
    elif kind == "hospital":
        draw.rectangle([x0, y0, x1, y1], fill=(228, 238, 244))
        draw.rectangle([x0 + 10, y1 - 22, x1 - 10, y1 - 6], fill=(255, 255, 255),
                       outline=RED, width=2)
        draw.line([(x0 + 10, y1 - 14), (x1 - 10, y1 - 14)], fill=RED, width=2)
        icon(draw, "hospital", cx, cy - 2, 30)
    elif kind == "heart":
        draw.rectangle([x0, y0, x1, y1], fill=(240, 226, 228))
        draw.line([(x0 + 8, cy), (cx - 30, cy), (cx - 20, cy - 12),
                   (cx - 8, cy + 10), (cx + 4, cy - 6), (cx + 14, cy),
                   (x1 - 8, cy)], fill=RED, width=3)
        icon(draw, "heart", cx + 34, cy - 12, 20)
    elif kind == "waves":
        draw.rectangle([x0, y0, x1, y1], fill=(28, 90, 140))
        for k, yy in enumerate((y0 + 14, y0 + 26, y0 + 38)):
            pts = []
            for t in range(0, x1 - x0 + 1, 6):
                pts.append((x0 + t, yy + (4 if (t // 12) % 2 == 0 else -4)))
            draw.line(pts, fill=(255, 255, 255), width=3)
        draw.ellipse([cx - 30, cy - 8, cx + 30, cy + 8], fill=(255, 255, 255))
        draw.text((cx - 12, cy - 7), "WR", font=font(SANS_B, 13), fill=RED)
    elif kind == "ball":
        draw.rectangle([x0, y0, x1, y1], fill=(46, 120, 62))
        draw.line([(x0, y1 - 12), (x1, y1 - 12)], fill=(255, 255, 255), width=3)
        draw.ellipse([cx - 14, cy - 16, cx + 14, cy + 12],
                     outline=(255, 255, 255), width=3)
        draw.line([(cx, cy - 16), (cx, cy + 12)], fill=(255, 255, 255), width=2)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 255, 255))


# Simplified continent outlines (fractions of map panel), symbolic.
CONTINENTS = [
    # North America
    [(0.03, 0.30), (0.10, 0.16), (0.20, 0.12), (0.27, 0.20), (0.24, 0.30),
     (0.19, 0.36), (0.14, 0.44), (0.10, 0.52), (0.07, 0.44), (0.04, 0.36)],
    # South America
    [(0.20, 0.56), (0.26, 0.54), (0.30, 0.62), (0.28, 0.74), (0.23, 0.86),
     (0.19, 0.72), (0.17, 0.62)],
    # Europe
    [(0.45, 0.18), (0.50, 0.12), (0.56, 0.14), (0.57, 0.22), (0.52, 0.28),
     (0.47, 0.28), (0.44, 0.22)],
    # Africa
    [(0.47, 0.34), (0.55, 0.32), (0.60, 0.38), (0.58, 0.52), (0.54, 0.64),
     (0.50, 0.56), (0.46, 0.44)],
    # Asia
    [(0.58, 0.14), (0.72, 0.08), (0.88, 0.12), (0.94, 0.24), (0.88, 0.34),
     (0.82, 0.44), (0.76, 0.52), (0.70, 0.44), (0.66, 0.34), (0.60, 0.26)],
    # Australia
    [(0.80, 0.62), (0.88, 0.60), (0.92, 0.66), (0.86, 0.72), (0.79, 0.68)],
]


def draw_map(draw, x0, y0, x1, y1):
    """World map panel with numbered pins matching the cards."""
    draw.rectangle([x0, y0, x1, y1], fill=MAPBG)
    mw, mh = x1 - x0, y1 - y0
    for poly in CONTINENTS:
        pts = [(x0 + fx * mw, y0 + fy * mh) for fx, fy in poly]
        draw.polygon(pts, fill=LAND, outline=(160, 138, 96))
    for n, fx, fy in PINS:
        px, py = x0 + fx * mw, y0 + fy * mh
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                     outline=(255, 255, 255), width=1)
        draw.text((px, py - 1), str(n), font=font(SANS_B, 10),
                  fill=(255, 255, 255), anchor="mm")


def draw_card(draw, card, x0, y0, x1, y1):
    """One numbered story card."""
    draw.rectangle([x0, y0, x1, y1], outline=(200, 194, 178), width=1)
    # number circle
    nx, ny = x0 + 13, y0 + 13
    draw.ellipse([nx - 11, ny - 11, nx + 11, ny + 11], fill=INK)
    draw.text((nx, ny - 1), str(card["n"]), font=font(SANS_B, 12),
              fill=(255, 255, 255), anchor="mm")
    # tag chip
    tw = badge(draw, x0 + 30, y0 + 5, card["tag"])
    # scene strip
    sy0 = y0 + 24
    scene(draw, card, x0 + 1, sy0, x1 - 1, sy0 + 38)
    # region + confidence badge (region truncated if it would hit badge)
    ry = sy0 + 44
    badge_w = len(card["badge"]) * 7 + 10
    badge_x = x1 - 8 - badge_w
    region = card["region"]
    rfnt = font(SANS_B, 10)
    while region and draw.textlength(region, font=rfnt) > badge_x - 12 - x0:
        region = region[:-2] + "…"
    draw.text((x0 + 8, ry), region, font=rfnt, fill=GREY)
    badge(draw, badge_x, ry - 2, card["badge"],
          fill=BLUE if card["badge"] in ("OFFICIAL", "CONFIRMED") else GOLD)
    # headline (shrink to 13pt if it would take 3 lines)
    hfnt = font(SERIF, 15)
    if len(wrap(draw, card["headline"], hfnt, x1 - x0 - 16)) > 2:
        hfnt = font(SERIF, 13)
    hy = draw_wrapped(draw, x0 + 8, ry + 18, card["headline"],
                      hfnt, x1 - x0 - 16, leading=18)
    # body, clamped to 2 lines so it can never hit the source line
    body_lines = wrap(draw, card["body"], font(SANS, 11), x1 - x0 - 16)
    if len(body_lines) > 2:
        body_lines = body_lines[:2]
        body_lines[1] = body_lines[1].rsplit(" ", 1)[0] + " …"
    by = hy + 3
    for line in body_lines:
        draw.text((x0 + 8, by), line, font=font(SANS, 11), fill=INK)
        by += 14
    # source
    draw.text((x0 + 8, y1 - 14), card["source"], font=font(SANS, 10),
              fill=GREY)


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    mx = 40  # margin
    rx = W - mx

    # --- top bar ------------------------------------------------------
    draw.rectangle([0, 0, W, 26], fill=INK)
    draw.text((mx, 5), "THE WORLD IN ONE DAY", font=font(SANS_B, 13),
              fill=(241, 191, 0))
    meta = ("41 STORIES · 9 REGIONS · 16 FIELDS · ALL HAPPENED OR FIRST "
            "REPORTED ON THU 3 DEC 2026")
    draw.text((rx, 7), meta, font=font(SANS, 10), fill=(255, 255, 255),
              anchor="ra")

    # --- date headline + subhead --------------------------------------
    draw.text((W // 2, 32), "Thursday 3 December 2026",
              font=font(SERIF, 50), fill=INK, anchor="ma")
    draw.text((W // 2, 88), SUBHEAD, font=font(SERIF_IT, 17), fill=RED,
              anchor="ma")

    # --- stat strip ----------------------------------------------------
    sy = 116
    cell = (rx - mx) / 6
    for i, (num, label) in enumerate(STATS):
        cx0 = mx + i * cell
        draw.text((cx0 + cell / 2, sy), num, font=font(SERIF, 26),
                  fill=RED, anchor="ma")
        draw_wrapped(draw, cx0 + 8, sy + 30, label, font(SANS, 10),
                     cell - 16, fill=GREY, leading=12)
        if i:
            draw.line([(cx0, sy + 2), (cx0, sy + 48)], fill=(200, 194, 178),
                      width=1)
    hrule(draw, mx, rx, 172)

    # --- timeline -------------------------------------------------------
    ty = 176
    draw.rectangle([mx, ty, rx, ty + 22], fill=INK)
    seg = (rx - mx) / 5
    for i, (when, what) in enumerate(TIMELINE):
        x = mx + i * seg + 6
        draw.text((x, ty + 5), when, font=font(SANS_B, 9), fill=(241, 191, 0))
        lw = draw.textlength(when, font=font(SANS_B, 9))
        draw.text((x + lw + 6, ty + 5), what, font=font(SANS, 10),
                  fill=(255, 255, 255))

    # --- cards ----------------------------------------------------------
    row1_y, row_h = 204, 172
    # row 1: cards 1-3 (200 wide) + map (320 wide)
    cw1, gap = 200, 8
    for i, card in enumerate(CARDS[:3]):
        x0 = mx + i * (cw1 + gap)
        draw_card(draw, card, x0, row1_y, x0 + cw1, row1_y + row_h)
    map_x0 = mx + 3 * (cw1 + gap)
    draw.text((map_x0, row1_y - 0), "", font=font(SANS_B, 10))
    draw_map(draw, map_x0, row1_y, rx, row1_y + row_h)
    draw.rectangle([map_x0, row1_y, rx, row1_y + row_h],
                   outline=(200, 194, 178), width=1)
    draw.text((map_x0 + 8, row1_y + 4), "WHERE IT HAPPENED",
              font=font(SANS_B, 11), fill=INK)
    draw.text((rx - 8, row1_y + 4), "PINS = CARD NUMBERS",
              font=font(SANS, 9), fill=GREY, anchor="ra")

    # rows 2-3: 5 cards each
    cw5 = 180
    gap5 = (rx - mx - 5 * cw5) // 4
    for r, cards in enumerate((CARDS[3:8], CARDS[8:13])):
        y0 = row1_y + (r + 1) * (row_h + 8)
        for i, card in enumerate(cards):
            x0 = mx + i * (cw5 + gap5)
            draw_card(draw, card, x0, y0, x0 + cw5, y0 + row_h)

    # --- also on --------------------------------------------------------
    ay = row1_y + 3 * (row_h + 8) + 4  # 728
    draw.text((mx, ay), "ALSO ON THURSDAY 3 DECEMBER",
              font=font(SERIF, 16), fill=INK)
    hrule(draw, mx + 300, rx, ay + 10, width=1)
    by = ay + 24
    col_w = (rx - mx - 2 * 12) / 3
    for idx, (n, region, text) in enumerate(BRIEFS):
        col, row = idx % 3, idx // 3
        x = mx + col * (col_w + 12)
        y = by + row * 17
        draw.text((x, y), f"{n}", font=font(SANS_B, 11), fill=RED)
        nw = draw.textlength(str(n), font=font(SANS_B, 11))
        draw.text((x + nw + 5, y), region, font=font(SANS_B, 11), fill=INK)
        rw = draw.textlength(region, font=font(SANS_B, 11))
        draw.text((x + nw + rw + 11, y), "— " + text, font=font(SANS, 11),
                  fill=INK)

    # --- date check ------------------------------------------------------
    dy = by + 10 * 17 + 6  # 922
    draw.rectangle([mx, dy, rx, dy + 34], outline=RED, width=2)
    draw.text((mx + 8, dy + 4), "DATE CHECK — NOT 3 DEC NEWS:",
              font=font(SANS_B, 11), fill=RED)
    draw.text((mx + 8, dy + 19), DATE_CHECK, font=font(SANS, 11), fill=INK)

    # --- how sure + footer ------------------------------------------------
    fy = dy + 42
    draw.text((mx, fy), "HOW SURE: ", font=font(SANS_B, 10), fill=INK)
    hx = mx + draw.textlength("HOW SURE: ", font=font(SANS_B, 10))
    for label, desc in (("OFFICIAL", "authority's own record"),
                        ("CONFIRMED", "two or more outlets"),
                        ("REPORTED", "one outlet or witnesses"),
                        ("CLAIM", "one side, unverified")):
        bw = badge(draw, hx, fy - 1, label,
                   fill=BLUE if label in ("OFFICIAL", "CONFIRMED") else GOLD)
        hx += bw + 4
        w = draw.textlength(desc, font=font(SANS, 10))
        draw.text((hx, fy), desc, font=font(SANS, 10), fill=GREY)
        hx += w + 14
    fy += 17
    draw.text((mx, fy), "≈ approx. time · all scenes drawn, not photos · "
              "sources: Reuters, BBC, AFP, AP, Euronews, DW, World Aquatics",
              font=font(SANS, 10), fill=GREY)
    draw.text((rx, fy), "THE WORLD IN ONE DAY · 3 DEC 2026",
              font=font(SANS_B, 10), fill=INK, anchor="ra")

    return img


def main():
    img = render()
    img.save("entry.png", format="PNG", optimize=True)
    data = open("entry.png", "rb").read()
    print(f"entry.png: {len(data)} bytes, "
          f"sha256={hashlib.sha256(data).hexdigest()[:16]}")


if __name__ == "__main__":
    main()

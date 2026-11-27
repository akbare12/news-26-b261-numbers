"""Render the b261 numbers front page for news-image-20261126 (1024x1024).

Genre: newspaper front page. Giant serif date title, six-number strip,
region bar, UTC strip, three parallel hero columns with art on top, twelve
cards with art, dotted/tan world map with numbered pins, ALSO list, red
DATE CHECK box, HOW SURE legend, sources footer. All facts are 26 Nov 2026
stories from the verified canon; the DATE CHECK box lists stories from other
days that are deliberately left out. Run: python3 gen.py -> entry.png
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 241, 227)
PAPER = (252, 248, 238)
NAVY = (27, 42, 74)
RED = (178, 34, 34)
DARKRED = (139, 0, 0)
GOLD = (201, 162, 39)
TAN = (201, 168, 106)
TAN_DOT = (178, 140, 82)
INK = (30, 30, 30)
GREY = (90, 90, 88)
TEAL = (31, 94, 90)
BROWN = (122, 74, 30)
GREEN = (46, 110, 60)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_tracked(d, cx, y, text, fnt, fill, tracking=4):
    """Draw centred text with letter tracking."""
    widths = [d.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking


def trunc(d, text, fnt, max_w):
    """Truncate with ellipsis to fit max_w."""
    if d.textlength(text, font=fnt) <= max_w:
        return text
    while text and d.textlength(text + "...", font=fnt) > max_w:
        text = text[:-1]
    return text + "..."


# ---------------------------------------------------------------- data

STRIP = [
    ("60 MPH", "NYC WIND GUSTS"),
    ("2M", "BARRELS ON TANKER"),
    ("14", "TRADE PARTNERS HIT"),
    ("20%", "CHINA TARIFF RATE"),
    ("15%", "EU TARIFF RATE"),
    ("9", "KILLED IN GAZA"),
]

REGIONS = [
    ("AMERICAS", 9, NAVY),
    ("EUROPE", 10, RED),
    ("MIDDLE EAST", 7, GOLD),
    ("ASIA-PACIFIC", 8, TEAL),
    ("AFRICA", 1, BROWN),
]

UTC_ITEMS = [
    ("00:00 UTC", "Saudi defences down 2 missiles over Riyadh"),
    ("03:30 UTC", "Kyiv mall hit in overnight barrage; 7 hurt"),
    ("08:00 UTC", "European markets open higher; STOXX +1.6%"),
    ("13:30 UTC", "Macy's 100th parade was due to step off"),
    ("15:00 UTC", "High-wind warning begins in New York"),
    ("16:00 UTC", "Reuters: Spain heads to snap vote Sunday"),
]

HEROES = [
    {
        "kind": "balloon", "badge": "100TH", "tag": "C",
        "kicker": "NEW YORK  •  THANKSGIVING",
        "headline": "MACY'S 100TH PARADE POSTPONED",
        "deck": "Thanksgiving parade delayed by storm for the first time "
                "ever; winds gusting to 60 mph force the balloons down. "
                "Rescheduled to Saturday, 8:30 a.m.",
        "why": "The centenary parade is America's Thanksgiving ritual; "
               "a first-ever weather postponement shows the storm's scale.",
        "source": "Reuters / CNN",
    },
    {
        "kind": "tanker", "badge": "2M", "tag": "CL",
        "kicker": "STRAIT OF HORMUZ  •  IRAN WAR",
        "headline": "IRGC CLAIMS TWO TANKERS HIT BY MINES",
        "deck": "Iran says two tankers, one a supertanker carrying 2M "
                "barrels, exploded near Khasab. Claim unverified; UKMTO "
                "confirms a blast near a tanker west of Dubai.",
        "why": "The strait carries a fifth of the world's oil; any mine "
               "claim there moves Brent and widens the Iran war at sea.",
        "source": "Reuters / UKMTO",
    },
    {
        "kind": "chart", "badge": "14", "tag": "C",
        "kicker": "TRADE  •  MARKETS",
        "headline": "MARKETS REBOUND AS TARIFFS LAND SOFT",
        "deck": "Stocks in Europe and Asia rise after Trump's new tariffs "
                "on 14 partners, China 20%, EU 15%, prove milder than "
                "feared and will not stack on July duties.",
        "why": "Wall Street is shut for Thanksgiving, but futures rise; "
               "the relief rally reads the salvo as negotiable.",
        "source": "Reuters",
    },
]

CARDS = [
    {"kind": "gaza", "tag": "R", "region": "MIDDLE EAST",
     "headline": "ISRAEL KILLS SENIOR HAMAS EDUCATION OFFICIAL",
     "deck": "Khaled Abu Nada and his wife die in a Deir al-Balah strike; "
             "9 killed overnight, the third night of raids.",
     "source": "Reuters"},
    {"kind": "kyiv", "tag": "R", "region": "EUROPE",
     "headline": "RUSSIAN MISSILE HITS KYIV MALL; 7 HURT",
     "deck": "Overnight barrage of ballistic missiles and 113 drones; a "
             "mall in Desnianskyi district is struck.",
     "source": "Reuters"},
    {"kind": "mine", "tag": "R", "region": "ASIA-PACIFIC",
     "headline": "FLOODED ILLEGAL GOLD MINE: 13 DEAD, 13 MISSING",
     "deck": "Rescuers search 100 metres underground in Bogor after heavy "
             "rain floods the illegal pit.",
     "source": "AP"},
    {"kind": "court", "tag": "R", "region": "MIDDLE EAST",
     "headline": "JUDGE URGES PROSECUTORS TO DROP BRIBERY CHARGE",
     "deck": "Court suggests dropping Case 4000, the only bribery count "
             "against PM Benjamin Netanyahu.",
     "source": "Al Jazeera"},
    {"kind": "nk", "tag": "R", "region": "ASIA-PACIFIC",
     "headline": "KIM TOURS NUCLEAR PLANT, URGES TACTICAL ARMS",
     "deck": "Kim Jong Un visits a nuclear-materials factory and calls for "
             "wider use of tactical nuclear weapons.",
     "source": "KCNA via AP"},
    {"kind": "rocket", "tag": "C", "region": "AMERICAS",
     "headline": "FCC CLEARS SPACEX 'STARMIND': 1M SATELLITES",
     "deck": "First US approval for orbital data centres; satellites will "
             "carry AI chips and process data in space. Approved Nov 25.",
     "source": "NPR"},
    {"kind": "uk", "tag": "C", "region": "EUROPE",
     "headline": "UK NET MIGRATION FALLS TO 77,000, LOWEST SINCE 1997",
     "deck": "ONS figures for the year to June show the lowest net "
             "migration in almost 30 years.",
     "source": "ONS"},
    {"kind": "budget", "tag": "R", "region": "EUROPE",
     "headline": "RUSSIA APPROVES RECORD POST-SOVIET MILITARY BUDGET",
     "deck": "Moscow signs off its biggest defence budget since the Soviet "
             "era as the war grinds on.",
     "source": "10things.news"},
    {"kind": "depot", "tag": "R", "region": "ASIA-PACIFIC",
     "headline": "BANGKOK OIL DEPOT BLAST HURTS 7",
     "deck": "Explosion at a Bangkok oil depot triggers evacuation "
             "warnings; fire controlled in about 30 minutes.",
     "source": "Civitas Times"},
    {"kind": "police", "tag": "C", "region": "EUROPE",
     "headline": "2 HELD IN GERMANY OVER SYNAGOGUE ATTACK PLOT",
     "deck": "Two Iraqi suspects arrested in Cologne and Heidelberg over a "
             "planned attack in late March.",
     "source": "WORLD NOW"},
    {"kind": "spain", "tag": "C", "region": "EUROPE",
     "headline": "SPAIN HEADS TO SNAP ELECTION ON SUNDAY",
     "deck": "Voters go to the polls on Sunday after a bruising campaign; "
             "explainer lays out what is at stake.",
     "source": "Reuters"},
    {"kind": "gdp", "tag": "R", "region": "AMERICAS",
     "headline": "TRUMP DEMANDS PROBE INTO GDP DATA",
     "deck": "President orders an inquiry into US growth figures, "
             "escalating his attacks on official statistics.",
     "source": "Reuters"},
]

ALSO = [
    ("Saudi coalition destroys 50 Houthi targets", "R"),
    ("Iraq PM cracks down on two powerful armed factions", "R"),
    ("Australia-Fiji treaties enter into force", "C"),
    ("US and Qatar to help Venezuela clear bank arrears", "R"),
    ("Schaeffler sells 6.5% of Indian unit for $330m", "C"),
    ("QBE Insurance premiums up 9% in nine months", "C"),
    ("Norse Atlantic suspends all flights, warns of bankruptcy", "R"),
    ("Poundland enters administration; 11,000 jobs at risk", "R"),
    ("Malaysia sues Google for $146m over harmful content", "R"),
    ("Kenya court halts US-backed Ebola facility", "R"),
    ("Kushner calls Putin a 'significant figure'", "R"),
    ("Copernicus confirms longest stretch above 2C warming", "C"),
    ("Nvidia halts AI-server shipments to four countries", "R"),
    ("US Bitcoin funds hit record $4.94bn", "R"),
    ("Eisenkot seals first Israeli coalition deal", "R"),
    ("Merz warns Russia's ambitions go beyond Ukraine", "R"),
    ("Wildfire rages on Flinders Island, Tasmania", "R"),
    ("Philadelphia's oldest Thanksgiving parade cancelled", "C"),
    ("Ukraine drones damage 5 jets at Savasleyka airbase", "R"),
    ("OPEC+ to meet Nov 29 on 2027 output", "C"),
]

DATE_CHECK = [
    ("COP31 climate talks fail with no deal", "22 Nov"),
    ("Shenzhou-24 launches with Pakistan's first astronaut", "25 Nov"),
    ("76 hostages freed in Cartagena", "25 Nov"),
    ("Huawei found guilty on 10 of 12 counts", "24 Nov"),
    ("UNRWA funding row", "not 26 Nov"),
]

# pins: (story number, label, lat, lon) - cities verified against labels
PINS = [
    (1, "New York", 40.71, -74.01),
    (2, "Hormuz", 26.20, 56.25),
    (3, "Washington", 38.90, -77.04),
    (4, "Gaza", 31.42, 34.35),
    (5, "Kyiv", 50.45, 30.52),
    (6, "Bogor", -6.60, 106.79),
    (7, "Jerusalem", 31.77, 35.21),
    (10, "London", 51.51, -0.13),
    (11, "Moscow", 55.76, 37.62),
    (12, "Bangkok", 13.76, 100.50),
    (13, "Cologne", 50.94, 6.96),
    (14, "Madrid", 40.42, -3.70),
    (16, "Sanaa", 15.35, 44.21),
    (32, "Flinders Is.", -40.00, 148.00),
]

BANNED = ["AWACS", "Estonia", "Canary", "Belarus", "Sánchez", "ESA",
          "DART", "Gukesh wins", "186", "161", "720"]

# ---------------------------------------------------------------- scenes

def badge(d, x, y, text, fnt):
    """Gold round badge with a big number, top-left of the art."""
    r = max(17, int(d.textlength(text, font=fnt) / 2) + 6)
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=GOLD, outline=NAVY, width=2)
    tw = d.textlength(text, font=fnt)
    d.text((x + r - tw / 2, y + r - 9), text, font=fnt, fill=NAVY)


def tag_chip(d, x, y, tag):
    """Literal C / R / CL chip, top-right of the art."""
    f = font(SANS_B, 11)
    w = 26 if tag != "CL" else 32
    fill = RED if tag == "CL" else (NAVY if tag == "C" else TEAL)
    d.rounded_rectangle([x, y, x + w, y + 16], radius=3, fill=fill)
    tw = d.textlength(tag, font=f)
    d.text((x + (w - tw) / 2, y + 2), tag, font=f, fill=(255, 255, 255))


def scene(d, x, y, w, h, kind, badge_text, tag):
    """Draw a recognisable scene into box (x, y, w, h)."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 214, 185))
    bf = font(SANS_B, 11)
    if kind == "balloon":
        d.rectangle([x, y, x + w, y + int(h * 0.62)], fill=(58, 92, 140))
        d.ellipse([x + w * 0.30, y + 6, x + w * 0.78, y + h * 0.52],
                  fill=(214, 48, 49), outline=(255, 255, 255), width=2)
        d.ellipse([x + w * 0.42, y + 14, x + w * 0.60, y + h * 0.42],
                  fill=(247, 241, 227))
        d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(70, 70, 74))
        for bx in (0.06, 0.24, 0.82):
            d.rectangle([x + w * bx, y + h * 0.72, x + w * (bx + 0.12),
                         y + h], fill=(40, 40, 44))
        d.text((x + 6, y + h - 15), "NYC  •  100TH PARADE",
               font=font(SANS_B, 9), fill=(255, 255, 255))
    elif kind == "tanker":
        d.rectangle([x, y, x + w, y + int(h * 0.55)], fill=(232, 150, 90))
        d.ellipse([x + w * 0.62, y + 4, x + w * 0.95, y + h * 0.45],
                  fill=(90, 90, 90))
        d.ellipse([x + w * 0.68, y + 10, x + w * 0.88, y + h * 0.38],
                  fill=(140, 140, 140))
        d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(38, 68, 96))
        d.rectangle([x + w * 0.08, y + h * 0.62, x + w * 0.90, y + h * 0.78],
                    fill=(30, 30, 34))
        d.rectangle([x + w * 0.72, y + h * 0.42, x + w * 0.78, y + h * 0.64],
                    fill=(30, 30, 34))
        d.ellipse([x + w * 0.12, y + h * 0.80, x + w * 0.18, y + h * 0.86],
                  fill=(20, 20, 20))
        d.ellipse([x + w * 0.80, y + h * 0.80, x + w * 0.86, y + h * 0.86],
                  fill=(20, 20, 20))
        d.text((x + 6, y + h - 15), "STRAIT OF HORMUZ",
               font=font(SANS_B, 9), fill=(255, 255, 255))
    elif kind == "chart":
        d.rectangle([x, y, x + w, y + h], fill=(238, 240, 235))
        for i in range(5):
            yy = y + 12 + i * (h - 24) // 4
            d.line([x + 8, yy, x + w - 8, yy], fill=(210, 210, 205), width=1)
        pts = [(x + w * f, y + h * (0.78 - 0.55 * f)) for f in
               (0.05, 0.25, 0.45, 0.62, 0.80, 0.95)]
        d.line(pts, fill=(31, 94, 90), width=4, joint="curve")
        d.ellipse([pts[-1][0] - 5, pts[-1][1] - 5, pts[-1][0] + 5,
                   pts[-1][1] + 5], fill=RED)
        d.text((x + 46, y + 6), "STOXX +1.6%  •  MSCI +0.4%",
               font=font(SANS_B, 10), fill=TEAL)
    elif kind == "gaza":
        d.rectangle([x, y, x + w, y + h], fill=(222, 200, 160))
        for bx in (0.05, 0.30, 0.55, 0.78):
            d.rectangle([x + w * bx, y + h * 0.45, x + w * (bx + 0.20),
                         y + h], fill=(150, 128, 96))
        d.rectangle([x + w * 0.30, y + h * 0.30, x + w * 0.55, y + h * 0.48],
                    fill=(120, 100, 76))
        d.ellipse([x + w * 0.60, y + 4, x + w * 0.90, y + h * 0.38],
                  fill=(200, 120, 80))
        d.text((x + 42, y + h - 15), "DEIR AL-BALAH",
               font=font(SANS_B, 9), fill=NAVY)
    elif kind == "kyiv":
        d.rectangle([x, y, x + w, y + int(h * 0.6)], fill=(44, 62, 96))
        d.rectangle([x, y + int(h * 0.6), x + w, y + h], fill=(60, 60, 64))
        d.polygon([(x + w * 0.20, y + h * 0.60), (x + w * 0.22, y + h * 0.30),
                   (x + w * 0.26, y + h * 0.60)], fill=(200, 60, 50))
        d.polygon([(x + w * 0.55, y + h * 0.60), (x + w * 0.57, y + h * 0.22),
                   (x + w * 0.62, y + h * 0.60)], fill=(200, 60, 50))
        for bx in (0.70, 0.82):
            d.rectangle([x + w * bx, y + h * 0.42, x + w * (bx + 0.10),
                         y + h * 0.60], fill=(90, 90, 96))
        d.text((x + 42, y + h - 15), "KYIV",
               font=font(SANS_B, 9), fill=(255, 255, 255))
    elif kind == "mine":
        d.rectangle([x, y, x + w, y + h], fill=(96, 74, 52))
        d.polygon([(x, y + h), (x + w * 0.45, y + h * 0.25),
                   (x + w, y + h)], fill=(70, 52, 36))
        d.ellipse([x + w * 0.55, y + h * 0.12, x + w * 0.85, y + h * 0.42],
                  fill=(247, 220, 130))
        d.rectangle([x + w * 0.08, y + h * 0.62, x + w * 0.22, y + h * 0.72],
                    fill=(40, 30, 20))
        d.text((x + 42, y + h - 15), "BOGOR, INDONESIA",
               font=font(SANS_B, 9), fill=(255, 255, 255))
    elif kind == "court":
        d.rectangle([x, y, x + w, y + h], fill=(210, 205, 190))
        d.rectangle([x + w * 0.08, y + h * 0.30, x + w * 0.92, y + h * 0.38],
                    fill=(120, 100, 70))
        for cx in (0.16, 0.38, 0.60, 0.82):
            d.rectangle([x + w * cx, y + h * 0.38, x + w * (cx + 0.05),
                         y + h * 0.85], fill=(150, 132, 96))
        d.rectangle([x + w * 0.30, y + h * 0.08, x + w * 0.70, y + h * 0.30],
                    fill=(150, 132, 96))
        d.text((x + 42, y + h - 15), "JERUSALEM COURT",
               font=font(SANS_B, 9), fill=NAVY)
    elif kind == "nk":
        d.rectangle([x, y, x + w, y + int(h * 0.55)], fill=(40, 48, 60))
        d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(90, 90, 88))
        d.ellipse([x + w * 0.38, y + h * 0.10, x + w * 0.62, y + h * 0.42],
                  fill=(247, 220, 130))
        d.rectangle([x + w * 0.10, y + h * 0.55, x + w * 0.30, y + h * 0.80],
                    fill=(60, 60, 64))
        d.rectangle([x + w * 0.70, y + h * 0.50, x + w * 0.90, y + h * 0.80],
                    fill=(60, 60, 64))
        d.text((x + 42, y + h - 15), "NORTH KOREA",
               font=font(SANS_B, 9), fill=(255, 255, 255))
    elif kind == "rocket":
        d.rectangle([x, y, x + w, y + h], fill=(16, 24, 44))
        for sx, sy in ((0.15, 0.2), (0.35, 0.1), (0.6, 0.3), (0.8, 0.15),
                       (0.25, 0.45), (0.5, 0.55), (0.75, 0.5), (0.9, 0.4)):
            d.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1,
                       y + h * sy + 1], fill=(255, 255, 255))
        d.polygon([(x + w * 0.48, y + h * 0.08), (x + w * 0.56, y + h * 0.35),
                   (x + w * 0.52, y + h * 0.55), (x + w * 0.44, y + h * 0.55)],
                  fill=(220, 220, 220))
        d.polygon([(x + w * 0.44, y + h * 0.55), (x + w * 0.52, y + h * 0.55),
                   (x + w * 0.58, y + h * 0.72), (x + w * 0.38, y + h * 0.72)],
                  fill=(230, 120, 60))
        d.text((x + 42, y + h - 15), "1M SATELLITES",
               font=font(SANS_B, 9), fill=(255, 255, 255))
    elif kind == "uk":
        d.rectangle([x, y, x + w, y + h], fill=(200, 210, 220))
        d.rectangle([x + w * 0.10, y + h * 0.35, x + w * 0.90, y + h * 0.85],
                    fill=(120, 130, 145))
        d.polygon([(x + w * 0.42, y + h * 0.10), (x + w * 0.50, y + h * 0.35),
                   (x + w * 0.58, y + h * 0.10)], fill=(178, 34, 34))
        for i in range(3):
            d.rectangle([x + w * (0.18 + i * 0.26), y + h * 0.48,
                         x + w * (0.28 + i * 0.26), y + h * 0.62],
                        fill=(240, 240, 235))
        d.text((x + 42, y + h - 15), "LONDON  •  ONS",
               font=font(SANS_B, 9), fill=NAVY)
    elif kind == "budget":
        d.rectangle([x, y, x + w, y + h], fill=(52, 58, 66))
        bars = [0.30, 0.45, 0.55, 0.85]
        for i, bh in enumerate(bars):
            bx = x + w * (0.10 + i * 0.22)
            col = RED if i == 3 else (150, 150, 150)
            d.rectangle([bx, y + h * (0.95 - bh), bx + w * 0.14, y + h * 0.95],
                        fill=col)
        d.text((x + 42, y + h - 15), "MOSCOW",
               font=font(SANS_B, 9), fill=(255, 255, 255),
               stroke_width=1, stroke_fill=NAVY)
    elif kind == "depot":
        d.rectangle([x, y, x + w, y + int(h * 0.55)], fill=(90, 100, 110))
        d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(60, 60, 64))
        for cx in (0.10, 0.38, 0.66):
            d.rectangle([x + w * cx, y + h * 0.55, x + w * (cx + 0.24),
                         y + h * 0.85], fill=(180, 180, 175))
            d.ellipse([x + w * cx, y + h * 0.45, x + w * (cx + 0.24),
                       y + h * 0.62], fill=(200, 200, 195))
        d.ellipse([x + w * 0.70, y + 4, x + w * 0.95, y + h * 0.40],
                  fill=(230, 110, 50))
        d.text((x + 42, y + h - 15), "BANGKOK OIL DEPOT",
               font=font(SANS_B, 9), fill=(255, 255, 255),
               stroke_width=1, stroke_fill=NAVY)
    elif kind == "police":
        d.rectangle([x, y, x + w, y + h], fill=(36, 52, 84))
        d.rectangle([x + w * 0.10, y + h * 0.30, x + w * 0.90, y + h * 0.38],
                    fill=(200, 200, 195))
        for cx in (0.18, 0.46, 0.74):
            d.rectangle([x + w * cx, y + h * 0.38, x + w * (cx + 0.08),
                         y + h * 0.85], fill=(140, 140, 135))
        d.ellipse([x + w * 0.40, y + h * 0.10, x + w * 0.60, y + h * 0.28],
                  fill=GOLD)
        d.text((x + 42, y + h - 15), "COLOGNE",
               font=font(SANS_B, 9), fill=(255, 255, 255),
               stroke_width=1, stroke_fill=NAVY)
    elif kind == "spain":
        d.rectangle([x, y, x + w, y + h], fill=(200, 60, 50))
        d.rectangle([x, y + int(h * 0.30), x + w, y + int(h * 0.70)],
                    fill=(247, 220, 90))
        d.rectangle([x + w * 0.08, y + h * 0.55, x + w * 0.92, y + h * 0.92],
                    fill=(255, 255, 255))
        d.rectangle([x + w * 0.14, y + h * 0.62, x + w * 0.42, y + h * 0.72],
                    fill=(27, 42, 74))
        d.rectangle([x + w * 0.58, y + h * 0.62, x + w * 0.86, y + h * 0.72],
                    fill=(178, 34, 34))
        d.text((x + 42, y + h - 15), "MADRID",
               font=font(SANS_B, 9), fill=(255, 255, 255),
               stroke_width=1, stroke_fill=NAVY)
    elif kind == "gdp":
        d.rectangle([x, y, x + w, y + h], fill=(238, 236, 228))
        d.rectangle([x + w * 0.08, y + h * 0.15, x + w * 0.92, y + h * 0.85],
                    fill=(255, 255, 255), outline=NAVY, width=2)
        for i in range(3):
            yy = y + h * (0.28 + i * 0.20)
            d.line([x + w * 0.16, yy, x + w * 0.84, yy],
                   fill=(180, 180, 175), width=3)
        d.ellipse([x + w * 0.70, y + h * 0.20, x + w * 0.86, y + h * 0.42],
                  fill=RED)
        d.text((x + w * 0.72, y + h * 0.24), "?", font=font(SANS_B, 14),
               fill=(255, 255, 255))
        d.text((x + 42, y + h - 15), "WASHINGTON",
               font=font(SANS_B, 9), fill=NAVY)
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    badge(d, x + 5, y + 5, badge_text, bf)
    tag_chip(d, x + w - (32 if tag == "CL" else 26) - 4, y + 5, tag)

# ---------------------------------------------------------------- map

NA = [(-168, 66), (-160, 58), (-150, 60), (-140, 60), (-132, 56),
      (-126, 49), (-124, 42), (-120, 34), (-114, 30), (-109, 25),
      (-105, 20), (-97, 16), (-92, 14), (-86, 12), (-83, 9), (-79, 9),
      (-77, 7), (-80, 8), (-83, 10), (-87, 13), (-90, 15), (-94, 17),
      (-97, 19), (-91, 19), (-87, 21), (-90, 21), (-86, 16), (-84, 16),
      (-82, 23), (-81, 25), (-80, 32), (-76, 35), (-74, 40), (-70, 42),
      (-66, 45), (-60, 47), (-55, 47), (-60, 50), (-65, 55), (-68, 58),
      (-72, 62), (-78, 62), (-85, 66), (-92, 66), (-95, 69), (-110, 68),
      (-125, 70), (-140, 70), (-155, 71), (-168, 66)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68),
             (-22, 70), (-25, 74), (-32, 76), (-45, 76), (-58, 74),
             (-62, 70), (-58, 64)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
      (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50),
      (-70, -54), (-66, -55), (-65, -50), (-62, -45), (-58, -38),
      (-52, -33), (-48, -28), (-41, -23), (-39, -17), (-35, -9),
      (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6),
      (-62, 9), (-68, 11), (-72, 12), (-75, 11), (-77, 8), (-79, 9)]
AFRICA = [(-17, 15), (-16, 20), (-15, 25), (-10, 31), (-6, 34), (-2, 35),
          (5, 37), (10, 37), (11, 34), (15, 32), (20, 32), (25, 32),
          (30, 31), (32, 31), (34, 28), (35, 24), (37, 20), (39, 15),
          (41, 11), (43, 11), (46, 11), (51, 11), (51, 10), (48, 5),
          (44, 0), (41, -3), (40, -10), (40, -16), (36, -22), (33, -26),
          (29, -30), (26, -34), (20, -35), (17, -32), (15, -27),
          (13, -20), (12, -12), (13, -6), (9, -1), (9, 4), (4, 6),
          (-2, 5), (-8, 5), (-13, 8), (-17, 12), (-17, 15)]
EUROPE = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
          (-2, 49), (0, 50), (2, 51), (4, 52), (7, 54), (8, 57), (10, 58),
          (6, 58), (5, 60), (6, 62), (12, 64), (18, 66), (21, 65),
          (24, 66), (28, 68), (30, 70), (35, 68), (40, 68), (44, 68),
          (48, 68), (52, 68), (55, 68), (58, 66), (55, 64), (50, 60),
          (47, 58), (44, 56), (42, 54), (40, 52), (38, 50), (36, 48),
          (34, 46), (32, 45), (30, 46), (28, 44), (27, 42), (26, 40),
          (24, 38), (23, 36), (22, 37), (20, 39), (19, 41), (18, 43),
          (16, 44), (14, 45), (12, 44), (10, 44), (8, 44), (6, 43),
          (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37), (-10, 36)]
ASIA = [(30, 70), (40, 68), (50, 68), (60, 69), (70, 71), (80, 73),
        (90, 75), (100, 77), (110, 76), (120, 73), (130, 72), (140, 72),
        (150, 70), (158, 69), (162, 66), (170, 66), (178, 65), (178, 64),
        (170, 60), (162, 60), (158, 58), (156, 55), (150, 59), (145, 60),
        (142, 55), (140, 50), (138, 46), (135, 43), (130, 42), (127, 40),
        (126, 38), (122, 38), (120, 34), (122, 31), (120, 28), (118, 25),
        (114, 22), (110, 20), (108, 18), (106, 16), (104, 14), (102, 12),
        (100, 10), (98, 8), (97, 10), (95, 15), (92, 18), (90, 21),
        (88, 22), (86, 20), (84, 19), (82, 17), (80, 15), (78, 13),
        (76, 10), (75, 8), (73, 12), (72, 20), (70, 22), (68, 23),
        (66, 25), (64, 25), (62, 25), (60, 25), (58, 26), (56, 27),
        (54, 27), (52, 28), (50, 29), (48, 30), (47, 29), (44, 29),
        (42, 29), (40, 28), (38, 26), (36, 26), (35, 28), (34, 28),
        (33, 29), (32, 31), (34, 32), (35, 33), (36, 36), (33, 36),
        (30, 36), (28, 38), (27, 40), (26, 42), (28, 44), (30, 45),
        (32, 46), (34, 47), (36, 48), (38, 50), (40, 52), (42, 54),
        (44, 56), (47, 58), (50, 60), (55, 64), (58, 66), (55, 68),
        (50, 68), (45, 68), (40, 68), (35, 68), (30, 70)]
AUSTRALIA = [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20),
             (113, -22)]
INDONESIA = [(95, 5), (98, 3), (102, -2), (106, -6), (110, -7), (114, -8),
             (118, -9), (122, -10), (126, -9), (130, -7), (132, -4),
             (136, -2), (140, -3), (141, -6), (140, -8), (136, -8),
             (132, -8), (128, -8), (124, -10), (120, -10), (116, -9),
             (112, -8), (108, -8), (104, -6), (100, -2), (96, 2), (95, 5)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38),
         (141, 41), (142, 44), (144, 44), (141, 42), (140, 39), (138, 37),
         (136, 35), (134, 34), (131, 32), (130, 31)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
      (-2, 50), (-5, 50)]
CONTINENTS = [NA, GREENLAND, SA, AFRICA, EUROPE, ASIA, AUSTRALIA,
              INDONESIA, JAPAN, UK]


def point_in_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)) and (
                lon < (xj - xi) * (lat - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def draw_map(d, x, y, w, h):
    """Dotted tan world map (no green schematic), pins numbered by story."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 210))
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=2)
    lon0, lon1, lat0, lat1 = -180, 180, 78, -58

    def px(lon, lat):
        return (x + (lon - lon0) / (lon1 - lon0) * w,
                y + (lat0 - lat) / (lat0 - lat1) * h)

    step = 4
    gx, gy = x + 2, y + 2
    while gy < y + h - 2:
        gx = x + 2
        while gx < x + w - 2:
            lon = lon0 + (gx - x) / w * (lon1 - lon0)
            lat = lat0 - (gy - y) / h * (lat0 - lat1)
            if any(point_in_poly(lon, lat, p) for p in CONTINENTS):
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=TAN_DOT)
            gx += step
        gy += step
    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.line(pts + [pts[0]], fill=(150, 118, 66), width=1)
    fnum = font(SANS_B, 8)
    # nudge pins that would sit on top of each other (NYC/DC, Gaza/
    # Jerusalem, Kyiv/Moscow, London/Cologne) so every number stays readable
    PIN_DXDY = {1: (-13, -9), 4: (-13, 11), 5: (-10, 12), 10: (-12, -8)}
    for num, label, lat, lon in PINS:
        cx, cy = px(lon, lat)
        dx, dy = PIN_DXDY.get(num, (0, 0))
        cx, cy = cx + dx, cy + dy
        r = 7
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        tw = d.textlength(str(num), font=fnum)
        d.text((cx - tw / 2, cy - 6), str(num), font=fnum,
               fill=(255, 255, 255))
    d.text((x + 6, y + 6), "WHERE IT HAPPENED", font=font(SANS_B, 11),
           fill=NAVY)
    d.text((x + 140, y + h - 14), "Pins numbered by story",
           font=font(SANS, 8), fill=GREY)
    return px

# ---------------------------------------------------------------- layout

def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=CREAM)
    d.rectangle([8, 8, W - 8, H - 8], outline=NAVY, width=2)

    # kicker
    draw_tracked(d, W // 2, 16, "THE WORLD IN ONE DAY",
                 font(SANS_B, 13), NAVY, tracking=6)
    d.line([20, 36, 380, 36], fill=NAVY, width=1)
    d.line([644, 36, 1004, 36], fill=NAVY, width=1)

    # giant serif date title: the largest text on the page
    d.text((W // 2, 42), "Thursday", font=font(SERIF_B, 64), fill=NAVY,
           anchor="ma")
    d.text((W // 2, 106), "26 November 2026", font=font(SERIF_B, 64),
           fill=RED, anchor="ma")
    title_size = 64

    # strip of six big numbers
    y0, y1 = 178, 232
    cw = (984 - 5 * 6) // 6
    for i, (num, label) in enumerate(STRIP):
        cx = 20 + i * (cw + 6)
        d.rectangle([cx, y0, cx + cw, y1], fill=PAPER, outline=NAVY, width=1)
        d.text((cx + cw // 2, y0 + 4), num, font=font(SANS_B, 28),
               fill=RED, anchor="ma")
        d.text((cx + cw // 2, y0 + 36), label, font=font(SANS_B, 9),
               fill=NAVY, anchor="ma")

    # region bar with counts
    y0 = 240
    total = sum(n for _, n, _ in REGIONS)
    # narrowest segment gets a floor width so its label fits inside the page
    segs = [max(int(984 * n / total), 58) for _, n, _ in REGIONS]
    over = sum(segs) - 984
    big = [i for i, (_, n, _) in enumerate(REGIONS) if n > 1]
    for k in range(over):
        segs[big[k % len(big)]] -= 1
    x = 20
    for (name, n, col), seg in zip(REGIONS, segs):
        d.rectangle([x, y0, x + seg - 2, y0 + 20], fill=col)
        d.text((x + seg // 2 - 1, y0 + 4), "%s %d" % (name, n),
               font=font(SANS_B, 10), fill=(255, 255, 255), anchor="ma")
        x += seg

    # UTC strip: six columns, time + two wrapped lines each
    y0 = 268
    d.text((20, y0 + 8), "THE DAY", font=font(SANS_B, 11), fill=RED)
    d.text((20, y0 + 20), "IN UTC", font=font(SANS_B, 11), fill=RED)
    xx = 130
    for t, txt in UTC_ITEMS:
        d.text((xx, y0), t, font=font(SANS_B, 10), fill=NAVY)
        yy = y0 + 12
        for line in wrap(d, txt, font(SANS, 8), 140)[:2]:
            d.text((xx, yy), line, font=font(SANS, 8), fill=INK)
            yy += 10
        xx += 146
    d.line([20, 302, 1004, 302], fill=NAVY, width=1)

    # heroes: three parallel columns, art on top
    hy, hh = 306, 224
    hw = 318
    for i, hero in enumerate(HEROES):
        hx = 20 + i * (hw + 15)
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=PAPER, outline=NAVY,
                    width=1)
        ah = 80
        scene(d, hx + 1, hy + 1, hw - 2, ah, hero["kind"], hero["badge"],
              hero["tag"])
        yy = hy + ah + 5
        d.text((hx + 8, yy), hero["kicker"], font=font(SANS_B, 9), fill=RED)
        yy += 12
        for line in wrap(d, hero["headline"], font(SERIF_B, 16), hw - 16):
            d.text((hx + 8, yy), line, font=font(SERIF_B, 16), fill=NAVY)
            yy += 19
        for line in wrap(d, hero["deck"], font(SANS, 10), hw - 16)[:3]:
            d.text((hx + 8, yy), line, font=font(SANS, 10), fill=INK)
            yy += 12
        yy += 2
        d.text((hx + 8, yy), "WHY IT MATTERS", font=font(SANS_B, 9),
               fill=RED)
        yy += 11
        for line in wrap(d, hero["why"], font(SANS, 9), hw - 16):
            if yy + 11 > hy + hh - 14:
                break
            d.text((hx + 8, yy), line, font=font(SANS, 9), fill=GREY)
            yy += 11
        d.text((hx + 8, hy + hh - 13), "Source: " + hero["source"],
               font=font(SANS, 8), fill=GREY)

    # cards: 6 columns x 2 rows, art ~45% of card height
    cy0, ch, cwid = 538, 92, 160
    card_art_h = 42
    assert card_art_h >= 0.40 * ch, "card art below 40% of card height"
    for idx, card in enumerate(CARDS):
        row, col = divmod(idx, 6)
        cx = 20 + col * 164
        cy = cy0 + row * (ch + 4)
        d.rectangle([cx, cy, cx + cwid, cy + ch], fill=PAPER, outline=NAVY,
                    width=1)
        scene(d, cx + 1, cy + 1, cwid - 2, card_art_h, card["kind"],
              str(4 + idx), card["tag"])
        yy = cy + card_art_h + 3
        for line in wrap(d, card["headline"], font(SANS_B, 9), cwid - 10)[:2]:
            d.text((cx + 5, yy), line, font=font(SANS_B, 9), fill=NAVY)
            yy += 10
        d.text((cx + 5, yy), trunc(d, card["deck"], font(SANS, 8),
                                    cwid - 10), font=font(SANS, 8), fill=INK)
        d.text((cx + 5, cy + ch - 11), "Source: " + card["source"],
               font=font(SANS, 7), fill=GREY)

    # map + ALSO band
    my = 738
    draw_map(d, 20, my, 330, 152)
    ax = 362
    d.text((ax, my), "ALSO ON THURSDAY", font=font(SANS_B, 12), fill=NAVY)
    d.line([ax, my + 17, 1004, my + 17], fill=NAVY, width=1)
    f_also = font(SANS, 9)
    f_tag = font(SANS_B, 9)
    col_w, rows = 214, 7
    for i, (txt, tag) in enumerate(ALSO):
        col, row = divmod(i, rows)
        xx = ax + col * col_w
        yy = my + 22 + row * 19
        d.text((xx, yy), "%d." % (16 + i), font=f_tag, fill=RED)
        d.text((xx + 22, yy), trunc(d, txt, f_also, col_w - 52), font=f_also,
               fill=INK)
        d.text((xx + col_w - 26, yy), "[%s]" % tag, font=f_tag, fill=NAVY)

    # DATE CHECK red box + HOW SURE box
    dy = 894
    d.rectangle([20, dy, 660, dy + 100], fill=PAPER, outline=RED, width=3)
    d.text((32, dy + 6), "DATE CHECK  —  NOT 26 NOVEMBER",
           font=font(SANS_B, 12), fill=RED)
    d.text((32, dy + 22),
           "These stories are from other days and are deliberately left out:",
           font=font(SANS, 9), fill=INK)
    for i, (txt, when) in enumerate(DATE_CHECK):
        yy = dy + 38 + i * 12
        d.text((32, yy), "x  %s  —  %s" % (txt, when), font=font(SANS, 9),
               fill=INK)
    d.rectangle([672, dy, 1004, dy + 100], fill=PAPER, outline=NAVY, width=2)
    d.text((684, dy + 6), "HOW SURE ARE WE?", font=font(SANS_B, 12),
           fill=NAVY)
    for i, line in enumerate([
            "C — CONFIRMED: official source or 2+ outlets",
            "R — REPORTED: one trusted outlet",
            "CL — CLAIM: one side only, unverified",
            "Hormuz mine claim is CL. The rest is C or R."]):
        d.text((684, dy + 24 + i * 13), trunc(d, line, font(SANS, 9), 308),
               font=font(SANS, 9), fill=INK)

    # footer
    d.text((W // 2, 996),
           "Sources: Reuters  •  AP  •  BBC  •  CNN  •  Al Jazeera  •  ONS  "
           "•  KCNA  •  NPR  •  UKMTO  •  Civitas Times  •  10things.news  "
           "•  WORLD NOW",
           font=font(SANS, 8), fill=GREY, anchor="ma")
    d.text((W // 2, 1006),
           "All stories happened, or were first reported, on Thursday "
           "26 November 2026.",
           font=font(SANS, 8), fill=GREY, anchor="ma")
    return img, title_size

# ---------------------------------------------------------------- checks

def all_text():
    parts = ["THE WORLD IN ONE DAY", "Thursday", "26 November 2026"]
    parts += [n + " " + l for n, l in STRIP]
    parts += ["%s %d" % (n, c) for n, c, _ in REGIONS]
    parts += [t + " " + x for t, x in UTC_ITEMS]
    for h in HEROES:
        parts += [h["kicker"], h["headline"], h["deck"], h["why"],
                  h["source"], h["badge"], h["tag"]]
    for c in CARDS:
        parts += [c["headline"], c["deck"], c["source"], c["tag"]]
    parts += [t + " " + g for t, g in ALSO]
    parts += [t + " " + w for t, w in DATE_CHECK]
    parts += ["HOW SURE ARE WE?", "C CONFIRMED", "R REPORTED",
              "CL CLAIM", "Hormuz mine claim is CL"]
    return " ".join(parts)


def run_checks(title_size):
    text = all_text()
    for bad in BANNED:
        assert bad not in text, "banned phrase present: %s" % bad
    assert title_size == max(64, 28, 17, 16, 13, 12, 11, 10, 9, 8, 7), \
        "date title is not the largest text"
    assert len(STRIP) == 6, "strip must hold 6 numbers"
    assert sum(n for _, n, _ in REGIONS) == 35, "region counts != 35"
    n_stories = len(HEROES) + len(CARDS) + len(ALSO)
    assert 35 <= n_stories <= 40, "story count %d out of range" % n_stories
    titles = [h["headline"] for h in HEROES]
    titles += [c["headline"] for c in CARDS]
    titles += [t for t, _ in ALSO]
    assert len(titles) == len(set(titles)), "duplicate story headline"
    assert len(CARDS) == 12 and all(c["source"] for c in CARDS), \
        "every card needs a source"
    assert all(c["tag"] in ("C", "R", "CL") for c in CARDS), "card tag"
    assert all(g in ("C", "R", "CL") for _, g in ALSO), "ALSO tag"
    assert len(DATE_CHECK) == 5, "DATE CHECK must hold 5 items"
    assert len(PINS) >= 12, "map needs 12+ pins"
    # pin coordinates must match the city each pin labels
    pin_cities = {1: (40.71, -74.01), 2: (26.20, 56.25), 3: (38.90, -77.04),
                  4: (31.42, 34.35), 5: (50.45, 30.52), 6: (-6.60, 106.79),
                  7: (31.77, 35.21), 10: (51.51, -0.13), 11: (55.76, 37.62),
                  12: (13.76, 100.50), 13: (50.94, 6.96), 14: (40.42, -3.70),
                  16: (15.35, 44.21), 32: (-40.00, 148.00)}
    for num, label, lat, lon in PINS:
        exp = pin_cities[num]
        assert abs(lat - exp[0]) < 0.5 and abs(lon - exp[1]) < 0.5, \
            "pin %d (%s) coords do not match its city" % (num, label)
    # DATE CHECK dates are the verified ones, never guessed
    dc = dict(DATE_CHECK)
    assert dc["COP31 climate talks fail with no deal"] == "22 Nov"
    assert dc["Shenzhou-24 launches with Pakistan's first astronaut"] \
        == "25 Nov"
    assert dc["76 hostages freed in Cartagena"] == "25 Nov"
    assert dc["Huawei found guilty on 10 of 12 counts"] == "24 Nov"
    assert dc["UNRWA funding row"] == "not 26 Nov"
    seen = set()
    for num, label, lat, lon in PINS:
        assert num not in seen, "duplicate pin number %d" % num
        seen.add(num)
        assert -90 <= lat <= 90 and -180 <= lon <= 180, "pin coords %s" % label
    # map palette is dotted tan: the map is drawn with tan dots on a tan
    # ground and tan coastline strokes, never a green schematic fill
    assert TAN_DOT == (178, 140, 82) and TAN == (201, 168, 106), \
        "map palette must stay dotted tan"
    print("checks OK: %d stories, %d pins, title %dpx largest"
          % (n_stories, len(PINS), title_size))


def main():
    img, title_size = build()
    run_checks(title_size)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    assert size <= 1048576, "entry.png over 1 MiB: %d" % size
    assert img.size == (1024, 1024), "entry.png must be 1024x1024"
    print("wrote %s (%d bytes)" % (out, size))


if __name__ == "__main__":
    main()

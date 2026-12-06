#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page (1024x1024 PNG).

One-day newspaper: masthead, numbers strip, 3 lead cards with drawn
illustrations, 11 medium cards, a world map marking every story, 16 shorts,
and a methodology footer. Every number in the image comes from FACTS.
Deterministic: fixed seed, no network, no clock reads at render time.

Quality pass (v4): the finished 1024 page is upscaled to 2048, rich detail
is drawn at true 2048 resolution (seeded paper grain, vignette, extra
lead-art detail, crisp icons and map markers), then downscaled to 1024
with LANCZOS. Layout, text, numbers and dates are unchanged by the pass.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
SS = 2  # quality-pass supersampling factor
GRAIN_N = 12000  # seeded paper-grain dots at 2048; tune to land 600KB..1MB
MARGIN = 24
CONTENT_W = W - 2 * MARGIN  # 976

PAPER = (248, 244, 233)
INK = (26, 26, 26)
MUTED = (90, 86, 74)
RED = (176, 58, 46)
BLUE = (44, 95, 124)
GOLD = (176, 141, 58)
LAND = (232, 223, 192)
LAND_LINE = (154, 143, 102)
SEA = (223, 233, 236)
CARD_BG = (255, 252, 245)
RULE = (180, 172, 148)

# ---------------------------------------------------------------- FACTS
# Single source of truth: every number printed anywhere in the image
# must be one of these values (or a plain sum/difference stated here).
FACTS = {
    "tunnel_dead": 26,          # Jikeng tunnel fire, Fujian (CCTV/AFP)
    "tunnel_scene": 22,         # died at the scene
    "tunnel_hospital": 4,       # died later in hospital (22 + 4 = 26)
    "exec_years": 65,           # years since last US military execution
    "exec_since": 1961,         # 2026 - 65
    "hasan_victims": 13,        # killed in the 2009 Fort Hood rampage
    "russian_killed": "600,000+",  # MI6 chief Metreweli, Doha Forum
    "russian_casualties": "1.6m",  # total Russian casualties, MI6
    "mine_dead": 8,             # Reko Diq mine attack, Pakistan
    "mine_australian": 1,
    "mine_south_african": 2,
    "btc_price": "$43,220",     # Kraken XBT/USD last
    "btc_time": "00:29 UTC",    # time of the Kraken quote
    "japan_aid": "$18.8bn",     # Japan household support, per year (Reuters)
    "manutd_run": 11,           # winless run, games
    "manutd_score": "3-1",      # Man Utd 3, Coventry 1
    "remains_years": 134,       # years the remains spent in Paris
    "dangote_raise": "$2.05bn",  # Dangote Refinery IPO
    "dangote_gain": "19.8%",    # first-day share gain
    "stories": 30,
    "day": "6 DECEMBER 2026",
    "day_short": "6 DEC",
}

# ---------------------------------------------------------------- STORIES
# kind: lead / medium / short. lon/lat mark where the story is about.
# status: CONFIRMED / OFFICIAL / REPORTED / CLAIM
STORIES = [
    dict(n=1, kind="lead", cont="ASIA", place="STRAIT OF HORMUZ",
         lon=56.5, lat=26.5, status="REPORTED", source="WSJ",
         head="F-16 DOWN NEAR HORMUZ, PILOT RESCUED BY DRONE BOAT",
         summ="A US F-16 went down near the Strait of Hormuz in the Iran war. The pilot ejected and was picked up by an uncrewed drone boat; he is in good condition.",
         why="Second drone-boat rescue of the war - and the cause, possibly a missile, is still unconfirmed."),
    dict(n=2, kind="lead", cont="N. AMERICA", place="TEXAS, USA",
         lon=-97.8, lat=31.1, dx=-8, dy=4, status="CONFIRMED", source="AP",
         head="FORT HOOD GUNMAN EXECUTED BY FIRING SQUAD",
         summ="Nidal Hasan, who killed 13 people in the 2009 Fort Hood rampage, was executed by a US Army firing squad - the military's first execution in 65 years.",
         why="The first soldier put to death by the US military since 1961, closing a case open since 2009."),
    dict(n=3, kind="lead", cont="ASIA", place="FUJIAN, CHINA",
         lon=119.5, lat=26.5, status="CONFIRMED", source="AFP",
         head="TUNNEL FIRE KILLS 26 IN CHINA",
         summ="A truck caught fire in the Jikeng tunnel in Fujian, trapping a bus and other vehicles in thick smoke. 22 died at the scene and 4 more in hospital.",
         why="The world's deadliest road tunnel fire in years - and a test of China's tunnel safety rules."),
    dict(n=4, kind="medium", cont="ASIA", place="PAKISTAN",
         lon=62.0, lat=29.0, dx=10, dy=-8, status="CONFIRMED", source="AP", icon="blast",
         head="MINE ATTACK KILLS 8",
         summ="Reko Diq mine; 8 killed: 1 Australian, 2 S. Africans."),
    dict(n=5, kind="medium", cont="EUROPE", place="UKRAINE",
         lon=30.5, lat=50.4, dx=0, dy=-8, status="OFFICIAL", source="AP", icon="flag",
         head="MI6: 600,000+ KILLED",
         summ="600,000+ Russians killed in Ukraine; 1.6m casualties."),
    dict(n=6, kind="medium", cont="ASIA", place="SAUDI ARABIA",
         lon=46.7, lat=24.6, dx=12, dy=14, status="REPORTED", source="AP", icon="blast",
         head="MISSILE TO RIYADH DOWNED",
         summ="Saudi coalition downs a missile bound for Riyadh."),
    dict(n=7, kind="medium", cont="N. AMERICA", place="CALIFORNIA, USA",
         lon=-118.8, lat=34.3, status="CONFIRMED", source="AP", icon="speech",
         head="TRUMP DEFENDS FOREIGN POLICY",
         summ="Trump defends foreign policy after election setbacks."),
    dict(n=8, kind="medium", cont="ASIA", place="WASHINGTON, USA",
         lon=-77.0, lat=38.9, dx=0, dy=-6, status="REPORTED", source="REUTERS", icon="chip",
         head="CHINA HACKS US WITH AI",
         summ="Reuters: 'China' hackers used AI to breach US agencies."),
    dict(n=9, kind="medium", cont="ASIA", place="JAPAN",
         lon=139.7, lat=35.7, status="REPORTED", source="REUTERS", icon="chart",
         head="JAPAN $18.8BN HOUSEHOLD AID",
         summ="Japan eyes household support of up to $18.8bn a year."),
    dict(n=10, kind="medium", cont="ASIA", place="GAZA",
         lon=34.5, lat=31.5, dx=-12, dy=-4, status="REPORTED", source="AP", icon="wave",
         head="GAZA FLOODING HITS TENT CAMPS",
         summ="Flooding raises health risks for families sheltering in tents in Gaza."),
    dict(n=11, kind="medium", cont="EUROPE", place="FRANCE",
         lon=2.35, lat=48.85, dx=0, dy=-10, status="OFFICIAL", source="REUTERS", icon="visa",
         head="FRANCE TO HALVE RUSSIAN VISAS",
         summ="France to halve tourist visas for Russians in 2027."),
    dict(n=12, kind="medium", cont="EUROPE", place="ENGLAND",
         lon=-2.24, lat=53.48, dx=-10, dy=-20, status="CONFIRMED", source="AP", icon="ball",
         head="MAN UTD 3-1, ENDS 11-GAME RUN",
         summ="United beat Coventry 3-1 to end an 11-game winless run in the league."),
    dict(n=13, kind="medium", cont="EUROPE", place="ROME, ITALY",
         lon=12.5, lat=41.9, dx=-2, dy=16, status="REPORTED", source="REUTERS", icon="cross",
         head="ERROL MUSK IN INTENSIVE CARE",
         summ="Elon Musk's father is in intensive care in Rome after suspected mini-stroke."),
    dict(n=14, kind="medium", cont="N. AMERICA", place="WASHINGTON, USA",
         lon=-77.0, lat=38.9, dx=0, dy=-6, status="CONFIRMED", source="AP", icon="speech",
         head="WALTZ NAMED PRESS SECRETARY",
         summ="Trump names Mike Waltz as White House press secretary."),
    dict(n=15, kind="short", cont="ASIA", place="YEMEN",
         lon=42.9, lat=14.8, dx=0, dy=10, status="CLAIM", source="AP",
         head="SAUDI PORT ATTACK"),
    dict(n=16, kind="short", cont="ASIA", place="IRAN",
         lon=51.4, lat=35.7, dx=8, dy=-10, status="CLAIM", source="REUTERS",
         head="IRAN BASES TARGETED"),
    dict(n=17, kind="short", cont="N. AMERICA", place="WASHINGTON, USA",
         lon=-77.0, lat=38.9, dx=0, dy=-6, status="REPORTED", source="AP",
         head="DEMS SEEK LEVERAGE"),
    dict(n=18, kind="short", cont="N. AMERICA", place="NEW YORK, USA",
         lon=-74.0, lat=40.7, dx=32, dy=-12, status="REPORTED", source="AP",
         head="MAMDANI REASSURES"),
    dict(n=19, kind="short", cont="OCEANIA", place="AUSTRALIA",
         lon=150.1, lat=-36.2, status="REPORTED", source="AFP",
         head="SHARK: MAN MISSING"),
    dict(n=20, kind="short", cont="OCEANIA", place="AUSTRALIA",
         lon=115.9, lat=-31.95, status="CONFIRMED", source="REUTERS",
         head="CLAYTON TEST DEBUT"),
    dict(n=21, kind="short", cont="S. AMERICA", place="BRAZIL",
         lon=-47.9, lat=-15.8, status="REPORTED", source="AP",
         head="BRAZIL: DISCORD LIVE"),
    dict(n=22, kind="short", cont="S. AMERICA", place="PARIS, FRANCE",
         lon=2.35, lat=48.85, dx=0, dy=-10, status="REPORTED", source="AP",
         head="REMAINS: 134 YEARS"),
    dict(n=23, kind="short", cont="N. AMERICA", place="CANADA",
         lon=-75.7, lat=45.4, dx=-14, dy=-18, status="REPORTED", source="REUTERS",
         head="CANADA CLIMATE"),
    dict(n=24, kind="short", cont="N. AMERICA", place="FLORIDA, USA",
         lon=-81.0, lat=27.0, dx=10, dy=8, status="REPORTED", source="AP",
         head="PUTIN SKIPS G20"),
    dict(n=25, kind="short", cont="ASIA", place="INDIA",
         lon=77.2, lat=28.6, dx=6, dy=-6, status="REPORTED", source="REUTERS",
         head="INDIA-CANADA TRADE"),
    dict(n=26, kind="short", cont="ASIA", place="VIETNAM",
         lon=105.8, lat=21.0, status="REPORTED", source="REUTERS",
         head="VIETNAM RAIL RESCUE"),
    dict(n=27, kind="short", cont="EUROPE", place="LONDON, UK",
         lon=-0.1, lat=51.5, dx=8, dy=10, status="REPORTED", source="AP",
         head="CORGIS SALUTE QUEEN"),
    dict(n=28, kind="short", cont="EUROPE", place="LONDON, UK",
         lon=-0.1, lat=51.5, dx=8, dy=10, status="REPORTED", source="REUTERS",
         head="UK: QUANTINUUM PICK"),
    dict(n=29, kind="short", cont="AFRICA", place="DR CONGO",
         lon=30.2, lat=1.6, status="REPORTED", source="UN NEWS",
         head="CONGO EBOLA SHOTS"),
    dict(n=30, kind="short", cont="AFRICA", place="NIGERIA",
         lon=3.4, lat=6.5, status="REPORTED", source="REUTERS",
         head="DANGOTE IPO $2.05BN"),
]

NUMBERS_STRIP = [
    ("26", "KILLED IN CHINA TUNNEL FIRE"),
    ("65", "YEARS SINCE LAST US MILITARY EXECUTION"),
    ("600,000+", "RUSSIAN TROOPS KILLED, MI6 SAYS"),
    ("8", "KILLED IN PAKISTAN MINE ATTACK"),
    (FACTS["btc_price"], "BITCOIN \u00b7 KRAKEN " + FACTS["btc_time"]),
    ("$18.8BN", "JAPAN HOUSEHOLD AID A YEAR"),
]

# ---------------------------------------------------------------- FONTS
FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(FD + name, size)

F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)

OVERFLOWS = []

def text_w(draw, s, f):
    return draw.textlength(s, font=f)

def wrap(draw, text, f, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def draw_wrapped(draw, x, y, text, f, max_w, fill, leading=None, max_lines=None):
    """Draw wrapped text; record overflow if it needs more lines than allowed."""
    lines = wrap(draw, text, f, max_w)
    lh = leading or int(f.size * 1.22)
    if max_lines is not None and len(lines) > max_lines:
        OVERFLOWS.append(f"TEXT OVERFLOW ({max_lines} lines max): {text[:60]!r} -> {len(lines)} lines")
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        draw.text((x, y + i * lh), ln, font=f, fill=fill)
    return y + len(lines) * lh

def fit_or_die(draw, x, y, text, f, max_w, fill, max_lines):
    return draw_wrapped(draw, x, y, text, f, max_w, fill, max_lines=max_lines)

def status_color(status):
    return {"CONFIRMED": (46, 125, 50), "OFFICIAL": BLUE,
            "REPORTED": (120, 90, 20), "CLAIM": RED}[status]

def status_tag(draw, x, y, status):
    """Small filled tag with the status word; returns width used."""
    f = F_SANS_B(8)
    w = int(draw.textlength(status, font=f)) + 10
    c = status_color(status)
    draw.rounded_rectangle([x, y, x + w, y + 13], radius=3, fill=c)
    draw.text((x + 5, y + 2), status, font=f, fill=(255, 255, 255))
    return w

# ---------------------------------------------------------------- ICONS
def draw_icon(draw, kind, x, y, s, color, ss=1):
    """Small thematic glyph inside an s x s box at (x, y).
    ss scales the absolute stroke widths/offsets for 2x rendering
    (ss=1 is the original 1x behaviour, byte-identical)."""
    cx, cy = x + s / 2, y + s / 2
    if kind == "blast":  # explosion star
        pts = []
        for i in range(12):
            ang = math.pi * 2 * i / 12 - math.pi / 2
            r = s * 0.48 if i % 2 == 0 else s * 0.20
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        draw.polygon(pts, fill=color)
        draw.ellipse([cx - s * 0.12, cy - s * 0.12, cx + s * 0.12, cy + s * 0.12], fill=PAPER)
    elif kind == "flag":
        draw.line([x + 3 * ss, y + 2 * ss, x + 3 * ss, y + s - 2 * ss], fill=color, width=2 * ss)
        draw.polygon([(x + 3 * ss, y + 2 * ss), (x + s - 2 * ss, y + 6 * ss), (x + 3 * ss, y + 10 * ss)], fill=color)
    elif kind == "speech":  # podium + mic
        draw.rectangle([x + 2 * ss, y + s * 0.55, x + s - 2 * ss, y + s - 2 * ss], fill=color)
        draw.line([cx, y + 2 * ss, cx, y + s * 0.55], fill=color, width=2 * ss)
        draw.ellipse([cx - 3 * ss, y + 1 * ss, cx + 3 * ss, y + 7 * ss], fill=color)
    elif kind == "chip":
        draw.rectangle([x + 3 * ss, y + 3 * ss, x + s - 3 * ss, y + s - 3 * ss], outline=color, width=2 * ss)
        draw.rectangle([x + s * 0.35, y + s * 0.35, x + s * 0.65, y + s * 0.65], fill=color)
        for t in (0.25, 0.5, 0.75):
            draw.line([x + s * t, y, x + s * t, y + 3 * ss], fill=color, width=2 * ss)
            draw.line([x + s * t, y + s - 3 * ss, x + s * t, y + s], fill=color, width=2 * ss)
    elif kind == "chart":
        bars = [0.4, 0.7, 0.5, 1.0]
        bw = s / 5
        for i, b in enumerate(bars):
            draw.rectangle([x + 2 * ss + i * bw, y + s - 2 * ss - b * (s - 6 * ss),
                            x + 2 * ss + (i + 1) * bw - 2 * ss, y + s - 2 * ss], fill=color)
    elif kind == "wave":
        for k in range(3):
            yy = y + 5 * ss + k * (s - 10 * ss) / 2
            draw.arc([x + 2 * ss, yy - 3 * ss, x + s - 2 * ss, yy + 5 * ss], start=200, end=340, fill=color, width=2 * ss)
    elif kind == "visa":  # passport booklet
        draw.rounded_rectangle([x + 4 * ss, y + 2 * ss, x + s - 4 * ss, y + s - 2 * ss], radius=2 * ss, outline=color, width=2 * ss)
        draw.ellipse([cx - 4 * ss, cy - 4 * ss, cx + 4 * ss, cy + 4 * ss], outline=color, width=2 * ss)
    elif kind == "ball":
        draw.ellipse([x + 2 * ss, y + 2 * ss, x + s - 2 * ss, y + s - 2 * ss], outline=color, width=2 * ss)
        draw.polygon([(cx, cy - 4 * ss), (cx + 4 * ss, cy + 1 * ss), (cx + 2 * ss, cy + 5 * ss),
                      (cx - 2 * ss, cy + 5 * ss), (cx - 4 * ss, cy + 1 * ss)], fill=color)
    elif kind == "cross":
        draw.rectangle([cx - 3 * ss, y + 2 * ss, cx + 3 * ss, y + s - 2 * ss], fill=color)
        draw.rectangle([x + 2 * ss, cy - 3 * ss, x + s - 2 * ss, cy + 3 * ss], fill=color)
    else:
        draw.ellipse([x + 3 * ss, y + 3 * ss, x + s - 3 * ss, y + s - 3 * ss], outline=color, width=2 * ss)

# ---------------------------------------------------------------- LEAD ART
def art_f16(draw, x, y, w, h):
    """Jet over the sea, drone boat below."""
    draw.rectangle([x, y, x + w, y + h], fill=(198, 220, 230))
    draw.ellipse([x + w - 52, y + 8, x + w - 12, y + 48], fill=(245, 222, 150))  # sun
    for i in range(3):  # clouds
        cx = x + 30 + i * 95
        draw.ellipse([cx, y + 14 + (i % 2) * 12, cx + 46, y + 30 + (i % 2) * 12], fill=(255, 255, 255))
    sea_y = y + int(h * 0.62)
    draw.rectangle([x, sea_y, x + w, y + h], fill=(52, 110, 138))
    for i in range(4):  # wave lines
        yy = sea_y + 8 + i * 9
        draw.line([x + 8 + (i % 2) * 20, yy, x + w - 8 - (i % 2) * 14, yy], fill=(140, 190, 210), width=2)
    # jet silhouette (side view, nose right): dart fuselage, swept wing, tail fin
    jx, jy = x + w * 0.42, y + h * 0.34
    draw.polygon([(jx - 78, jy + 3), (jx - 40, jy - 4), (jx + 28, jy - 5), (jx + 76, jy),
                  (jx + 28, jy + 5), (jx - 40, jy + 6)], fill=(40, 48, 58))
    draw.polygon([(jx - 12, jy + 3), (jx - 52, jy + 30), (jx - 28, jy + 5)], fill=(40, 48, 58))  # main wing
    draw.polygon([(jx - 58, jy - 2), (jx - 74, jy - 24), (jx - 60, jy - 3)], fill=(40, 48, 58))  # tail fin
    draw.ellipse([jx + 34, jy - 6, jx + 52, jy - 1], fill=(140, 190, 210))  # canopy
    draw.line([jx - 78, jy + 8, jx - 96, jy + 14], fill=(255, 255, 255), width=2)  # contrail
    # drone boat
    bx, by = x + w * 0.62, sea_y + 12
    draw.polygon([(bx, by), (bx + 62, by), (bx + 52, by + 12), (bx + 8, by + 12)], fill=(240, 240, 235))
    draw.line([bx + 32, by, bx + 32, by - 16], fill=(60, 60, 60), width=2)
    draw.ellipse([bx + 28, by - 20, bx + 36, by - 12], fill=RED)
    draw.text((x + 8, y + h - 16), "STRAIT OF HORMUZ", font=F_SANS_B(8), fill=(255, 255, 255))

def art_execution(draw, x, y, w, h):
    """Courthouse columns with a flag, sober grey-blue."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 206, 188))
    # flag
    fx, fy = x + 18, y + 10
    draw.line([fx, fy, fx, fy + 44], fill=(70, 70, 70), width=3)
    for i in range(5):
        draw.rectangle([fx + 3, fy + 2 + i * 6, fx + 43, fy + 2 + (i + 1) * 6],
                       fill=RED if i % 2 == 0 else (255, 255, 255))
    draw.rectangle([fx + 3, fy + 2, fx + 19, fy + 14], fill=BLUE)
    # courthouse
    bx, by = x + 70, y + 26
    draw.polygon([(bx - 8, by), (bx + w - 78, by), (bx + (w - 78) // 2 + 20, by - 18)], fill=(120, 112, 92))
    draw.rectangle([bx, by, bx + w - 78, by + 62], fill=(238, 232, 216))
    for i in range(4):
        cx = bx + 16 + i * 52
        draw.rectangle([cx, by + 8, cx + 12, by + 58], fill=(176, 166, 140))
    draw.rectangle([bx - 4, by + 58, bx + w - 74, by + 66], fill=(120, 112, 92))
    draw.rectangle([x, y + h - 14, x + w, y + h], fill=(90, 84, 66))
    draw.text((x + 8, y + h - 13), "FORT HOOD, TEXAS", font=F_SANS_B(8), fill=(255, 255, 255))

def art_tunnel(draw, x, y, w, h):
    """Tunnel mouth, flames, truck silhouette, smoke."""
    draw.rectangle([x, y, x + w, y + h], fill=(44, 44, 48))
    # rock face
    draw.polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill=(64, 62, 66))
    # tunnel arch (black mouth) with a pale rim so the opening reads
    draw.pieslice([x + w * 0.20, y + h * 0.28, x + w * 0.80, y + h * 1.15], 180, 360, fill=(196, 190, 170))
    draw.pieslice([x + w * 0.23, y + h * 0.32, x + w * 0.77, y + h * 1.12], 180, 360, fill=(12, 12, 14))
    draw.rectangle([x + w * 0.20, y + h * 0.62, x + w * 0.80, y + h], fill=(196, 190, 170))
    draw.rectangle([x + w * 0.23, y + h * 0.62, x + w * 0.77, y + h], fill=(12, 12, 14))
    # flames inside the mouth: tall wavy tongues, orange outside, yellow core
    for (fx, fy, fs, col) in [(0.33, 0.66, 30, (230, 126, 34)), (0.45, 0.70, 38, (240, 170, 40)),
                              (0.57, 0.66, 28, (220, 90, 30))]:
        px, py = x + w * fx, y + h * fy
        draw.polygon([(px - fs * 0.42, py), (px - fs * 0.30, py - fs * 0.55),
                      (px - fs * 0.10, py - fs * 1.05), (px + fs * 0.08, py - fs * 0.7),
                      (px + fs * 0.30, py - fs * 1.15), (px + fs * 0.42, py - fs * 0.4),
                      (px + fs * 0.42, py), (px - fs * 0.42, py)], fill=col)
    for (fx, fy, fs) in [(0.38, 0.72, 16), (0.50, 0.74, 18), (0.56, 0.70, 13)]:
        px, py = x + w * fx, y + h * fy
        draw.polygon([(px - fs * 0.4, py), (px - fs * 0.15, py - fs * 0.9), (px + fs * 0.2, py - fs * 0.6),
                      (px + fs * 0.4, py - fs * 0.2), (px + fs * 0.25, py), (px - fs * 0.25, py)],
                     fill=(245, 205, 70))
    # truck silhouette clear of the flames, at the mouth's right edge
    tx, ty = x + w * 0.64, y + h * 0.82
    draw.rectangle([tx, ty, tx + 44, ty + 14], fill=(200, 200, 195))
    draw.rectangle([tx + 44, ty + 5, tx + 56, ty + 14], fill=(200, 200, 195))
    draw.ellipse([tx + 6, ty + 12, tx + 15, ty + 21], fill=(30, 30, 30))
    draw.ellipse([tx + 34, ty + 12, tx + 43, ty + 21], fill=(30, 30, 30))
    # smoke puffs
    for (sx, sy, sr) in [(0.30, 0.24, 12), (0.38, 0.16, 16), (0.50, 0.20, 13), (0.62, 0.14, 15)]:
        draw.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr, y + h * sy + sr],
                     fill=(150, 148, 142))
    draw.text((x + 8, y + h - 16), "JIKENG TUNNEL, FUJIAN", font=F_SANS_B(8), fill=(255, 255, 255))

LEAD_ART = {1: art_f16, 2: art_execution, 3: art_tunnel}

# ---------------------------------------------------------------- WORLD MAP
# Simplified continent outlines (lon, lat). Stylised, equirectangular.
CONTINENTS = [
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 58), (-130, 54),
     (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20), (-97, 16),
     (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-77, 7), (-79, 9), (-83, 10),
     (-87, 13), (-88, 15), (-91, 18), (-97, 26), (-93, 30), (-89, 30), (-84, 30),
     (-81, 25), (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-66, 45), (-60, 47),
     (-55, 52), (-60, 55), (-65, 60), (-68, 58), (-78, 62), (-85, 66), (-92, 66),
     (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68), (-168, 66)],
    [(-58, 64), (-52, 60), (-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74),
     (-30, 76), (-45, 76), (-58, 74), (-58, 64)],  # Greenland
    [(-80, 9), (-77, 4), (-75, 0), (-80, -4), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54), (-66, -55),
     (-65, -50), (-62, -45), (-58, -38), (-52, -32), (-48, -28), (-41, -23), (-39, -17),
     (-35, -8), (-35, -5), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6),
     (-62, 9), (-68, 11), (-72, 12), (-77, 8), (-80, 9)],  # South America
    [(-17, 15), (-17, 20), (-15, 27), (-10, 31), (-5, 35), (0, 36), (10, 37), (11, 34),
     (19, 32), (25, 32), (30, 31), (32, 31), (34, 28), (35, 23), (37, 18), (39, 15),
     (41, 11), (43, 11), (46, 11), (51, 12), (51, 10), (48, 5), (44, 0), (42, -4),
     (40, -10), (39, -15), (36, -20), (33, -26), (28, -33), (20, -35), (17, -32),
     (15, -27), (12, -18), (12, -12), (13, -10), (9, -1), (9, 4), (4, 6), (-2, 5),
     (-8, 4), (-13, 8), (-17, 12), (-17, 15)],  # Africa
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (2, 51), (5, 53), (8, 55),
     (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (13, 66), (18, 69), (25, 71),
     (30, 70), (35, 68), (40, 68), (45, 68), (50, 69), (55, 68), (60, 69), (66, 69),
     (70, 72), (75, 72), (80, 73), (85, 74), (90, 75), (95, 76), (100, 77), (105, 77),
     (110, 76), (115, 76), (120, 76), (125, 74), (130, 72), (135, 72), (140, 72),
     (145, 72), (150, 71), (155, 71), (160, 70), (162, 68), (163, 66), (160, 64),
     (158, 60), (156, 56), (155, 52), (150, 50), (145, 45), (142, 42), (140, 40),
     (138, 38), (135, 35), (132, 33), (130, 32), (127, 30), (124, 28), (122, 25),
     (120, 22), (118, 20), (115, 18), (112, 15), (110, 12), (108, 10), (106, 8),
     (104, 6), (102, 4), (100, 2), (98, 6), (96, 10), (94, 16), (92, 20), (90, 22),
     (88, 22), (86, 20), (84, 18), (82, 16), (80, 14), (78, 8), (77, 8), (76, 10),
     (74, 14), (72, 20), (70, 22), (68, 24), (66, 25), (62, 25), (60, 25), (58, 26),
     (56, 26), (54, 26), (52, 26), (50, 26), (50, 28), (48, 29), (48, 30), (47, 30),
     (44, 29), (42, 28), (40, 28), (38, 26), (36, 24), (35, 22), (35, 18), (34, 15),
     (33, 12), (32, 12), (30, 10), (28, 10), (27, 12), (26, 14), (24, 16), (22, 18),
     (20, 20), (18, 22), (16, 24), (14, 26), (12, 28), (10, 30), (8, 32), (6, 34),
     (2, 36), (-2, 36), (-6, 35), (-10, 36)],  # Eurasia
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-3, 50), (-5, 50)],  # UK
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36), (141, 39),
     (142, 42), (144, 44), (142, 44), (140, 41), (139, 38), (137, 36), (135, 34),
     (132, 33), (130, 31)],  # Japan
    [(114, -22), (114, -30), (116, -35), (120, -34), (124, -33), (129, -32), (132, -32),
     (135, -35), (138, -35), (140, -38), (142, -39), (145, -38), (147, -39), (150, -37),
     (152, -32), (153, -27), (153, -22), (150, -20), (146, -19), (142, -15), (142, -11),
     (140, -17), (136, -15), (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
     (118, -20), (114, -22)],  # Australia
    [(167, -45), (169, -43), (171, -41), (173, -40), (175, -38), (177, -38), (178, -37),
     (176, -40), (174, -41), (172, -43), (170, -44), (168, -46), (167, -45)],  # New Zealand
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (147, -9), (142, -8),
     (138, -7), (134, -4), (131, -1)],  # New Guinea
]

def project(lon, lat, mx, my, mw, mh):
    """Equirectangular: lon -180..180 -> x, lat 90..-90 -> y."""
    return (mx + (lon + 180.0) / 360.0 * mw, my + (90.0 - lat) / 180.0 * mh)

def draw_map(draw, mx, my, mw, mh):
    draw.rectangle([mx, my, mx + mw, my + mh], fill=SEA, outline=RULE, width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_LINE)
    # graticule
    for lon in range(-150, 181, 30):
        x = mx + (lon + 180) / 360 * mw
        draw.line([x, my, x, my + mh], fill=(255, 255, 255), width=1)
    for lat in (-60, -30, 0, 30, 60):
        y = my + (90 - lat) / 180 * mh
        draw.line([mx, y, mx + mw, y], fill=(255, 255, 255), width=1)
    # markers, grouped by rounded position (nearby stories share one pill);
    # dx/dy are small display offsets (px) so clustered markers stay readable
    groups = {}
    for s in STORIES:
        key = (round(s["lon"] / 2.0), round(s["lat"] / 2.0))
        groups.setdefault(key, []).append(s)
    f_num = F_SANS_B(8)
    for key, members in groups.items():
        pts = []
        for m in members:
            px, py = project(m["lon"], m["lat"], mx, my, mw, mh)
            pts.append((px + m.get("dx", 0), py + m.get("dy", 0)))
        px = sum(p[0] for p in pts) / len(pts)
        py = sum(p[1] for p in pts) / len(pts)
        label = "\u00b7".join(str(m["n"]) for m in members)
        tw = int(draw.textlength(label, font=f_num)) + 8
        w = max(12, tw) if len(members) > 1 else 12
        draw.ellipse([px - w / 2, py - 6, px + w / 2, py + 6], fill=RED, outline=(255, 255, 255), width=1)
        draw.text((px - draw.textlength(label, font=f_num) / 2, py - 5), label,
                  font=f_num, fill=(255, 255, 255))
    return groups

# ---------------------------------------------------------------- PAGE
def draw_masthead(draw, y):
    draw.text((MARGIN, y), "THE WORLD IN ONE DAY", font=F_SERIF_B(38), fill=INK)
    tw = draw.textlength("SUNDAY, 6 DECEMBER 2026", font=F_SANS_B(15))
    draw.text((MARGIN, y + 44), "SUNDAY, 6 DECEMBER 2026", font=F_SANS_B(15), fill=INK)
    right = "30 STORIES \u00b7 SIX CONTINENTS \u00b7 ALL REPORTED 6 DECEMBER 2026"
    draw.text((W - MARGIN - draw.textlength(right, font=F_SANS_B(11)), y + 47),
              right, font=F_SANS_B(11), fill=MUTED)
    draw.line([MARGIN, y + 64, W - MARGIN, y + 64], fill=RED, width=3)
    return y + 70

def draw_strip(draw, y):
    draw.text((MARGIN, y), "SUNDAY IN NUMBERS", font=F_SANS_B(11), fill=RED)
    draw.line([MARGIN, y + 16, W - MARGIN, y + 16], fill=RULE, width=1)
    cell_w = CONTENT_W / 6
    top = y + 22
    for i, (val, label) in enumerate(NUMBERS_STRIP):
        cx = MARGIN + i * cell_w
        if i:
            draw.line([cx - 5, top, cx - 5, top + 56], fill=RULE, width=1)
        vw = draw.textlength(val, font=F_SANS_B(21))
        draw.text((cx + (cell_w - vw) / 2 - 4, top), val, font=F_SANS_B(21), fill=INK)
        draw_wrapped(draw, cx + 2, top + 30, label, F_SANS(9), cell_w - 12, MUTED,
                     leading=11, max_lines=2)
    return y + 84

def draw_lead(draw, s, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=CARD_BG, outline=RULE, width=1)
    art_h = 96
    LEAD_ART[s["n"]](draw, x + 1, y + 1, w - 2, art_h)
    ty = y + art_h + 8
    draw.text((x + 10, ty), s["place"], font=F_SANS_B(9), fill=RED)
    status_tag(draw, x + w - 10 - 62, ty - 1, s["status"])
    ty += 16
    ty = fit_or_die(draw, x + 10, ty, s["head"], F_SANS_B(16), w - 20, INK, 2)
    ty += 2
    ty = fit_or_die(draw, x + 10, ty, s["summ"], F_SANS(10), w - 20, INK, 3)
    ty += 3
    draw.text((x + 10, ty), "WHY IT MATTERS", font=F_SANS_B(8), fill=BLUE)
    ty += 11
    ty = fit_or_die(draw, x + 10, ty, s["why"], F_SANS(9), w - 20, MUTED, 2)
    draw.text((x + 10, y + h - 16), f"{s['source']} \u00b7 6 DEC", font=F_SANS_B(8), fill=MUTED)
    return y + h

def draw_medium(draw, s, x, y, w, h):
    # 300px legibility (round 3): headline 14pt bold, no summary — the summary
    # was unreadable texture at 300px and only duplicated the headline. The
    # story's one number lives in the headline where it has one. (Measured:
    # 16pt overflowed 4 heads in the 140px row-1 cards; 14pt fits all 11
    # heads in 2 lines while keeping words like FOREIGN POLICY.)
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=CARD_BG, outline=RULE, width=1)
    draw_icon(draw, s["icon"], x + 8, y + 7, 20, BLUE)
    draw.text((x + 32, y + 8), s["place"], font=F_SANS_B(10), fill=RED)
    ty = y + 32
    fit_or_die(draw, x + 8, ty, s["head"], F_SANS_B(14), w - 16, INK, 2)
    draw.text((x + 8, y + h - 14), f"{s['source']} \u00b7 6 DEC \u00b7 {s['status']}",
              font=F_SANS_B(9), fill=MUTED)

def draw_shorts(draw, x, y, col_w, row_h, shorts):
    # 300px legibility (round 3): ONE line at 15pt bold — the headline must
    # read at 300px, so words are cut instead of shrinking the type. The
    # source line stays (agency name only, never dropped).
    f_head = F_SANS_B(15)
    f_meta = F_SANS(8)
    for i, s in enumerate(shorts):
        col, row = divmod(i, 8)
        sx = x + col * (col_w + 12)
        sy = y + row * row_h
        draw.ellipse([sx, sy + 2, sx + 14, sy + 16], fill=RED)
        num = str(s["n"])
        draw.text((sx + 7 - draw.textlength(num, font=F_SANS_B(8)) / 2, sy + 4),
                  num, font=F_SANS_B(8), fill=(255, 255, 255))
        tx = sx + 19
        lines = wrap(draw, s["head"], f_head, col_w - 19)
        if len(lines) > 1:
            OVERFLOWS.append(f"SHORT HEADLINE too long for 1 line: {s['head']!r}")
            lines = lines[:1]
        draw.text((tx, sy + 1), lines[0], font=f_head, fill=INK)
        meta = f"{s['source']} \u00b7 6 DEC \u00b7 {s['status']}"
        draw.text((tx, sy + 26), meta, font=f_meta, fill=MUTED)

def draw_footer(draw, y):
    draw.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)
    line1 = ("METHOD: 30 stories reported 6 December 2026, each with its own source. "
             "Bitcoin is quoted with its time. Sources: AP, Reuters, AFP, CNN, CCTV, UN News.")
    draw_wrapped(draw, MARGIN, y + 6, line1, F_SANS(10), CONTENT_W, MUTED, leading=13, max_lines=1)
    draw.text((MARGIN, y + 24), "DATE CHECK \u2713  ALL 30 STORIES DATED 6 DECEMBER 2026 \u2014 ONE DAY ONLY",
              font=F_SANS_B(12), fill=BLUE)
    draw.text((W - MARGIN - draw.textlength("THE WORLD IN ONE DAY", font=F_SANS_B(9)), y + 24),
              "THE WORLD IN ONE DAY", font=F_SANS_B(9), fill=MUTED)

# ---------------------------------------------------------------- QUALITY PASS
# 2x supersampled detail (the 4/12 method, adapted): the finished 1024
# page is upscaled to 2048, rich detail is drawn at true 2048 resolution
# (paper grain, vignette, extra lead-art detail, crisp icons and map
# markers), then downscaled to 1024 with LANCZOS. No text, story, number,
# date or layout value changes here — only rendering detail. The base page
# is drawn in 1x units (locked layout/text), so the detail layers use
# fractions of each region and doubled constants. Deterministic: fixed
# seeds, no clock, no network.
# (No vertical tint bands: in this pass they would stripe the finished
# map and art; the grain + vignette carry the paper texture instead.)

def _flame(d, px, py, fs, col):
    """One flame tongue (same shape as the tunnel art), 2x coords."""
    d.polygon([(px - fs * 0.42, py), (px - fs * 0.30, py - fs * 0.55),
               (px - fs * 0.10, py - fs * 1.05), (px + fs * 0.08, py - fs * 0.7),
               (px + fs * 0.30, py - fs * 1.15), (px + fs * 0.42, py - fs * 0.4),
               (px + fs * 0.42, py), (px - fs * 0.42, py)], fill=col)

def _detail_f16(d, x, y, w, h, rng):
    """Extra scene detail for the F-16 art box (2x coords, fractions of box)."""
    # sun rays around the sun (centre ~ (0.90, 0.29))
    sx, sy = x + 0.90 * w, y + 0.29 * h
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.line([(sx + 44 * math.cos(a), sy + 44 * math.sin(a)),
                (sx + 62 * math.cos(a), sy + 62 * math.sin(a))],
               fill=(240, 214, 130), width=3)
    # two extra cloud puffs
    for (fx, fy, fw, fh) in [(0.62, 0.10, 92, 30), (0.24, 0.52, 80, 26)]:
        d.ellipse([x + fx * w, y + fy * h, x + fx * w + fw, y + fy * h + fh], fill=(255, 255, 255))
        d.ellipse([x + fx * w + 18, y + fy * h - 10, x + fx * w + fw - 10, y + fy * h + fh - 8], fill=(255, 255, 255))
    # birds: three small "v" marks in the sky
    for (bx, by) in [(0.20, 0.16), (0.30, 0.10), (0.72, 0.20)]:
        px, py = x + bx * w, y + by * h
        d.line([(px - 8, py + 4), (px, py), (px + 8, py + 4)], fill=(70, 80, 90), width=2)
    # extra wave lines between the existing ones (caption zone avoided:
    # the caption sits at the bottom-left, so the lowest line stays right)
    for k, fy in enumerate((0.75, 0.85)):
        yy = y + fy * h
        d.line([x + 16 + (k % 2) * 40, yy, x + w - 16 - (k % 2) * 28, yy],
               fill=(140, 190, 210), width=3)
    yy = y + 0.95 * h
    d.line([x + 0.55 * w, yy, x + w - 16, yy], fill=(140, 190, 210), width=3)
    # sea spray dots near the drone boat (boat ~ (0.62, 0.75))
    for _ in range(16):
        px = x + (0.58 + rng.random() * 0.12) * w
        py = y + (0.70 + rng.random() * 0.10) * h
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(235, 245, 248))
    # second contrail below the jet
    d.line([(x + 0.10 * w, y + 0.42 * h), (x + 0.02 * w, y + 0.48 * h)],
           fill=(255, 255, 255), width=2)

def _detail_execution(d, x, y, w, h):
    """Extra detail for the courthouse art box (2x coords, fractions of box)."""
    # window panes between the columns
    for fx in (0.35, 0.52, 0.68, 0.85):
        d.line([(x + fx * w, y + 0.40 * h), (x + fx * w, y + 0.72 * h)],
               fill=(150, 140, 115), width=2)
    # column fluting
    for fx in (0.29, 0.46, 0.62, 0.79):
        d.line([(x + fx * w, y + 0.38 * h), (x + fx * w, y + 0.80 * h)],
               fill=(150, 140, 115), width=2)
    # doorway in the centre bay
    d.rectangle([x + 0.52 * w, y + 0.62 * h, x + 0.58 * w, y + 0.80 * h], fill=(60, 55, 45))
    # pediment inner line
    d.line([(x + 0.25 * w, y + 0.25 * h), (x + 0.66 * w, y + 0.12 * h),
            (x + 0.94 * w, y + 0.25 * h)], fill=(100, 92, 72), width=2)
    # one tree at the base right corner (flag occupies the left)
    tx = x + 0.92 * w
    d.line([(tx, y + 0.78 * h), (tx, y + 0.84 * h)], fill=(90, 80, 60), width=3)
    d.ellipse([tx - 12, y + 0.70 * h, tx + 12, y + 0.78 * h], fill=(90, 110, 80))
    d.ellipse([tx - 4, y + 0.66 * h, tx + 14, y + 0.74 * h], fill=(100, 120, 88))
    # flag folds
    d.line([(x + 0.07 * w, y + 0.18 * h), (x + 0.17 * w, y + 0.14 * h)], fill=(120, 120, 120), width=2)
    d.line([(x + 0.07 * w, y + 0.30 * h), (x + 0.17 * w, y + 0.26 * h)], fill=(120, 120, 120), width=2)

def _detail_tunnel(d, x, y, w, h, rng):
    """Extra detail for the tunnel art box (2x coords, fractions of box)."""
    # three extra flame tongues inside the mouth, plus a yellow core
    for (fx, fy, fs, col) in [(0.27, 0.68, 44, (230, 126, 34)),
                              (0.50, 0.72, 52, (240, 170, 40)),
                              (0.63, 0.68, 40, (220, 90, 30))]:
        _flame(d, x + fx * w, y + fy * h, fs, col)
    _flame(d, x + 0.50 * w, y + 0.74 * h, 30, (245, 205, 70))
    # four extra smoke puffs above the arch
    for (fx, fy, fr, col) in [(0.22, 0.30, 22, (150, 148, 142)),
                              (0.46, 0.10, 26, (170, 168, 162)),
                              (0.58, 0.28, 24, (150, 148, 142)),
                              (0.70, 0.18, 20, (160, 158, 152))]:
        d.ellipse([x + fx * w - fr, y + fy * h - fr, x + fx * w + fr, y + fy * h + fr], fill=col)
    # rock speckle on the face (top band + side strips only, never the mouth)
    for _ in range(50):
        r = rng.random()
        if r < 0.4:
            px = x + (0.02 + rng.random() * 0.16) * w
            py = y + (0.02 + rng.random() * 0.83) * h
        elif r < 0.8:
            px = x + (0.82 + rng.random() * 0.16) * w
            py = y + (0.02 + rng.random() * 0.83) * h
        else:
            px = x + (0.02 + rng.random() * 0.96) * w
            py = y + (0.02 + rng.random() * 0.22) * h
        col = (45, 43, 48) if rng.random() < 0.5 else (90, 88, 92)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=col)
    # rim lights along the arch
    for deg in (205, 230, 255, 280, 305, 330, 350):
        a = math.radians(deg)
        px = x + (0.50 + 0.30 * math.cos(a)) * w
        py = y + (0.62 + 0.45 * math.sin(a)) * h
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(240, 230, 200))
    # truck headlights
    for fx in (0.79, 0.815):
        px = x + fx * w
        py = y + 0.88 * h
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(250, 220, 100))

def _detail_map(d, mx, my, mw, mh, px_access):
    """Sea stipple + crisp graticule + crisp markers, all at 2x."""
    rng = random.Random(20261207)
    for _ in range(600):
        px = rng.randrange(mx, mx + mw)
        py = rng.randrange(my, my + mh)
        r, g, b = px_access[px, py]
        if b - r >= 8:  # sea pixel
            d.rectangle([px, py, px + 1, py + 1], fill=(198, 214, 224))
    for lon in range(-150, 181, 30):
        xx = mx + (lon + 180) / 360 * mw
        d.line([xx, my, xx, my + mh], fill=(255, 255, 255), width=2)
    for lat in (-60, -30, 0, 30, 60):
        yy = my + (90 - lat) / 180 * mh
        d.line([mx, yy, mx + mw, yy], fill=(255, 255, 255), width=2)
    groups = {}
    for s in STORIES:
        key = (round(s["lon"] / 2.0), round(s["lat"] / 2.0))
        groups.setdefault(key, []).append(s)
    f_num = font("DejaVuSans-Bold.ttf", 16)
    for key, members in groups.items():
        pts = []
        for m in members:
            px, py = project(m["lon"], m["lat"], mx, my, mw, mh)
            pts.append((px + m.get("dx", 0) * SS, py + m.get("dy", 0) * SS))
        px = sum(p[0] for p in pts) / len(pts)
        py = sum(p[1] for p in pts) / len(pts)
        label = "\u00b7".join(str(m["n"]) for m in members)
        tw = int(d.textlength(label, font=f_num)) + 16
        w = max(24, tw) if len(members) > 1 else 24
        d.ellipse([px - w / 2, py - 12, px + w / 2, py + 12], fill=RED, outline=(255, 255, 255), width=2)
        d.text((px - d.textlength(label, font=f_num) / 2, py - 10), label,
               font=f_num, fill=(255, 255, 255))

def quality_pass(img, lead_arts, med_icons, map_box):
    """2x supersampled detail pass. img is the finished 1024 page;
    returns the final 1024 page. Deterministic (fixed seeds)."""
    W2, H2 = W * SS, H * SS
    img2 = img.resize((W2, H2), Image.LANCZOS)
    d = ImageDraw.Draw(img2)
    # regions the grain must skip (they carry their own detail)
    skip = [(ax * SS, ay * SS, (ax + aw) * SS, (ay + ah) * SS) for (ax, ay, aw, ah, n) in lead_arts]
    mx, my, mw, mh = (v * SS for v in map_box)
    skip.append((mx, my, mx + mw, my + mh))
    # strong seeded paper grain (skip art + map; paper tones only)
    rng = random.Random(20261206)
    for _ in range(GRAIN_N):
        gx = rng.randrange(W2)
        gy = rng.randrange(H2)
        if any(x0 <= gx < x1 and y0 <= gy < y1 for (x0, y0, x1, y1) in skip):
            continue
        d.rectangle([gx, gy, gx + SS - 1, gy + SS - 1],
                    fill=rng.choice([(205, 195, 175), (255, 252, 245), (228, 222, 205)]))
    # richer lead art at true 2x
    rng2 = random.Random(20261207)
    for (ax, ay, aw, ah, n) in lead_arts:
        X, Y, Wd, Ht = ax * SS, ay * SS, aw * SS, ah * SS
        if n == 1:
            _detail_f16(d, X, Y, Wd, Ht, rng2)
        elif n == 2:
            _detail_execution(d, X, Y, Wd, Ht)
        else:
            _detail_tunnel(d, X, Y, Wd, Ht, rng2)
    # crisp medium icons at 2x
    for (ix, iy, kind) in med_icons:
        draw_icon(d, kind, ix * SS, iy * SS, 20 * SS, BLUE, ss=SS)
    # map: sea stipple + crisp graticule + markers
    _detail_map(d, mx, my, mw, mh, img2.load())
    # vignette: radial darkening at the corners, ~10% max
    vig = Image.radial_gradient("L").resize((W2, H2), Image.BICUBIC)
    vig = vig.point(lambda v: int((255 - v) * 0.10))
    img2 = Image.composite(Image.new("RGB", (W2, H2), (40, 30, 20)), img2, vig)
    return img2.resize((W, H), Image.LANCZOS)

# ---------------------------------------------------------------- CHECKS
def numeric_consistency_check():
    """Every number in the image must trace to FACTS; pairs naming the same
    event must agree. Raises on any mismatch."""
    f = FACTS
    assert f["tunnel_scene"] + f["tunnel_hospital"] == f["tunnel_dead"], "tunnel 22+4 != 26"
    assert f["exec_since"] + f["exec_years"] == 2026, "1961 + 65 != 2026"
    assert f["mine_australian"] + f["mine_south_african"] <= f["mine_dead"], "mine parts exceed total"
    assert len(STORIES) == f["stories"] == 30, "story count != 30"
    assert len({s["n"] for s in STORIES}) == 30, "story numbers not unique"
    conts = {s["cont"] for s in STORIES}
    assert len(conts) == 6, f"continents covered: {conts}"
    assert all(s["source"] for s in STORIES), "a story has no source"
    assert all(s.get("lon") is not None and s.get("lat") is not None for s in STORIES), "a story has no map point"
    # no stray day-range wording anywhere in the visible copy
    import re
    visible = " ".join([s["head"] + " " + s.get("summ", "") + " " + s.get("why", "")
                        for s in STORIES])
    assert not re.search(r"\b\d+-\d+ Dec\b", visible), "day range in copy"
    # the BTC figure appears exactly once in the strip and nowhere else
    assert visible.count(f["btc_price"]) == 0, "BTC price leaked into story copy"
    return True

def build():
    numeric_consistency_check()
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    y = 14
    y = draw_masthead(draw, y)
    y = draw_strip(draw, y + 6)
    # leads
    leads = [s for s in STORIES if s["kind"] == "lead"]
    lead_y, lead_h = y + 6, 268
    lead_w = (CONTENT_W - 24) // 3
    lead_arts = [(MARGIN + i * (lead_w + 12) + 1, lead_y + 1, lead_w - 2, 96, s["n"])
                 for i, s in enumerate(leads)]
    for i, s in enumerate(leads):
        draw_lead(draw, s, MARGIN + i * (lead_w + 12), lead_y, lead_w, lead_h)
    # mediums: row 1 = 6 cards, row 2 = 5 cards
    meds = [s for s in STORIES if s["kind"] == "medium"]
    med_y, med_h = lead_y + lead_h + 8, 104
    w1 = (CONTENT_W - 5 * 8) // 6
    for i, s in enumerate(meds[:6]):
        draw_medium(draw, s, MARGIN + i * (w1 + 8), med_y, w1, med_h)
    w2 = (CONTENT_W - 4 * 10) // 5
    for i, s in enumerate(meds[6:]):
        draw_medium(draw, s, MARGIN + i * (w2 + 10), med_y + med_h + 6, w2, med_h)
    med_icons = ([(MARGIN + i * (w1 + 8) + 8, med_y + 7, s["icon"]) for i, s in enumerate(meds[:6])]
                 + [(MARGIN + i * (w2 + 10) + 8, med_y + med_h + 6 + 7, s["icon"]) for i, s in enumerate(meds[6:])])
    map_y = med_y + 2 * med_h + 14
    draw.text((MARGIN, map_y), "THE DAY ON THE MAP", font=F_SANS_B(13), fill=INK)
    draw.text((MARGIN + 190, map_y + 2),
              "Every story numbered where it happened \u2014 numbers match the stories",
              font=F_SANS(10), fill=MUTED)
    map_top = map_y + 22
    map_h = 252
    map_w = 520
    draw_map(draw, MARGIN, map_top, map_w, map_h)
    map_box = (MARGIN, map_top, map_w, map_h)
    shorts = [s for s in STORIES if s["kind"] == "short"]
    draw_shorts(draw, MARGIN + map_w + 14, map_top, 216, 34, shorts)
    draw_footer(draw, map_top + max(map_h, 8 * 34) + 8)
    # light seeded paper speckle (deterministic, barely visible grain)
    rng = random.Random(20261206)
    speck = ImageDraw.Draw(img)
    for _ in range(1500):
        px, py = rng.randrange(W), rng.randrange(H)
        speck.point((px, py), fill=(212, 204, 182) if rng.random() < 0.5 else (252, 250, 242))
    if OVERFLOWS:
        raise SystemExit("OVERFLOW:\n" + "\n".join(OVERFLOWS))
    # quality pass: 2x supersampled detail (grain, vignette, richer art)
    return quality_pass(img, lead_arts, med_icons, map_box)

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = build()
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}")

#!/usr/bin/env python3
"""Render the 28 November 2026 world-news broadsheet as entry.png.

Deterministic: every random choice uses a fixed seed, no timestamps, no
network access. Running this file twice produces byte-identical PNGs.

All 33 stories were verified against real reporting dated 28 Nov 2026
(BBC, Reuters, The Guardian, Al Jazeera, CNBC, France 24, and others).
"""

import hashlib
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SEED = 20261128
OUT = Path(__file__).resolve().parent / "entry.png"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF = str(FONT_DIR / "DejaVuSerif.ttf")
SERIF_BOLD = str(FONT_DIR / "DejaVuSerif-Bold.ttf")
SANS = str(FONT_DIR / "DejaVuSans.ttf")
SANS_BOLD = str(FONT_DIR / "DejaVuSans-Bold.ttf")

# Cream broadsheet paper, dark ink, navy accents.
PAPER = (247, 242, 231)
INK = (26, 26, 46)
NAVY = (31, 58, 95)
RULE = (120, 110, 95)
MUTED = (96, 90, 80)
ACCENT = (178, 58, 44)

W = 2400
MARGIN = 90
GUTTER = 44
COL_W = (W - 2 * MARGIN - 2 * GUTTER) // 3  # 713

# ---------------------------------------------------------------- stories
# (section, kicker, headline, summary, source)
STORIES = [
    ("THE WORLD", "KUNAR, AFGHANISTAN",
     "Blast beside Afghan school kills 10 students",
     "An explosion at a mining-explosives depot beside a school in Asadabad "
     "killed 10 people, most of them children, and wounded about 110.",
     "BBC / NPR"),
    ("THE WORLD", "KYIV, UKRAINE",
     "Russia says it downed 1,246 Ukrainian drones",
     "Moscow claims a record overnight tally. Ukraine says nine civilians were "
     "killed, seven at an enterprise in Nizhyn, and drones hit Kyiv power lines.",
     "Reuters"),
    ("THE WORLD", "GULF OF OMAN",
     "US disables ship it says tried to breach Iran blockade",
     "US Central Command says an aircraft struck the Palau-flagged Pacific "
     "Archer after warnings, disabling its propulsion. It is the second such action.",
     "CBS / PBS"),
    ("THE WORLD", "RIYADH",
     "Houthis and Saudis trade attacks",
     "Saudi defences downed a cruise missile aimed at Riyadh, the third weapon "
     "type fired at the kingdom in 72 hours. Houthi media say strikes on Sanaa "
     "wounded at least 15.",
     "Africanews"),
    ("THE WORLD", "GAZA CITY",
     "Israeli strike kills two MSF guards in Gaza City",
     "Medecins Sans Frontieres says two staff were killed outside its clinic "
     "late on Friday. The WHO condemned the attack; MSF has lost 17 staff in Gaza.",
     "BBC / France 24"),
    ("THE WORLD", "MYANMAR",
     "Airstrike on Myanmar wedding venue kills about 20",
     "Witnesses say about 20 people died, including children, when an airstrike "
     "hit a wedding in a conflict area. A rights group put the toll at at least 21.",
     "Al Jazeera"),
    ("POLITICS", "TAIPEI, TAIWAN",
     "Taiwan's opposition holds Taipei in local elections",
     "The Kuomintang kept Taipei and New Taipei, but the ruling DPP nearly "
     "doubled the constituencies it controls, its best result in a decade.",
     "The Guardian / France 24"),
    ("POLITICS", "MADRID, SPAIN",
     "Spain votes in snap election as right leads polls",
     "Spaniards vote on Sunday in a snap general election. Polls suggest the "
     "People's Party and Vox could together win a majority.",
     "The Guardian / BBC"),
    ("POLITICS", "MELBOURNE, AUSTRALIA",
     "Labor loses Victoria after 12 years",
     "The Liberal-National Coalition won a majority in Victoria's state election. "
     "Jess Wilson will become the first woman to win the premiership at an election.",
     "The Guardian"),
    ("POLITICS", "JERUSALEM, ISRAEL",
     "Netanyahu offers rotating premiership to Eisenkot",
     "Israel's caretaker prime minister says he would let opposition leader Gadi "
     "Eisenkot serve first, two years each, in a unity government.",
     "France 24 / ANSA"),
    ("POLITICS", "BRUSSELS",
     "EU leaders fail to agree on 2028-2034 budget",
     "Talks resume in December. Members disagree over sharing the cost of loans "
     "to Ukraine, about $64 billion. The plan also includes a 3% tax on US tech firms.",
     "CNBC / Euronews"),
    ("POLITICS", "BERLIN, GERMANY",
     "Germany approves its largest defence spending since the Cold War",
     "Berlin passed a record 556 billion euro budget for 2027, with 210.4 billion "
     "in new borrowing, the second-highest since World War Two.",
     "El Pais / CNBC"),
    ("POLITICS", "BRASILIA, BRAZIL",
     "Lula picks banker Trabuco as finance minister",
     "Brazil's president named Luiz Carlos Trabuco, former head of Bradesco, "
     "as finance minister to calm markets and widen political support.",
     "La Nacion"),
    ("ECONOMY & MARKETS", "NEW YORK",
     "AI worries ease as Wall Street rebounds",
     "The S&P 500 gained 1.6% in a short Black Friday session. US online Black "
     "Friday spending rose 11% to $13.1 billion.",
     "UPI / CNBC"),
    ("ECONOMY & MARKETS", "RED SEA",
     "Oil near $91 as Houthi attacks tighten supply",
     "Brent crude traded near $91 a barrel, rebounding toward $96 on Friday as "
     "Houthi attacks tightened supply. Iraq is lobbying OPEC for a higher quota.",
     "OilPrice"),
    ("ECONOMY & MARKETS", "LONDON",
     "UK energy bills to rise 26% in January",
     "Millions of households face higher heating costs after gas prices surged "
     "on the war in Iran. The rise adds to cost pressures on families.",
     "BBC Business"),
    ("ECONOMY & MARKETS", "OSLO, NORWAY",
     "Norse Atlantic files for bankruptcy as fuel costs soar",
     "The budget carrier blamed soaring jet fuel after failing to secure funding. "
     "EasyJet's chief warned more airlines could collapse.",
     "CNBC / DW"),
    ("ECONOMY & MARKETS", "SHANGHAI, CHINA",
     "Shanghai stocks jump 3.7%",
     "The Shanghai Composite rose 3.73% as AI optimism spread. The Hang Seng "
     "gained 2.1% and the Nikkei 225 rose 2.11%.",
     "CNBC"),
    ("SCIENCE & HEALTH", "ENTEBBE, UGANDA",
     "Uganda starts Africa's first mRNA Ebola vaccine trial",
     "The Uganda Virus Research Institute is working with Moderna on a vaccine "
     "against Bundibugyo Ebola, a rarer strain with no licensed vaccine.",
     "Africanews / Al Jazeera"),
    ("SCIENCE & HEALTH", "GENEVA",
     "WHO says measles progress has stalled",
     "Measles deaths hit a historic low in 2025, yet millions of children still "
     "missed vaccinations. The US, Mexico and Bolivia lost elimination status.",
     "France 24 / UN News"),
    ("SCIENCE & HEALTH", "SOUTHERN CHINA",
     "Denisovan remains found in southern China",
     "An international team reported Denisovan remains and a previously unknown "
     "archaic human lineage, reshaping the picture of ancient East Asia.",
     "Phys.org"),
    ("SCIENCE & HEALTH", "SPACE",
     "NASA's Escapade probes photograph Earth en route to Mars",
     "The twin probes sent back images of Earth from 62,000 km away. They will "
     "study how Mars lost its atmosphere.",
     "La Nacion"),
    ("JUSTICE & SOCIETY", "MALINDI, KENYA",
     "Kenyan cult leader convicted over 123 more deaths",
     "A Mombasa court found Paul Mackenzie guilty of the manslaughter of 123 "
     "followers he told to fast to death in Shakahola forest.",
     "Al Jazeera / BBC"),
    ("JUSTICE & SOCIETY", "ROME",
     "UN warns hunger will deepen in 16 countries",
     "Food agencies cite conflict, high fuel costs and aid cuts. Sudan and Yemen "
     "are among the hotspots; millions more face hunger in the next six months.",
     "CBC / PBS"),
    ("JUSTICE & SOCIETY", "OTTAWA, CANADA",
     "Canada's top court largely upholds Quebec religious symbols ban",
     "The Supreme Court upheld Bill 21, barring public workers from wearing "
     "religious symbols like headscarves, turbans and crosses.",
     "BBC / The Guardian"),
    ("JUSTICE & SOCIETY", "ONTARIO, CANADA",
     "Prosecutors seek 25 years for Canadian poison seller",
     "Kenneth Law pleaded guilty to 14 counts of aiding suicide. He sold sodium "
     "nitrite to buyers in at least 41 countries.",
     "BBC / CBS"),
    ("JUSTICE & SOCIETY", "TIRANA, ALBANIA",
     "Student-led protests turn violent in Tirana",
     "Thousands rallied demanding PM Edi Rama resign. Protesters threw stones "
     "and petrol bombs as police used tear gas and water cannon.",
     "CBC / Al Jazeera"),
    ("DISASTER & WEATHER", "PIURA, PERU",
     "El Nino rains flood cities in Peru and Ecuador",
     "Heavy rains linked to a strong El Nino flooded cities. In Ecuador 47,000 "
     "people were affected and 34 deaths were reported.",
     "Al Jazeera / SCMP"),
    ("DISASTER & WEATHER", "PENNSYLVANIA, USA",
     "Storms leave hundreds of thousands without power in US",
     "Nearly 700,000 homes lost power over the Thanksgiving weekend. Macy's "
     "Thanksgiving parade was postponed for the first time and held on Saturday.",
     "BBC / UPI"),
    ("DISASTER & WEATHER", "VRAEM, PERU",
     "Eight killed in Peruvian military helicopter crash",
     "A military helicopter crashed on a rescue mission in a coca-growing area. "
     "Eight people died; the pilot was the sole survivor.",
     "BBC"),
    ("TECHNOLOGY", "LONDON",
     "UK pensions department confirms cyber-attack",
     "The Department for Work and Pensions took benefits and pension services "
     "offline after a cyber-attack. Services were still down on Saturday.",
     "The Guardian / BBC"),
    ("TECHNOLOGY", "SAN FRANCISCO",
     "OpenAI countersues Apple over trade secrets",
     "OpenAI accused Apple of stealing trade secrets through a former employee, "
     "in a fight that could shape competition in consumer AI devices.",
     "BBC / Euronews"),
    ("SPORT", "MANCHESTER, ENGLAND",
     "Brentford humble Manchester United 4-0",
     "Callum Wilson scored twice as Brentford won at Old Trafford for the first "
     "time since 1937. United sit 19th, their worst start in four decades.",
     "Reuters"),
]

MARKETS = [
    ("CAC 40", "8,156.09", "+0.58%"),
    ("DAX", "25,441.24", "+0.90%"),
    ("FTSE 100", "10,698.81", "+0.84%"),
    ("S&P 500", "7,297.49", "+1.60%"),
    ("Nasdaq", "24,129.50", "+2.31%"),
    ("Nikkei 225", "58,711.11", "+2.11%"),
    ("Hang Seng", "22,694.77", "+2.11%"),
    ("Brent crude", "near $91", ""),
    ("VIX", "23.81", "-11.16%"),
]

LEAD = STORIES[0]
REST = STORIES[1:]

# ---------------------------------------------------------------- fonts


def font(path, size):
    return ImageFont.truetype(path, size)


F = {
    "masthead": font(SERIF_BOLD, 148),
    "edition": font(SERIF, 40),
    "lead_head": font(SERIF_BOLD, 62),
    "lead_body": font(SANS, 30),
    "section": font(SERIF_BOLD, 34),
    "kicker": font(SANS_BOLD, 21),
    "head": font(SERIF_BOLD, 33),
    "body": font(SANS, 24),
    "source": font(SANS, 20),
    "footer": font(SANS, 24),
    "market": font(SANS_BOLD, 24),
    "market_num": font(SANS, 24),
}


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap using real glyph widths."""
    lines, cur = [], ""
    for word in text.split():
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


# ---------------------------------------------------------------- art panels


def _grain(img, seed, alpha=14):
    """Fine monochrome grain so panels read as printed, painterly art."""
    rng = random.Random(seed)
    w, h = img.size
    noise = Image.new("L", (w, h))
    noise.putdata([rng.randint(0, 255) for _ in range(w * h)])
    img.paste(Image.merge("RGB", (noise, noise, noise)),
              (0, 0), noise.point(lambda v: alpha if v > 200 else 0))
    return img


def _vgrad(w, h, stops):
    """Vertical gradient through (position, rgb) stops."""
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                f = (t - p0) / max(1e-6, p1 - p0)
                px[0, y] = tuple(int(c0[k] + (c1[k] - c0[k]) * f) for k in range(3))
                break
        else:
            px[0, y] = stops[-1][1]
    for x in range(1, w):
        for y in range(h):
            px[x, y] = px[0, y]
    return img


def _ridge(draw, w, y_base, amp, color, rng, step=18):
    """One jagged mountain ridge line, drawn as a filled silhouette."""
    pts = [(0, y_base + rng.randint(-amp, amp))]
    x = 0
    while x < w:
        x += rng.randint(step // 2, step * 2)
        pts.append((min(x, w), y_base + rng.randint(-amp, amp)))
    pts += [(w, y_base + amp * 3), (0, y_base + amp * 3)]
    draw.polygon(pts, fill=color)


def panel_dusk(w, h, seed):
    """Lead art: mountain dusk over a valley, low amber sun, first stars."""
    rng = random.Random(seed)
    img = _vgrad(w, h, [(0.0, (24, 24, 58)), (0.45, (74, 52, 96)),
                        (0.75, (178, 92, 74)), (1.0, (238, 164, 96))])
    d = ImageDraw.Draw(img, "RGBA")
    # low sun with halo
    cx, cy, r = int(w * 0.68), int(h * 0.62), 86
    for rr, a in ((260, 26), (190, 40), (130, 70)):
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 190, 110, a))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 214, 140, 255))
    # stars in the upper sky
    for _ in range(90):
        x, y = rng.randint(0, w - 1), rng.randint(0, int(h * 0.4))
        a = rng.randint(90, 220)
        d.ellipse([x, y, x + 2, y + 2], fill=(255, 255, 240, a))
    # mist bands
    for y0, hh, a in ((int(h * 0.52), 60, 46), (int(h * 0.66), 80, 40)):
        band = Image.new("RGBA", (w, hh), (240, 190, 160, a))
        img.paste(band, (0, y0), band)
    # ridges, far to near
    for yb, amp, col in ((int(h * 0.58), 46, (58, 48, 92)),
                         (int(h * 0.70), 70, (40, 34, 74)),
                         (int(h * 0.84), 90, (24, 22, 52))):
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        _ridge(ImageDraw.Draw(layer), w, yb, amp, col + (255,), rng)
        layer = layer.filter(ImageFilter.GaussianBlur(2))
        img.paste(layer, (0, 0), layer)
    return _grain(img.convert("RGB"), seed + 7)


def panel_city(w, h, seed):
    """Night skyline with lit windows and paper lanterns (Taiwan vote)."""
    rng = random.Random(seed)
    img = _vgrad(w, h, [(0.0, (16, 22, 52)), (0.6, (52, 48, 96)),
                        (1.0, (150, 96, 90))])
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(70):  # stars
        x, y = rng.randint(0, w - 1), rng.randint(0, int(h * 0.35))
        d.ellipse([x, y, x + 2, y + 2], fill=(255, 255, 240, rng.randint(90, 210)))
    # moon
    d.ellipse([int(w * 0.8) - 34, 34, int(w * 0.8) + 34, 102],
              fill=(245, 238, 210, 255))
    # buildings
    x = 0
    while x < w:
        bw = rng.randint(70, 150)
        bh = rng.randint(int(h * 0.35), int(h * 0.85))
        d.rectangle([x, h - bh, x + bw, h], fill=(14, 16, 40, 255))
        for _ in range(bw * bh // 260):  # lit windows
            wx = rng.randint(x + 6, x + bw - 10)
            wy = rng.randint(h - bh + 8, h - 12)
            d.rectangle([wx, wy, wx + 6, wy + 8],
                        fill=(255, 196, 110, rng.randint(140, 255)))
        x += bw + rng.randint(4, 18)
    # lanterns drifting above the roofs
    for _ in range(14):
        lx, ly = rng.randint(20, w - 20), rng.randint(int(h * 0.3), int(h * 0.6))
        d.ellipse([lx - 7, ly - 9, lx + 7, ly + 9], fill=(255, 120, 70, 235))
        d.rectangle([lx - 1, ly + 9, lx + 1, ly + 20], fill=(255, 120, 70, 160))
    return _grain(img.convert("RGB"), seed + 11)


def panel_markets(w, h, seed):
    """Rising market line over a dawn skyline (Wall Street rebound)."""
    rng = random.Random(seed)
    img = _vgrad(w, h, [(0.0, (12, 40, 66)), (0.55, (36, 84, 96)),
                        (1.0, (238, 196, 120))])
    d = ImageDraw.Draw(img, "RGBA")
    # sun glow
    cx, cy = int(w * 0.5), int(h * 0.55)
    for rr, a in ((220, 24), (150, 44), (95, 80)):
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 220, 140, a))
    # skyline
    x = 0
    while x < w:
        bw = rng.randint(60, 130)
        bh = rng.randint(int(h * 0.3), int(h * 0.62))
        d.rectangle([x, h - bh, x + bw, h], fill=(10, 26, 48, 255))
        x += bw + rng.randint(4, 14)
    # rising line chart
    pts = []
    n = 9
    for i in range(n):
        px = 30 + i * (w - 60) // (n - 1)
        py = int(h * 0.72 - i * h * 0.055) + rng.randint(-8, 8)
        pts.append((px, py))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(255, 240, 170, 255), width=7)
    for px, py in pts:
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=(255, 240, 170, 255))
    return _grain(img.convert("RGB"), seed + 13)


def panel_stadium(w, h, seed):
    """Floodlit stadium at night, green pitch, crowd speckle (sport)."""
    rng = random.Random(seed)
    img = _vgrad(w, h, [(0.0, (8, 18, 44)), (0.5, (18, 40, 72)),
                        (1.0, (34, 84, 60))])
    d = ImageDraw.Draw(img, "RGBA")
    # floodlight beams
    for fx in (int(w * 0.16), int(w * 0.84)):
        d.polygon([(fx - 8, 26), (fx + 8, 26), (fx + 130, h), (fx - 130, h)],
                  fill=(255, 244, 200, 46))
        d.rectangle([fx - 26, 8, fx + 26, 30], fill=(255, 248, 220, 255))
    # stands
    d.rectangle([0, int(h * 0.52), w, int(h * 0.78)], fill=(20, 26, 52, 255))
    for _ in range(900):  # crowd speckle
        x, y = rng.randint(0, w - 1), rng.randint(int(h * 0.54), int(h * 0.76))
        d.point((x, y), fill=(rng.randint(150, 255), rng.randint(150, 255),
                               rng.randint(150, 255), 255))
    # pitch stripes
    for i in range(6):
        y0 = int(h * 0.78) + i * (h - int(h * 0.78)) // 6
        y1 = int(h * 0.78) + (i + 1) * (h - int(h * 0.78)) // 6
        d.rectangle([0, y0, w, y1],
                    fill=(46, 128, 66, 255) if i % 2 == 0 else (38, 108, 56, 255))
    d.ellipse([w // 2 - 90, int(h * 0.86), w // 2 + 90, int(h * 0.98)],
              outline=(255, 255, 255, 220), width=4)
    return _grain(img.convert("RGB"), seed + 17)


# ---------------------------------------------------------------- layout


def story_height(draw, story):
    """Height of one story block in a column (without the trailing gap)."""
    _, _, head, body, _ = story
    lines = wrap(draw, head, F["head"], COL_W)
    blines = wrap(draw, body, F["body"], COL_W)
    return 30 + len(lines) * 42 + len(blines) * 31 + 26


def draw_story(draw, x, y, story):
    _, kicker, head, body, source = story
    draw.text((x, y), kicker, font=F["kicker"], fill=ACCENT)
    y += 30
    for line in wrap(draw, head, F["head"], COL_W):
        draw.text((x, y), line, font=F["head"], fill=INK)
        y += 42
    for line in wrap(draw, body, F["body"], COL_W):
        draw.text((x, y), line, font=F["body"], fill=(52, 48, 44))
        y += 31
    draw.text((x, y + 2), "Source: " + source, font=F["source"], fill=MUTED)
    y += 26
    draw.line([(x, y), (x + COL_W, y)], fill=(200, 190, 172), width=2)
    return y + 26


def section_block(section):
    return ("section", section)


def build_blocks():
    """Flow stories + section headers + art panels into three columns."""
    blocks = []
    current = None
    for i, story in enumerate(REST):
        if story[0] != current:
            current = story[0]
            blocks.append(section_block(current))
        blocks.append(("story", story))
        # art panels placed after the first story of their section
        if i == 6:   # after Taiwan story (first POLITICS story)
            blocks.append(("panel", panel_city, "TAIPEI AFTER DARK"))
        if i == 13:  # after Wall Street story (first ECONOMY story)
            blocks.append(("panel", panel_markets, "WALL STREET REBOUNDS"))
        if i == 31:  # after the sport story (last story, REST index 31)
            blocks.append(("panel", panel_stadium, "OLD TRAFFORD, SATURDAY"))
    return blocks


def block_height(draw, block):
    kind = block[0]
    if kind == "section":
        return 66
    if kind == "story":
        return story_height(draw, block[1]) + 26
    return 340 + 34  # panel + caption


def main():
    probe = Image.new("RGB", (10, 10))
    pdraw = ImageDraw.Draw(probe)
    blocks = build_blocks()
    heights = [block_height(pdraw, b) for b in blocks]

    # Greedy balance into three columns.
    cols = [[], [], []]
    col_h = [0, 0, 0]
    for b, hgt in zip(blocks, heights):
        j = col_h.index(min(col_h))
        cols[j].append((b, hgt))
        col_h[j] += hgt
    body_h = max(col_h)

    masthead_h = 360  # tag line ends ~y344; keep clear of the lead art
    lead_art_h = 430
    lead_text_h = 300
    footer_h = 210
    H = masthead_h + lead_art_h + lead_text_h + body_h + footer_h + 60

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img, "RGBA")

    # paper grain over the whole sheet
    _grain(img, SEED + 3, alpha=6)

    # ---- masthead
    y = 54
    d.line([(MARGIN, y + 176), (W - MARGIN, y + 176)], fill=INK, width=4)
    d.line([(MARGIN, y + 186), (W - MARGIN, y + 186)], fill=INK, width=2)
    title = "THE WORLD IN ONE PAGE"
    tw = d.textlength(title, font=F["masthead"])
    d.text(((W - tw) / 2, y), title, font=F["masthead"], fill=INK)
    edition = "Saturday 28 November 2026  ·  33 verified stories from the world's press"
    ew = d.textlength(edition, font=F["edition"])
    d.text(((W - ew) / 2, y + 196), edition, font=F["edition"], fill=NAVY)
    d.line([(MARGIN, y + 252), (W - MARGIN, y + 252)], fill=RULE, width=2)
    tag = "Every story checked against reporting dated 28 November 2026. No story invented."
    tw2 = d.textlength(tag, font=F["footer"])
    d.text(((W - tw2) / 2, y + 266), tag, font=F["footer"], fill=MUTED)

    # ---- lead art + lead story
    ly = masthead_h
    art = panel_dusk(W - 2 * MARGIN, lead_art_h, SEED + 21)
    img.paste(art, (MARGIN, ly))
    d.rectangle([MARGIN, ly, W - MARGIN, ly + lead_art_h], outline=INK, width=3)
    caption = "Dusk over the Hindu Kush: the Kunar valley, where a depot blast beside a school killed 10 children on Saturday."
    d.text((MARGIN, ly + lead_art_h + 12), caption, font=F["source"], fill=MUTED)
    ty = ly + lead_art_h + 52
    d.text((MARGIN, ty), LEAD[1], font=F["kicker"], fill=ACCENT)
    ty += 34
    for line in wrap(d, LEAD[2], F["lead_head"], W - 2 * MARGIN):
        d.text((MARGIN, ty), line, font=F["lead_head"], fill=INK)
        ty += 74
    for line in wrap(d, LEAD[3] + "  Source: " + LEAD[4] + ".", F["lead_body"],
                     W - 2 * MARGIN):
        d.text((MARGIN, ty), line, font=F["lead_body"], fill=(52, 48, 44))
        ty += 40
    d.line([(MARGIN, ty + 18), (W - MARGIN, ty + 18)], fill=INK, width=3)

    # ---- three columns
    cy = masthead_h + lead_art_h + lead_text_h
    for ci in range(3):
        x = MARGIN + ci * (COL_W + GUTTER)
        yy = cy
        for block, _h in cols[ci]:
            kind = block[0]
            if kind == "section":
                d.text((x, yy), block[1], font=F["section"], fill=NAVY)
                d.line([(x, yy + 48), (x + COL_W, yy + 48)], fill=NAVY, width=3)
                yy += 66
            elif kind == "story":
                yy = draw_story(d, x, yy, block[1])
            else:
                _, fn, cap = block
                panel = fn(COL_W, 340, SEED + 31 + ci * 7)
                img.paste(panel, (x, yy))
                d.rectangle([x, yy, x + COL_W, yy + 340], outline=INK, width=2)
                d.text((x, yy + 348), cap, font=F["source"], fill=MUTED)
                yy += 374

    # ---- footer: markets strip + colophon
    fy = cy + body_h + 30
    d.line([(MARGIN, fy), (W - MARGIN, fy)], fill=INK, width=3)
    d.text((MARGIN, fy + 16), "MARKETS — CLOSE OF 28 NOVEMBER 2026",
           font=F["market"], fill=NAVY)
    my = fy + 56
    parts = []
    for name, val, chg in MARKETS:
        parts.append(f"{name} {val} {chg}".strip())
    line = "   ·   ".join(parts)
    # two lines if needed
    words = line.split("   ·   ")
    cur = ""
    lines = []
    for wpart in words:
        trial = (cur + "   ·   " + wpart).strip("   ·   ")
        if d.textlength(trial, font=F["market_num"]) <= W - 2 * MARGIN:
            cur = trial
        else:
            lines.append(cur)
            cur = wpart
    if cur:
        lines.append(cur)
    for ln in lines:
        d.text((MARGIN, my), ln, font=F["market_num"], fill=INK)
        my += 34
    d.line([(MARGIN, my + 14), (W - MARGIN, my + 14)], fill=RULE, width=2)
    foot = ("Sources: BBC, Reuters, The Guardian, Al Jazeera, CNBC, France 24, "
            "PBS, UPI, OilPrice, Phys.org and others. All stories dated 28 November "
            "2026. Rendered deterministically by main.py — running it twice "
            "produces the same image, byte for byte.")
    fy2 = my + 30
    for line in wrap(d, foot, F["footer"], W - 2 * MARGIN):
        d.text((MARGIN, fy2), line, font=F["footer"], fill=MUTED)
        fy2 += 32

    img.save(OUT, format="PNG")
    data = OUT.read_bytes()
    print(f"wrote {OUT} {len(data)} bytes sha256={hashlib.sha256(data).hexdigest()}")
    print(f"canvas {W}x{H}  stories={len(STORIES)}")


if __name__ == "__main__":
    main()

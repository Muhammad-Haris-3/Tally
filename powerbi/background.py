"""Draw the page background (sidebar, icon tiles, card frames, titles) for the Power BI dashboard.
Visuals sit on top with transparent backgrounds. Run: python powerbi/background.py
Layout is in 1280x720 canvas units; drawn at 2x, saved at exactly 1280x720
(Power BI shows a background image at its pixel size).
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
BG, SIDE, CARD, LINE = "#F3F6F4", "#0E3B2E", "#FFFFFF", "#E1E7E3"
TEXT, MUTED, ACCENT = "#13261F", "#6B7C74", "#11804F"
FONT, BOLD, EMOJI = "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/seguiemj.ttf"
f = lambda path, size: ImageFont.truetype(path, size * S)

KPI_X = [216, 428, 640, 852, 1064]            # 5 cards, 200 wide, y 80-168
TILES = {"A": (216, 180, 628, 264), "B": (856, 180, 408, 264),
         "C": (216, 456, 388, 248), "D": (616, 456, 648, 248)}
KPIS = [("📅", "#11804F", "Months Scored"), ("📋", "#E8833A", "Ministry Avg Miss"),
        ("📏", "#3B82F6", "Simple Rule Avg Miss"), ("🎯", "#8B5CF6", "Inside Ministry Range"),
        ("🔥", "#E5484D", "Peak Inflation")]
TITLES = {"A": "Actual Inflation vs Forecasts · Jul 2020 – Aug 2026",
          "B": "Did Inflation Land in the Ministry's Range?",
          "C": "Average Miss (points) by Inflation Level",
          "D": "Ministry Forecast minus Actual · below zero = under-forecast"}


def box(d, x, y, w, h, fill=CARD, r=12, outline=LINE):
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], r * S, fill=fill, outline=outline, width=S)


def tint(color, base=(255, 255, 255), k=0.16):
    c = Image.new("RGB", (1, 1), color).getpixel((0, 0))
    return "#%02x%02x%02x" % tuple(int(a * k + b * (1 - k)) for a, b in zip(c, base))


im = Image.new("RGB", (1280 * S, 720 * S), BG)
glow = Image.new("RGB", im.size, BG)
ImageDraw.Draw(glow).ellipse([820 * S, -280 * S, 1420 * S, 240 * S], fill="#CFE9DC")
im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120 * S)), 0.9)
d = ImageDraw.Draw(im)

# Sidebar: brand, nav, verdict card, footer.
d.rectangle([0, 0, 196 * S, 720 * S], fill=SIDE)
box(d, 20, 22, 36, 36, fill=ACCENT, r=10, outline=None)
d.text((38 * S, 40 * S), "📊", font=f(EMOJI, 17), embedded_color=True, anchor="mm")
d.text((66 * S, 24 * S), "Tally", font=f(BOLD, 17), fill="#FFFFFF")
d.text((66 * S, 45 * S), "Pakistan CPI scorecard", font=f(FONT, 10), fill="#9FC7B6")
d.text((20 * S, 96 * S), "DASHBOARD", font=f(BOLD, 9), fill="#9FC7B6")
box(d, 12, 116, 172, 36, fill="#165442", r=10, outline=None)
d.rectangle([12 * S, 124 * S, 15 * S, 144 * S], fill="#4ADE80")
d.text((36 * S, 134 * S), "🎯", font=f(EMOJI, 13), embedded_color=True, anchor="mm")
d.text((54 * S, 134 * S), "Forecast Scorecard", font=f(BOLD, 12), fill="#FFFFFF", anchor="lm")
box(d, 12, 520, 172, 184, fill="#134A3A", r=12, outline="#1F6450")
d.text((24 * S, 534 * S), "THE VERDICT", font=f(BOLD, 9), fill="#4ADE80")
d.text((24 * S, 552 * S), "The Finance Ministry's\nmonthly forecast is no\nbetter than a simple rule\nanyone could compute\nfrom last year's prices.",
       font=f(FONT, 10), fill="#FFFFFF", spacing=4 * S)
d.text((24 * S, 648 * S), "Pre-registered test, 57 months\nData: PBS CPI releases,\nMinistry Economic Outlooks\nBuilt by Muhammad Haris",
       font=f(FONT, 9), fill="#9FC7B6", spacing=3 * S)

# Header.
d.text((216 * S, 18 * S), "Who Forecasts Pakistan's Inflation Best?", font=f(BOLD, 20), fill=TEXT)
d.text((216 * S, 46 * S), "Finance Ministry monthly CPI forecast vs a simple seasonal rule · YoY headline CPI",
       font=f(FONT, 11), fill=MUTED)
box(d, 1064, 18, 200, 44)                             # slicer slot

# KPI cards: tinted icon tile + label; the value is a Power BI card at (x+64, y+34).
for x, (icon, color, label) in zip(KPI_X, KPIS):
    box(d, x, 80, 200, 88)
    box(d, x + 14, 104, 40, 40, fill=tint(color), r=10, outline=color)
    d.rounded_rectangle([(x + 14) * S, 164 * S, (x + 186) * S, 166 * S], S, fill=color)
    d.text(((x + 34) * S, 124 * S), icon, font=f(EMOJI, 18), embedded_color=True, anchor="mm")
    d.text(((x + 66) * S, 94 * S), label, font=f(FONT, 11), fill=MUTED)

# Chart tiles with baked titles; the visual goes at (x+8, y+36, w-16, h-44).
for key, (x, y, w, h) in TILES.items():
    box(d, x, y, w, h)
    d.text(((x + 16) * S, (y + 12) * S), TITLES[key], font=f(BOLD, 13), fill=TEXT)

im.save("powerbi/bg_scorecard@2x.png", dpi=(192, 192))  # sharp: use in an Image visual (Fit), not as canvas background
im.resize((1280, 720), Image.LANCZOS).save("powerbi/bg_scorecard.png", dpi=(96, 96))
print("ok")

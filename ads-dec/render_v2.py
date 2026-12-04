"""December Adv+ statics, style v2: full-bleed photo, logo on top, product name at the bottom.

Usage: python3 render_v2.py <fonts_dir> <out_dir> [slug ...]
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
FONTS, OUT = sys.argv[1], sys.argv[2]
WHITE = (255, 255, 255)
SOFT = (225, 220, 212)
BRASS = (205, 168, 110)

# slug, photo, category, product name, crop centering
ADS = [
    ("sofa-pebble", "s-pebble2.jpg", "SOFAS", "Pebble Cloud Sofa", (0.5, 1.0)),
]


def f(name, size, w=None):
    ft = ImageFont.truetype(os.path.join(FONTS, name), size)
    if w:
        ft.set_variation_by_axes([w])
    return ft


def spaced(d, xy, text, font, fill, track, anchor="l"):
    widths = [d.textlength(c, font=font) for c in text]
    total = sum(widths) + track * (len(text) - 1)
    x, y = xy
    if anchor == "c":
        x -= total / 2
    elif anchor == "r":
        x -= total
    for c, w in zip(text, widths):
        d.text((x, y), c, font=font, fill=fill)
        x += w + track
    return total


def gradient(size, top_a, bot_a, start, end):
    """Vertical alpha ramp: black with alpha top_a above start, bot_a below end."""
    W, H = size
    g = Image.new("L", (1, H))
    for y in range(H):
        t = 0 if y < start else 1 if y > end else (y - start) / (end - start)
        g.putpixel((0, y), int(top_a + (bot_a - top_a) * t))
    return g.resize(size)


def render(slug, photo, cat, name, centering, W=1080, H=1350):
    src = Image.open(os.path.join(SRC, photo)).convert("RGB")
    im = ImageOps.fit(src, (W, H), Image.LANCZOS, centering=centering)
    black = Image.new("RGB", (W, H), (0, 0, 0))
    # darken top for the logo and bottom for the name
    im.paste(black, (0, 0), gradient((W, H), 150, 0, 0, 300))
    im.paste(black, (0, 0), gradient((W, H), 0, 235, H - 560, H - 200))
    d = ImageDraw.Draw(im)
    # logo
    logo = Image.open(os.path.join(SRC, "logo-white.png")).convert("RGBA")
    bb = logo.getbbox()
    logo = logo.crop(bb)
    lw = 300
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, ((W - lw) // 2, 54), logo)
    # bottom block
    m = 72
    spaced(d, (m, H - 300), cat, f("Manrope.ttf", 24, 700), BRASS, 7)
    d.text((m, H - 196), name, font=f("Cormorant.ttf", 92, 600), fill=WHITE, anchor="ls")
    d.line((m, H - 160, m + 90, H - 160), fill=BRASS, width=3)
    d.text((m, H - 100), "Built to order  ·  Delivered across Pakistan", font=f("Manrope.ttf", 26, 500), fill=SOFT, anchor="ls")
    # button
    bf = f("Manrope.ttf", 26, 700)
    label = "SHOP NOW"
    tw = spaced(ImageDraw.Draw(Image.new("L", (1, 1))), (0, 0), label, bf, 0, 3)
    bw, bh = int(tw + 64), 64
    bx, by = W - m - bw, H - 100 - bh + 14
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=32, fill=WHITE)
    spaced(d, (bx + 32, by + 16), label, bf, (20, 18, 16), 3)
    out = os.path.join(OUT, f"{slug}_4x5.jpg")
    im.save(out, quality=94)
    return out


os.makedirs(OUT, exist_ok=True)
only = sys.argv[3:]
for a in ADS:
    if not only or a[0] in only:
        print(render(*a))

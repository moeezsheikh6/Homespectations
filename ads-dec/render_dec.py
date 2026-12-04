"""December Adv+ statics: premium editorial layout, one product, no prices, no sale.

Usage: python3 render_dec.py <fonts_dir> <out_dir> [slug ...]
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRCS = [os.path.join(HERE, "src"), os.path.join(HERE, "..", "ads-1111", "src")]
FONTS, OUT = sys.argv[1], sys.argv[2]

IVORY = (244, 239, 231)
PANEL = (252, 250, 246)
INK = (28, 26, 23)
MUTED = (110, 104, 96)
BRASS = (166, 124, 62)

# slug, photo, category, headline, mode ("cutout" = white-bg product shot, "room" = fill crop), centering
ADS = [
    ("sofa-chester", "r-chester71.jpg", "SOFAS", "A classic that\nnever dates.", "cutout:170", (0.5, 0.5)),
]


def src_path(name):
    for d in SRCS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


def f(name, size, w=None):
    ft = ImageFont.truetype(os.path.join(FONTS, name), size)
    if w:
        ft.set_variation_by_axes([w])
    return ft


def spaced(d, xy, text, font, fill, track, anchor="l"):
    widths = [d.textlength(c, font=font) for c in text]
    total = sum(widths) + track * (len(text) - 1)
    x, y = xy
    if anchor == "r":
        x -= total
    for c, w in zip(text, widths):
        d.text((x, y), c, font=font, fill=fill)
        x += w + track
    return total


def cutout_panel(src, size, thr=238):
    """Product on a soft warm panel with a contact shadow."""
    W, H = size
    panel = Image.new("RGB", size, PANEL)
    g = src.convert("L")
    mask = g.point(lambda v: 255 if v < thr else 0).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    bb = mask.getbbox()
    prod, m = src.crop(bb), mask.crop(bb)
    scale = min(W * 0.9 / prod.width, H * 0.72 / prod.height)
    nw, nh = int(prod.width * scale), int(prod.height * scale)
    prod, m = prod.resize((nw, nh), Image.LANCZOS), m.resize((nw, nh), Image.LANCZOS)
    x, y = (W - nw) // 2, int(H * 0.56 - nh / 2)
    # shadow
    sh = Image.new("L", size, 0)
    ImageDraw.Draw(sh).ellipse((x + nw * 0.06, y + nh - 14, x + nw * 0.94, y + nh + 12), fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    panel.paste(Image.new("RGB", size, (150, 140, 128)), (0, 0), sh)
    panel.paste(prod, (x, y), m)
    return panel


def render(slug, photo, cat, head, mode, centering, W=1080, H=1350):
    im = Image.new("RGB", (W, H), IVORY)
    d = ImageDraw.Draw(im)
    m = 64
    spaced(d, (m, 46), "HOMESPECTATIONS", f("Manrope.ttf", 22, 700), INK, 6)
    py, ph = 104, 790
    src = Image.open(src_path(photo)).convert("RGB")
    if mode.startswith("cutout"):
        thr = int(mode.split(":")[1]) if ":" in mode else 238
        pic = cutout_panel(src, (W - 2 * m, ph), thr)
    else:
        pic = ImageOps.fit(src, (W - 2 * m, ph), Image.LANCZOS, centering=centering)
    im.paste(pic, (m, py))
    ty = py + ph + 46
    spaced(d, (m, ty), cat, f("Manrope.ttf", 22, 700), BRASS, 5)
    hf = f("Cormorant.ttf", 76, 600)
    y = ty + 34
    for line in head.split("\n"):
        d.text((m, y), line, font=hf, fill=INK)
        y += 78
    # right mark: quality line instead of a sale badge
    nf = ImageFont.truetype(os.path.join(FONTS, "DMSerifDisplay-Regular.ttf"), 112)
    d.text((W - m, ty + 124), "10/10", font=nf, fill=BRASS, anchor="rs")
    spaced(d, (W - m, ty + 140), "QUALITY", f("Manrope.ttf", 22, 700), INK, 10, anchor="r")
    sf = f("Manrope.ttf", 25, 500)
    d.text((m, H - 74), "Built to order  ·  Delivered across Pakistan", font=sf, fill=MUTED, anchor="ls")
    cf = f("Manrope.ttf", 25, 700)
    cta = "Shop now  →"
    d.text((W - m, H - 74), cta, font=cf, fill=INK, anchor="rs")
    cw = d.textlength(cta, font=cf)
    d.line((W - m - cw, H - 62, W - m, H - 62), fill=INK, width=2)
    out = os.path.join(OUT, f"{slug}_4x5.jpg")
    im.save(out, quality=94)
    return out


os.makedirs(OUT, exist_ok=True)
only = sys.argv[3:]
for a in ADS:
    if not only or a[0] in only:
        print(render(*a))

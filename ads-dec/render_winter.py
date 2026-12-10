"""Winter sale statics: v2 style (full-bleed photo, logo, product name) + WINTER SALE header + live price.
Usage: python3 render_winter.py <fonts_dir> <out_dir> [slug ...]
OFFER env var (e.g. "FLAT 15% OFF") adds an offer pill; leave empty for none.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "src")
FONTS, OUT = sys.argv[1], sys.argv[2]
OFFER = os.environ.get("OFFER", "").strip()
SHOW_PRICE = os.environ.get("SHOW_PRICE","1")=="1"
WHITE=(255,255,255); SOFT=(225,220,212); ICE=(214,228,240); BRASS=(205,168,110)
# slug, photo, category, name, price line, centering
ADS = [("sofa-pebble","s-pebble2.jpg","SOFAS","Pebble Cloud Sofa","PKR 145,000",(0.5,1.0)),
 ("1seater-allington","w-bg-allington.jpg","1 SEATER SOFAS","Allington Armchair","PKR 41,000",(0.5,0.5)),
 ("sofa-valerie","w-bg-valerie3.jpg","SOFAS","Valerie Chesterfield","PKR 96,000",(0.5,0.5)),
 ("1seater-garren","w-bg-garren.jpg","1 SEATER SOFAS","Garren Single Seater","PKR 36,500",(0.5,0.5)),
 ("1seater-wayne","w-bg-wayne.jpg","1 SEATER SOFAS","Wayne Single Seater","PKR 38,500",(0.5,0.5)),
 ("1seater-valerie","w-bg-valerie1.jpg","1 SEATER SOFAS","Valerie Single Seater","PKR 34,500",(0.5,0.5)),
 ("1seater-risinger","w-bg-risinger.jpg","1 SEATER SOFAS","Risinger Single Seater","PKR 41,000",(0.5,0.5)),
 ("console-rihna","c-bg-rihna.jpg","CONSOLES","Rihna Side Console","PKR 48,500",(0.5,0.5)),
 ("console-note","c-bg-note.jpg","CONSOLES","Note Side Console","PKR 56,500",(0.5,0.5)),
 ("console-brown","c-bg-brown.jpg","CONSOLES","Brown Side Console","PKR 34,500",(0.5,0.5)),
 ("console-seona","c-bg-seona.jpg","CONSOLES","Seona Side Console","PKR 61,000",(0.5,0.5)),
 ("console-bonton","d-bg-bonton.jpg","CONSOLES","Bonton Side Console","PKR 41,000",(0.5,0.5)),
 ("console-arin","d-bg-arin.jpg","CONSOLES","Arin Side Console","PKR 64,000",(0.5,0.5)),
 ("console-kenny","d-bg-kenny.jpg","CONSOLES","Kenny Side Console","PKR 58,500",(0.5,0.5)),
 ("console-roli","d-bg-roli.jpg","CONSOLES","Roli Side Console","PKR 51,000",(0.5,0.5)),
 ("sofa-collory","w-bg-collory.jpg","SOFAS","Collory Leatherite Sofa","PKR 137,500",(0.5,0.5))]
def f(n,s,w=None):
    ft=ImageFont.truetype(os.path.join(FONTS,n),s)
    if w: ft.set_variation_by_axes([w])
    return ft
def spaced(d,xy,t,font,fill,track,anchor="l"):
    ws=[d.textlength(c,font=font) for c in t]; tot=sum(ws)+track*(len(t)-1); x,y=xy
    if anchor=="c": x-=tot/2
    elif anchor=="r": x-=tot
    for c,w in zip(t,ws):
        d.text((x,y),c,font=font,fill=fill); x+=w+track
    return tot
def grad(size,a0,a1,s,e):
    W,H=size; g=Image.new("L",(1,H))
    for y in range(H):
        t=0 if y<s else 1 if y>e else (y-s)/(e-s); g.putpixel((0,y),int(a0+(a1-a0)*t))
    return g.resize(size)
def render(slug,photo,cat,name,price,cen,W=1080,H=1350):
    im=ImageOps.fit(Image.open(os.path.join(SRC,photo)).convert("RGB"),(W,H),Image.LANCZOS,centering=cen)
    blk=Image.new("RGB",(W,H),(0,0,0))
    im.paste(blk,(0,0),grad((W,H),170,0,120,560))
    im.paste(blk,(0,0),grad((W,H),0,240,H-600,H-230))
    d=ImageDraw.Draw(im)
    logo=Image.open(os.path.join(SRC,"logo-white.png")).convert("RGBA"); logo=logo.crop(logo.getbbox())
    lw=230; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
    im.paste(logo,((W-lw)//2,48),logo)
    # WINTER SALE header
    y0=48+logo.height+46
    d.text((W/2,y0+78),"Winter Sale",font=f("Cormorant.ttf",112,600),fill=WHITE,anchor="ms")
    spaced(d,(W/2,y0+102),"LIMITED TIME",f("Manrope.ttf",22,700),ICE,8,"c")
    if OFFER:
        of=f("Manrope.ttf",30,800); tw=spaced(ImageDraw.Draw(Image.new("L",(1,1))),(0,0),OFFER,of,0,3)
        bw,bh=int(tw+70),70; bx,by=(W-bw)//2,y0+150
        d.rounded_rectangle((bx,by,bx+bw,by+bh),radius=35,fill=WHITE)
        spaced(d,(bx+35,by+17),OFFER,of,(20,18,16),3)
    m=72
    spaced(d,(m,H-330),cat,f("Manrope.ttf",24,700),BRASS,7)
    d.text((m,H-226),name,font=f("Cormorant.ttf",92,600),fill=WHITE,anchor="ls")
    d.line((m,H-190,m+90,H-190),fill=BRASS,width=3)
    if SHOW_PRICE: d.text((m,H-128),price,font=f("Manrope.ttf",38,800),fill=WHITE,anchor="ls")
    d.text((m,H-80 if SHOW_PRICE else H-128),"Only 20% advance, rest on delivery",font=f("Manrope.ttf",25,500),fill=SOFT,anchor="ls")
    bf=f("Manrope.ttf",26,700); lab="SHOP NOW"
    tw=spaced(ImageDraw.Draw(Image.new("L",(1,1))),(0,0),lab,bf,0,3); bw,bh=int(tw+64),64
    bx,by=W-m-bw,H-128-bh+14
    d.rounded_rectangle((bx,by,bx+bw,by+bh),radius=32,fill=WHITE); spaced(d,(bx+32,by+16),lab,bf,(20,18,16),3)
    out=os.path.join(OUT,f"winter-{slug}_4x5.jpg"); im.save(out,quality=94); return out
os.makedirs(OUT,exist_ok=True)
for a in ADS:
    if not sys.argv[3:] or a[0] in sys.argv[3:]: print(render(*a))

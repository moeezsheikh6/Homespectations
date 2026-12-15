"""Podcast Chair: 5 statics, 1080x1350, dark studio, different angle each.
Usage: python render_podcast.py <chair_cutout.png> <logo_white.png> <fonts_dir> <out_dir>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
CUT, LOGO, FONTS, OUT = sys.argv[1:5]
W, H = 1080, 1350
WHITE=(255,255,255); SOFT=(222,216,206); BRASS=(205,168,110); INK=(20,18,16); MUTED=(150,144,136)

def f(n, s, w=None):
    ft = ImageFont.truetype(os.path.join(FONTS, n), s)
    if w: ft.set_variation_by_axes([w])
    return ft
SERIF=lambda s,w=600: f("Cormorant.ttf",s,w)
SANS=lambda s,w=600: f("Manrope.ttf",s,w)

def spaced(d, xy, t, font, fill, track, anchor="l"):
    ws=[d.textlength(c,font=font) for c in t]; tot=sum(ws)+track*(len(t)-1); x,y=xy
    if anchor=="c": x-=tot/2
    elif anchor=="r": x-=tot
    for c,w in zip(t,ws): d.text((x,y),c,font=font,fill=fill); x+=w+track
    return tot

def studio(base, glow, cy=0.62, spread=1.7):
    y,x=np.mgrid[0:H,0:W]; dx=(x-W/2)/W; dy=(y-H*cy)/H
    k=np.clip(1-np.sqrt(dx*dx*1.1+dy*dy*1.4)*spread,0,1)**1.3
    arr=np.stack([b+k*g for b,g in zip(base,glow)],-1).clip(0,255).astype("uint8")
    return Image.fromarray(arr)

chair=Image.open(CUT).convert("RGBA"); chair=chair.crop(chair.split()[3].point(lambda v:255 if v>60 else 0).getbbox())

def place(bg, width, cx, bottom):
    c=chair.resize((width,int(chair.height*width/chair.width)),Image.LANCZOS)
    c=c.filter(ImageFilter.UnsharpMask(radius=1.4,percent=60,threshold=2))
    x0=int(cx-width/2); y0=bottom-c.height
    sh=Image.new("L",(W,H),0); ImageDraw.Draw(sh).ellipse((x0+30,bottom-26,x0+width-10,bottom+22),fill=200)
    bg.paste((0,0,0),(0,0),sh.filter(ImageFilter.GaussianBlur(18)))
    bg.paste(c,(x0,y0),c); return (x0,y0,c.width,c.height)

logo=Image.open(LOGO).convert("RGBA"); logo=logo.crop(logo.getbbox())
def put_logo(im, lw=180, y=44):
    l=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS); im.paste(l,((W-lw)//2,y),l); return y+l.height

def pill(d, x, y, label, font, fill=WHITE, ink=INK, anchor="l", padx=32, h=64, track=3):
    tw=spaced(ImageDraw.Draw(Image.new("L",(1,1))),(0,0),label,font,0,track); bw=int(tw+2*padx)
    if anchor=="c": x-=bw/2
    elif anchor=="r": x-=bw
    d.rounded_rectangle((x,y,x+bw,y+h),radius=h//2,fill=fill)
    asc=font.getbbox("H")[3]; spaced(d,(x+padx,y+(h-asc)/2-font.getbbox("H")[1]/2),label,font,ink,track)
    return bw

def footer(im, d, line2="Only 20% advance, rest on delivery", m=72):
    d.text((m,H-120),"Podcast Chair",font=SERIF(64),fill=WHITE,anchor="ls")
    d.text((m,H-74),line2,font=SANS(24,500),fill=SOFT,anchor="ls")
    spaced(d,(W-m,H-104),"HOMESPECTATIONS.PK",SANS(22,700),BRASS,3,"r")

def fade_bottom(im, start=H-330):
    g=Image.new("L",(1,H))
    for y in range(H): g.putpixel((0,y),int(0 if y<start else min(220,(y-start)/(H-start)*330)))
    im.paste((0,0,0),(0,0),g.resize((W,H)))

def save(im, name):
    os.makedirs(OUT,exist_ok=True); p=os.path.join(OUT,name); im.convert("RGB").save(p,quality=94); print(p)

# 1. Comfort
def comfort():
    im=studio((26,24,23),(48,44,40)); place(im,640,W/2+10,1110); fade_bottom(im)
    d=ImageDraw.Draw(im); y=put_logo(im)
    d.text((W/2,y+112),"Sink in. Stay a while.",font=SERIF(92,600),fill=WHITE,anchor="ms")
    spaced(d,(W/2,y+156),"DEEP BOUCLE SEAT  ·  CURVED BACK",SANS(22,700),BRASS,6,"c")
    footer(im,d); save(im,"post-1-comfort_4x5.jpg")

# 2. Quality / workmanship with callouts
def quality():
    im=studio((22,20,19),(40,34,28),cy=0.6); place(im,580,350,1110); fade_bottom(im)
    d=ImageDraw.Draw(im); y=put_logo(im)
    d.text((W/2,y+112),"Made to last.",font=SERIF(96,600),fill=WHITE,anchor="ms")
    spaced(d,(W/2,y+156),"BUILT TO ORDER IN OUR WORKSHOP",SANS(22,700),BRASS,6,"c")
    calls=[("Solid wood","frame & X-legs"),("Boucle","upholstery"),("28 × 26 × 36 in","single seater"),("Also in","velvet & leatherite")]
    x=730; ty=470
    for i,(t1,t2) in enumerate(calls):
        yy=ty+i*150
        if i: d.line((x,yy-62,x+270,yy-62),fill=(70,62,52),width=1)
        d.text((x,yy),t1,font=SANS(30,700),fill=WHITE,anchor="ls")
        d.text((x,yy+38),t2,font=SANS(24,500),fill=MUTED,anchor="ls")
    footer(im,d); save(im,"post-2-quality_4x5.jpg")

# 3. Offer with real price (40,000 vs compare-at 53,000)
def offer():
    im=studio((18,18,20),(36,36,42)); place(im,560,W/2,1070); fade_bottom(im,H-380)
    d=ImageDraw.Draw(im); y=put_logo(im)
    d.text((W/2,y+108),"Winter Sale",font=SERIF(96,600),fill=WHITE,anchor="ms")
    pill(d,W/2,y+136,"SAVE PKR 13,000",SANS(30,800),anchor="c",h=68,padx=36)
    m=72
    d.text((m,H-170),"PKR 40,000",font=SANS(56,800),fill=WHITE,anchor="ls")
    nw=d.textlength("PKR 40,000",font=SANS(56,800))
    old="PKR 53,000"; of=SANS(32,500); ox=m+nw+24
    d.text((ox,H-172),old,font=of,fill=MUTED,anchor="ls"); ow=d.textlength(old,font=of)
    d.line((ox,H-183,ox+ow,H-183),fill=MUTED,width=3)
    d.text((m,H-118),"Podcast Chair",font=SERIF(46),fill=SOFT,anchor="ls")
    d.text((m,H-74),"Only 20% advance, rest on delivery",font=SANS(24,500),fill=SOFT,anchor="ls")
    spaced(d,(W-m,H-104),"HOMESPECTATIONS.PK",SANS(22,700),BRASS,3,"r")
    save(im,"post-3-offer_4x5.jpg")

# 4. Use case: the corner
def corner():
    im=studio((24,19,15),(70,48,26),cy=0.55,spread=1.5); place(im,600,W/2+170,1110); fade_bottom(im)
    d=ImageDraw.Draw(im); y=put_logo(im)
    m=80
    for i,t in enumerate(["Your new","favourite","corner."]):
        d.text((m,y+140+i*96),t,font=SERIF(100,600 if i<2 else 500),fill=WHITE if i<2 else BRASS,anchor="ls")
    for i,t in enumerate(["Reading","Podcasts","Morning chai","Late-night calls"]):
        yy=y+410+i*52; d.line((m,yy-9,m+26,yy-9),fill=BRASS,width=2)
        d.text((m+42,yy),t,font=SANS(26,600),fill=SOFT,anchor="ls")
    footer(im,d); save(im,"post-4-corner_4x5.jpg")

# 5. How ordering works
def ordering():
    im=studio((20,22,25),(34,38,44),cy=0.45); place(im,350,W/2,745)
    d=ImageDraw.Draw(im); y=put_logo(im)
    d.text((W/2,y+112),"Ordering is simple.",font=SERIF(86,600),fill=WHITE,anchor="ms")
    steps=[("1","Place your order","online or on WhatsApp"),("2","Pay 20% advance","we confirm on a call"),("3","Pay the rest","when it reaches your door")]
    top=800; m=96; bw=(W-2*m-2*24)//3
    for i,(n,t1,t2) in enumerate(steps):
        x=m+i*(bw+24)
        d.rounded_rectangle((x,top,x+bw,top+230),radius=22,outline=(70,72,78),width=2,fill=(30,32,36))
        d.text((x+bw/2,top+80),n,font=SANS(56,800),fill=BRASS,anchor="ms")
        d.text((x+bw/2,top+140),t1,font=SANS(26,700),fill=WHITE,anchor="ms")
        d.text((x+bw/2,top+178),t2,font=SANS(20,500),fill=MUTED,anchor="ms")
    spaced(d,(W/2,top+300),"DELIVERED ACROSS PAKISTAN IN 10–12 WORKING DAYS",SANS(22,700),SOFT,4,"c")
    footer(im,d,line2="Built to order, just for you"); save(im,"post-5-ordering_4x5.jpg")


def story():
    global W,H
    W,H=1080,1920
    im=studio((20,19,19),(52,46,40),cy=0.52,spread=1.4)
    place(im,660,W/2+10,1310)
    fade_bottom(im,H-620)
    d=ImageDraw.Draw(im); y=put_logo(im,lw=200,y=120)
    d.text((W/2,y+135),"Sink in.",font=SERIF(120,600),fill=WHITE,anchor="ms")
    d.text((W/2,y+245),"Stay a while.",font=SERIF(120,500),fill=BRASS,anchor="ms")
    d.text((W/2,H-450),"Podcast Chair",font=SERIF(84,600),fill=WHITE,anchor="ms")
    t="PKR 40,000"; nf=SANS(60,800); of=SANS(36,500); old="PKR 53,000"
    nw=d.textlength(t,font=nf); ow=d.textlength(old,font=of); x=W/2-(nw+28+ow)/2
    d.text((x,H-356),t,font=nf,fill=WHITE,anchor="ls"); ox=x+nw+28
    d.text((ox,H-358),old,font=of,fill=MUTED,anchor="ls"); d.line((ox,H-371,ox+ow,H-371),fill=MUTED,width=3)
    spaced(d,(W/2,H-280),"WINTER SALE  ·  SOLID WOOD  ·  BOUCLE",SANS(24,700),SOFT,5,"c")
    spaced(d,(W/2,H-220),"HOMESPECTATIONS.PK",SANS(26,700),BRASS,4,"c")
    save(im,"post-story_9x16.jpg")

for fn in (comfort,quality,offer,corner,ordering): fn()
story()

BG=(46,36,29)
def flat(): return Image.new("RGB",(W,H),BG)
def corner_flat():
    global W,H
    W,H=1080,1350
    im=flat(); place(im,600,W/2+170,1110)
    d=ImageDraw.Draw(im); y=put_logo(im); m=80
    for i,t in enumerate(["Your new","favourite","corner."]):
        d.text((m,y+140+i*96),t,font=SERIF(100,600 if i<2 else 500),fill=WHITE if i<2 else BRASS,anchor="ls")
    for i,t in enumerate(["Reading","Podcasts","Morning chai","Late-night calls"]):
        yy=y+410+i*52; d.line((m,yy-9,m+26,yy-9),fill=BRASS,width=2)
        d.text((m+42,yy),t,font=SANS(26,600),fill=SOFT,anchor="ls")
    footer(im,d); save(im,"corner-post_4x5.jpg")
def corner_story():
    global W,H
    W,H=1080,1920
    im=flat(); place(im,580,W/2+150,1350)
    d=ImageDraw.Draw(im); y=put_logo(im,lw=200,y=120); m=90
    for i,t in enumerate(["Your new","favourite","corner."]):
        d.text((m,y+150+i*110),t,font=SERIF(116,600 if i<2 else 500),fill=WHITE if i<2 else BRASS,anchor="ls")
    for i,t in enumerate(["Reading","Podcasts","Morning chai","Late-night calls"]):
        yy=y+440+i*56; d.line((m,yy-10,m+28,yy-10),fill=BRASS,width=2)
        d.text((m+44,yy),t,font=SANS(30,600),fill=SOFT,anchor="ls")
    d.text((W/2,H-450),"Podcast Chair",font=SERIF(84,600),fill=WHITE,anchor="ms")
    t="PKR 40,000"; nf=SANS(60,800); of=SANS(36,500); old="PKR 53,000"
    nw=d.textlength(t,font=nf); ow=d.textlength(old,font=of); x=W/2-(nw+28+ow)/2
    d.text((x,H-356),t,font=nf,fill=WHITE,anchor="ls"); ox=x+nw+28
    d.text((ox,H-358),old,font=of,fill=MUTED,anchor="ls"); d.line((ox,H-371,ox+ow,H-371),fill=MUTED,width=3)
    spaced(d,(W/2,H-280),"WINTER SALE  ·  SOLID WOOD  ·  BOUCLE",SANS(24,700),SOFT,5,"c")
    spaced(d,(W/2,H-220),"HOMESPECTATIONS.PK",SANS(26,700),BRASS,4,"c")
    save(im,"corner-story_9x16.jpg")
corner_flat(); corner_story()

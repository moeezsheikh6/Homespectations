"""10-card customer-review carousel (1:1). Whole product visible: crop box around product, then contain-fit on blurred fill.
Usage: python3 render_carousel.py <fonts_dir> <out_dir>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
from render_reviews import f, spaced, wrap, star, SRC
FONTS,OUT=sys.argv[1],sys.argv[2]
import render_reviews; render_reviews.FONTS=FONTS
BG=(22,20,18); WHITE=(255,255,255); SOFT=(200,194,186); GOLD=(214,176,98)
# n, photo, product crop box (fractions), quote (verbatim, capitalisation only), reviewer, product
CARDS=[
 (1,"r-ott-azmat.jpg",(0,0.02,1,0.70),"Amazing quality","Dr Azmatullah","Ottinayine Sofa Cum Bed"),
 (2,"r-all-mansoor.jpg",(0,0.14,1,0.99),"I ask them to customize sofa fabric, they got fabric approved from me and delivered the product as per requirement.","Mansoor A.","Allington Single Seater"),
 (3,"r-fife-bashir.jpg",(0.08,0.08,0.97,1),"Ordered this for my office and I really liked the table.","Dr Bashir","Fife Coffee Table"),
 (4,"r-mix-rana.jpg",(0,0.5,1,1),"The sofa arrived on time, exactly as pictured, and is super comfortable, great value for the price","Rana A.","Mixigan Sofa Cum Bed"),
 (5,"r-ott-syed.jpg",(0,0.27,1,0.84),"Received in black color same as I ordered.","Syed S.","Ottinayine Sofa Cum Bed"),
 (6,"r-all-tariq.jpg",(0,0.04,1,1),"Like the quality and their service.","Tariq M.","Allington Single Seater"),
 (7,"p-fife-c.jpg",(0,0.36,1,1),"Excellent quality and service","Dr Farva S.","Fife Coffee Table"),
 (8,"r-mix-mohsin.jpg",(0,0.36,1,1),"Customised and was as per requirement. Good service","Mohsin I.","Mixigan Sofa Cum Bed"),
 (9,"r-all-nargis.jpg",(0,0.07,1,0.86),"Got the product on my doorstep with free shipping.","Nargis I.","Allington Single Seater"),
 (10,"p-ott-0.webp",(0,0,1,1),"I've opened all the things. Everything seems fine and as ordered","Saadia O.","Ottinayine Sofa Cum Bed"),
]
def card(n,photo,box,quote,who,product,W=1080,H=1080,PH=690):
    src=Image.open(os.path.join(SRC,photo)).convert("RGB"); w,h=src.size
    crop=src.crop((int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h)))
    g=crop.convert("L").point(lambda v:255 if v<245 else 0); bb=g.getbbox()
    if bb: crop=crop.crop(bb)
    im=Image.new("RGB",(W,H),BG)
    fill=ImageOps.fit(crop,(W,PH),Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    fill=Image.blend(fill,Image.new("RGB",(W,PH),BG),0.45); im.paste(fill,(0,0))
    c=ImageOps.contain(crop,(W,PH),Image.LANCZOS); im.paste(c,((W-c.width)//2,(PH-c.height)//2))
    d=ImageDraw.Draw(im)
    logo=Image.open(os.path.join(SRC,"logo-white.png")).convert("RGBA"); logo=logo.crop(logo.getbbox())
    lw=120; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
    pad=Image.new("RGBA",(lw+36,logo.height+28),(0,0,0,0)); ImageDraw.Draw(pad).rounded_rectangle((0,0,pad.width-1,pad.height-1),radius=16,fill=(0,0,0,120))
    im.paste(pad,(30,30),pad); im.paste(logo,(48,44),logo)
    m=70
    for s in (64,58,52,46,42):
        qf=f("Cormorant.ttf",s,600); ls=wrap(d,"“"+quote+"”",qf,W-2*m)
        if len(ls)<=2 or (s<=46 and len(ls)<=3) or s==42: break
    blk=44+len(ls)*int(s*1.08)+50; top=PH+50; bot=H-40
    y=top+max(0,((bot-top)-blk)//2)
    for i in range(5): star(d,m+18+i*44,y,18,GOLD)
    spaced(d,(m+5*44+16,y-11),product.upper(),f("Manrope.ttf",19,700),SOFT,4)
    y+=40
    for l in ls: y+=int(s*1.08); d.text((m,y),l,font=qf,fill=WHITE,anchor="ls")
    y+=48; d.text((m,y),"— "+who+", customer",font=f("Manrope.ttf",25,600),fill=SOFT,anchor="ls")
    out=os.path.join(OUT,f"card-{n:02d}.jpg"); im.save(out,quality=94); return out
os.makedirs(OUT,exist_ok=True)
for c in CARDS: print(card(*c))

"""Customer-review statics (4:5): real customer photo on top, 5 stars + verbatim review quote below.
Usage: python3 render_reviews.py <fonts_dir> <out_dir> [slug ...]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.join(HERE,"src")
FONTS,OUT=sys.argv[1],sys.argv[2]
BG=(22,20,18); WHITE=(255,255,255); SOFT=(200,194,186); GOLD=(214,176,98)
# slug, photo, centering, quote (verbatim, capitalisation only), reviewer, product, tag
ADS=[
 ("ottinayine-1","r-ott-azmat.jpg",(0.5,0.45),"Amazing quality","Dr Azmatullah","Ottinayine Sofa Cum Bed","CUSTOMER ORDER"),
 ("ottinayine-2","r-ott-syed.jpg",(0.5,0.62),"Received in black color same as I ordered.","Syed S.","Ottinayine Sofa Cum Bed","CUSTOMER PHOTO"),
 ("allington-1","r-all-mansoor.jpg",(0.5,0.5),"I ask them to customize sofa fabric, they got fabric approved from me and delivered the product as per requirement.","Mansoor A.","Allington Single Seater","CUSTOMER PHOTO"),
 ("allington-2","r-all-tariq.jpg",(0.5,0.5),"Like the quality and their service.","Tariq M.","Allington Single Seater","CUSTOMER PHOTO"),
 ("fife-1","r-fife-bashir.jpg",(0.5,0.6),"Ordered this for my office and I really liked the table.","Dr Bashir","Fife Coffee Table, Provincial Teak","CUSTOMER PHOTO"),
 ("fife-2","p-fife-c.jpg",(0.5,0.75),"Excellent quality and service","Dr Farva S.","Fife Coffee Table, Provincial Teak",""),
 ("mixigan-1","r-mix-rana.jpg",(0.5,0.78),"The sofa arrived on time, exactly as pictured, and is super comfortable, great value for the price","Rana A.","Mixigan Sofa Cum Bed","CUSTOMER PHOTO"),
 ("mixigan-2","r-mix-mohsin.jpg",(0.5,0.72),"Customised and was as per requirement. Good service","Mohsin I.","Mixigan Sofa Cum Bed","CUSTOMER PHOTO"),
]
def f(n,s,w=None):
    ft=ImageFont.truetype(os.path.join(FONTS,n),s)
    if w: ft.set_variation_by_axes([w])
    return ft
def spaced(d,xy,t,font,fill,track,anchor="l"):
    ws=[d.textlength(c,font=font) for c in t]; tot=sum(ws)+track*(len(t)-1); x,y=xy
    if anchor=="c": x-=tot/2
    for c,w in zip(t,ws): d.text((x,y),c,font=font,fill=fill); x+=w+track
    return tot
def wrap(d,text,font,maxw):
    lines=[];cur=""
    for w in text.split():
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
def star(d,cx,cy,r,fill):
    import math
    pts=[(cx+(r if i%2==0 else r*0.42)*math.sin(i*math.pi/5),cy-(r if i%2==0 else r*0.42)*math.cos(i*math.pi/5)) for i in range(10)]
    d.polygon(pts,fill=fill)
def render(slug,photo,cen,quote,who,product,tag,W=1080,H=1350,PH=860):
    im=Image.new("RGB",(W,H),BG)
    ph=ImageOps.fit(Image.open(os.path.join(SRC,photo)).convert("RGB"),(W,PH),Image.LANCZOS,centering=cen)
    im.paste(ph,(0,0))
    # top shade for logo, bottom fade into panel
    sh=Image.new("L",(1,PH))
    for y in range(PH):
        a=int(215*max(0,1-y/230)) if y<230 else (int(255*((y-(PH-140))/140)) if y>PH-140 else 0)
        sh.putpixel((0,y),a)
    im.paste(Image.new("RGB",(W,PH),BG),(0,0),sh.resize((W,PH)))
    d=ImageDraw.Draw(im)
    logo=Image.open(os.path.join(SRC,"logo-white.png")).convert("RGBA"); logo=logo.crop(logo.getbbox())
    lw=210; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS); im.paste(logo,((W-lw)//2,40),logo)
    if tag:
        tf=f("Manrope.ttf",20,700); tw=spaced(ImageDraw.Draw(Image.new("L",(1,1))),(0,0),tag,tf,0,4)
        d.rounded_rectangle((W-60-tw-40,PH-200,W-60,PH-156),radius=22,fill=(0,0,0,0),outline=WHITE,width=2)
        spaced(d,(W-60-tw-20,PH-190),tag,tf,WHITE,4)
    m=80
    for s in (78,70,62,56,50,46):
        qf=f("Cormorant.ttf",s,600); ls=wrap(d,"“"+quote+"”",qf,W-2*m)
        if len(ls)<=3 or s==46: break
    blk=48+len(ls)*int(s*1.08)+56; top=PH-60; bot=H-150-40
    y=max(top,top+((bot-top)-blk)//2)
    for i in range(5): star(d,m+22+i*52,y,22,GOLD)
    spaced(d,(m+5*52+18,y-13),"CUSTOMER REVIEW",f("Manrope.ttf",22,700),SOFT,5)
    y+=48
    for l in ls: y+=int(s*1.08); d.text((m,y),l,font=qf,fill=WHITE,anchor="ls")
    y+=56; d.text((m,y),"— "+who,font=f("Manrope.ttf",28,600),fill=SOFT,anchor="ls")
    d.line((m,H-150,W-m,H-150),fill=(70,64,58),width=2)
    d.text((m,H-86),product,font=f("Manrope.ttf",30,700),fill=WHITE,anchor="ls")
    d.text((m,H-50),"Only 20% advance, rest on delivery",font=f("Manrope.ttf",23,500),fill=SOFT,anchor="ls")
    bf=f("Manrope.ttf",24,700); lab="SHOP NOW"; tw=spaced(ImageDraw.Draw(Image.new("L",(1,1))),(0,0),lab,bf,0,3); bw,bh=int(tw+60),60
    bx,by=W-m-bw,H-118; d.rounded_rectangle((bx,by,bx+bw,by+bh),radius=30,fill=WHITE); spaced(d,(bx+30,by+16),lab,bf,(20,18,16),3)
    out=os.path.join(OUT,f"review-{slug}_4x5.jpg"); im.save(out,quality=94); return out
os.makedirs(OUT,exist_ok=True)
for a in ADS:
    if not sys.argv[3:] or a[0] in sys.argv[3:]: print(render(*a))

from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
W,H=1080,1350; S='/home/user/hs/ads-dec/src/'
def fade(im, top, bot):
    # alpha mask fading top/bottom edges
    m=Image.new('L',im.size,255); d=ImageDraw.Draw(m)
    for y in range(im.height):
        a=255
        if y<top: a=int(255*y/top)
        if y>im.height-bot: a=int(255*(im.height-y)/bot)
        d.line((0,y,im.width,y),fill=a)
    return m
def studio(base=(26,24,23)):
    bg=Image.new('RGB',(W,H),base); px=bg.load()
    for y in range(H):
        for x in range(0,W):
            dx=(x-W/2)/W; dy=(y-H*0.55)/H
            r=math.sqrt(dx*dx*1.2+dy*dy*1.6)
            k=max(0,1-r*1.9)
            c=tuple(int(b+ k*38) for b in base)
            px[x,y]=c
    return bg
# 1) Allington: dark room photo, fit width, fade into black top/bottom
a=Image.open(S+'w-allington.webp').convert('RGB')
sc=W/a.width; a=a.resize((W,int(a.height*sc)),Image.LANCZOS)  # 1080x1464
a=ImageEnhance.Brightness(a).enhance(0.85)
canvas=Image.new('RGB',(W,H),(0,0,0)); y0=H-a.height+60
canvas.paste(a,(0,y0),fade(a,260,1)); canvas.save(S+'w-bg-allington.jpg',quality=95)
# 2) Collory: crop phone UI, place mid, fade edges
c=Image.open(S+'w-collory-wa.jpg').convert('RGB').crop((0,105,750,688))
sc=W/c.width; c=c.resize((W,int(c.height*sc)),Image.LANCZOS)
canvas=Image.new('RGB',(W,H),(12,12,13)); y0=330
canvas.paste(c,(0,y0),fade(c,180,200)); canvas.save(S+'w-bg-collory.jpg',quality=95)
# 3) Valerie 3 seater cutout on dark studio
v=Image.open('/tmp/cut_w-val3-10.png').convert('RGBA'); v=v.crop(v.getbbox())
tw=980; v=v.resize((tw,int(v.height*tw/v.width)),Image.LANCZOS)
bg=studio(); x0=(W-tw)//2; y0=int(H*0.60)-v.height//2
# floor line + contact shadow
sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(sh)
d.ellipse((x0+30,y0+v.height-28,x0+tw-30,y0+v.height+22),fill=200)
sh=sh.filter(ImageFilter.GaussianBlur(18))
bg.paste((0,0,0),(0,0),sh)
bg.paste(v,(x0,y0),v); bg.save(S+'w-bg-valerie3.jpg',quality=95)

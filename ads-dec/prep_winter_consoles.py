from rembg import remove, new_session
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math, sys
W,H=1080,1350; S='/home/user/hs/ads-dec/src/'
s=new_session('isnet-general-use')
def studio(base=(28,26,25),boost=46):
    import numpy as np
    y,x=np.mgrid[0:H,0:W]; dx=(x-W/2)/W; dy=(y-H*0.56)/H
    r=np.sqrt(dx*dx*1.1+dy*dy*1.5); k=np.clip(1-r*1.8,0,1)
    arr=np.stack([b+k*boost for b in base],-1).clip(0,255).astype('uint8')
    return Image.fromarray(arr)
def make(src,out,maxw=760,maxh=560,bottom=995,bright=1.0,boost=46,top=0.0):
    im=Image.open(S+src).convert('RGB'); im=im.crop((0,int(im.height*top),im.width,im.height))
    c=remove(im,session=s); c=c.crop(c.split()[3].point(lambda v:255 if v>90 else 0).getbbox())
    # keep alpha clean
    a=c.split()[3].point(lambda v:0 if v<20 else v); c.putalpha(a)
    sc=min(maxw/c.width,maxh/c.height); c=c.resize((int(c.width*sc),int(c.height*sc)),Image.LANCZOS)
    if bright!=1.0:
        rgb=ImageEnhance.Brightness(c.convert('RGB')).enhance(bright); rgb.putalpha(c.split()[3]); c=rgb
    bg=studio(boost=boost); x0=(W-c.width)//2; y0=bottom-c.height
    sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(sh)
    d.ellipse((x0+20,bottom-22,x0+c.width-20,bottom+18),fill=210)
    bg.paste((0,0,0),(0,0),sh.filter(ImageFilter.GaussianBlur(16)))
    bg.paste(c,(x0,y0),c); bg.save(S+out,quality=95); print(out,c.size)


#make('c-rihna-b.jpg','c-bg-rihna.jpg',maxw=900,maxh=540,bright=1.35,boost=75)
#make('c-note-b.jpg','c-bg-note.jpg',maxw=900,maxh=540,bright=1.35,boost=75)
make('c-brown-a.jpg','c-bg-brown.jpg',maxw=900,maxh=580)
make('c-seona-c.jpg','c-bg-seona.jpg',maxw=900,maxh=540,bright=1.15,boost=60)

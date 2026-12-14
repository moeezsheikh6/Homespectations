from PIL import Image, ImageFilter; import numpy as np, cv2
im=np.array(Image.open('cut-birefnet-general.png')).astype(np.float32)
a=im[:,:,3]; H,W=a.shape
xs=np.arange(240,391,5); ys=[np.where(a[480:800,x]>128)[0][0]+480 for x in xs]
p=np.polyfit(xs,ys,2); top=lambda x: np.polyval(p,x)
print([int(top(x)) for x in range(400,521,20)])
rgb=im[:,:,:3]
lum=rgb.mean(2)
# 1. mic head pixels below contour
mic=np.zeros((H,W),np.uint8)
for x in range(362,478):
  ys=[y for y in range(int(top(x))-2,660) if lum[y,x]<120 and a[y,x]>100]
  if ys: mic[int(top(x))-3:max(ys)+1,x]=255
mic=cv2.dilate(mic,np.ones((7,7),np.uint8))
mic[:, :360]=0
yy,xx=np.where(mic>0)
print('mic px',len(yy), xx.min(),xx.max(),yy.min(),yy.max())
src=rgb.copy()
for y,x in zip(yy,xx):
  sx=x; sy=y+58
  rgb[y,x]=src[sy,sx]
ring=(cv2.dilate(mic,np.ones((25,25),np.uint8))>0)&(mic==0)&(a>200)
g=src[ring].mean(0)/np.maximum(rgb[mic>0].mean(0),1); print('gain',g)
rgb[mic>0]*=g
# feather: blend with soft mask
soft=cv2.GaussianBlur(mic.astype(np.float32)/255,(0,0),2)[...,None]
out=src*(1-soft)+rgb*soft
# 2. alpha cuts
for x in range(380,506):
  t=top(x)
  for y in range(470,int(t)+3):
    a[y,x]=255*np.clip(y-t+1,0,1)
  if x<476: a[int(t)+2:int(t)+60,x]=255
a[:740,512:]=0
for x in range(500,W):
  for y in range(480,800):
    if lum[y,x]<100: a[y,x]=0
a[:, 586:]=0
a[780:890,:155]=0
# stool shadow under right seat edge
for y in range(830,900):
  for x in range(560,586):
    if lum[y,x]<110: a[y,x]=0
for y in range(860,950):
  for x in range(465,565):
    if lum[y,x]<75: a[y,x]=0
for y in range(780,876):
  for x in range(140,168):
    if lum[y,x]<70: a[y,x]=0
n,lab,st,_=cv2.connectedComponentsWithStats((a>30).astype(np.uint8))
big=1+np.argmax(st[1:,4]); a[(lab!=big)]=0
res=np.dstack([out,a]).clip(0,255).astype(np.uint8)
r=Image.fromarray(res); r.save('chair-clean.png')
bg=Image.new('RGB',r.size,(40,38,36)); bg.paste(r,(0,0),r); bg.crop((100,480,640,1104)).save('clean-view.jpg')

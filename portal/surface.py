"""Optional illustration renderer (NumPy & Pillow), no scientific data."""
from math import exp, sin, cos, hypot
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
S=2.4
W,H=round(1120*S),round(640*S)
# A folded plane of sites in oblique projection.
def site(i,j):
    t=j/28
    x=710+(i*43-16*j)*(1+.39*t)
    y=388+.14*(x-540)-226*exp(-((x-900-j*5)/255)**2)
    y+=23*j+.17*j*j+34*sin(x/144+j*.13)+18*sin(j*.2)
    return x,y
def atom(gold):
    y,x=np.mgrid[-1.02:1.02:193j,-1.02:1.02:193j]
    d=np.sqrt(x*x+y*y)
    z=np.sqrt(np.maximum(0,1-d*d))
    def light(a,b,c):
        return np.clip((a*x+b*y+c*z)/hypot(a,b,c),0,1)
    top=light(-.55,-.93,.42)
    back=light(.88,-.5,-.14)
    floor=light(.33,.91,.05)
    rim=(1-z)**2
    diffuse=light(-.48,-.75,.6)
    clr=np.zeros((*x.shape,3))
    def fill(weight,col):
        nonlocal clr
        clr+=weight[:,:,None]*col
    if gold:
        clr[:]=[42,15,6]
        fill(diffuse,[234,108,29]);fill(rim,[170,76,21])
        fill(top**5,[64,100,73]);fill(floor**10,[222,98,22])
        fill(back**6,[221,135,83]);fill(light(-.27,-.63,.64)**30,[181,196,191])
        fill(light(.25,.8,.48)**12,[92,39,9])
    else:
        clr[:]=[2,11,28]
        fill(diffuse**2,[60,111,161]);fill(rim,[39,84,122])
        fill(top**7,[108,134,149]);fill(floor**12,[9,34,67])
        fill(back**6,[56,117,173]);fill(light(-.27,-.63,.64)**32,[148,166,173])
        fill(light(-.9,.2,.18)**16,[17,64,95])
        fill(light(.9,.3,.3)**26,[45,97,130])
    return Image.fromarray(np.clip(np.dstack([clr,255*np.clip((1-d)*90,0,1)]),0,255).astype('uint8'))
balls=[atom(False),atom(True)]
y,x=np.mgrid[0:H,0:W].astype('float32')/S
g=np.exp(-((x-812)/387)**2-((y-206)/264)**2)
bg=Image.fromarray(np.uint8(np.stack([7+6*g,21+30*g,40+47*g],axis=-1))).convert('RGBA')
# Surface depth controls scale and focus. Draw far rows first.
for j in range(-26,26):
    layer=Image.new('RGBA',bg.size)
    line=ImageDraw.Draw(layer)
    row=[]
    for i in range(-25,29):
        xx,yy=site(i,j)
        if not -80<xx<1200 or not -80<yy<720:continue
        gold=j==0
        rad=(14.4 if gold else 12.25)*(1+.017*j)
        for u,v in [(i+1,j),(i,j+1),(i+1,j+1)]:
            xx1,yy1=site(u,v)
            shade=(255,182,97,182) if gold and v==j else (126,185,235,72)
            line.line((round(xx*S),round(yy*S),round(xx1*S),round(yy1*S)),shade,round(S*.77))
        r=round(rad*S)
        row.append((round(xx*S),round(yy*S),r,gold))
    for u,v,r,gold in row:
        layer.alpha_composite(balls[gold].resize((2*r,2*r),Image.Resampling.LANCZOS),(u-r,v-r))
    box=layer.getbbox()
    if not box:continue
    crop=layer.crop(box)
    focus=exp(-((j+1)/12)**2)
    level=(.13+.87*focus)*(.95+.05*cos(j))
    crop.putalpha(crop.getchannel('A').point(lambda a:a*level))
    blur=max(0,abs(j)-4)**1.4*.20
    if blur>.1:
        crop=crop.convert('RGBa').filter(ImageFilter.GaussianBlur(S*blur)).convert('RGBA')
    bg.alpha_composite(crop,box[:2])
# Edge haze, fading to solid ink on the text side.
mix=np.clip((x-55)/440,0,1)
mix=mix*mix*(3-2*mix)
bg=Image.composite(bg.convert('RGB'),Image.new('RGB',bg.size,(7,21,40)),Image.fromarray(np.uint8(255*mix)))
bg.resize((2240,1280),Image.Resampling.LANCZOS).save('portal/surface.webp',quality=94,method=5)

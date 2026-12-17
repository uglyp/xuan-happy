"""绘制有层次的云海、柔光和灯串，分别适应横竖两种画幅。"""
import math
import random
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from scipy.ndimage import gaussian_filter

out = Path('.work/out')
assets = Path('assets')
def webp(im, name, quality=90):
    im.save(assets/(name+'.webp'),quality=quality,method=6)

def tone(value):
    return np.array([int(value[i:i+2],16) for i in (0,2,4)],dtype='f')

def lerp(a,b,t):
    return a+(b-a)*np.clip(t,0,1)

def pil(arr):
    return Image.fromarray(np.clip(arr+.5,0,255).astype('uint8'))

def localsquare(centerx,centery,rx,ry,w,h):
    x1=max(0,int(centerx-rx))
    y1=max(0,int(centery-ry))
    x2=min(w,int(centerx+rx)+1)
    y2=min(h,int(centery+ry)+1)
    if x2<=x1 or y2<=y1:
        return None
    return (np.s_[y1:y2,x1:x2],(np.arange(x1,x2,dtype='f')-centerx)[None,:],(np.arange(y1,y2,dtype='f')-centery)[:,None])

def cloudbank(base,rng,height,r,opacity,depth,night,arch,phone):
    h,w = base.shape[:2]
    m = min(w,h)
    cy = height*h
    peak = np.full((h,w),-2,dtype='f')
    light = np.zeros((h,w),dtype='f')
    for repeat in range(3):
        x= -r*m
        while x < w+r*m:
            rad = rng.uniform(.45,1.21)*r*m
            y = cy + arch*(1-abs(x*2/w-1)**1.68)*h + r*m*(rng.random()*.27+repeat*.58)
            y += .13*rad + .24*math.sin(x*22/w + repeat)*m*r
            ry = rad*rng.uniform(.71,.99)
            p = localsquare(x,y,rad*1.02,ry*1.02,w,h)
            if p is not None:
                sl,xx,yy=p
                d=1-(xx/rad)**2-(yy/ry)**2
                z=np.sqrt(np.maximum(d,0))
                k=z*.49 + (repeat*.14) - .59*(y-cy)/m
                cover = (k>peak[sl]) & (d>0)
                peak[sl]=np.where(cover,k,peak[sl])
                sun = -.65*yy/ry + (-.35 if x>w/2 else .35)*xx/rad + .25*z+.26*(1-z)**2
                light[sl]=np.where(cover,sun,light[sl])
            x+=rad*rng.uniform(.73,1.38)
    alpha = (peak>-2).astype('f')
    t = np.arange(h,dtype='f')[:,None]/h - height - arch*(1-np.abs(np.arange(w,dtype='f')[None,:]*2/w-1)**1.68)
    a = gaussian_filter(alpha,m*depth)
    sun = gaussian_filter(light,m*depth)/(a+.0001)
    fade = np.clip(1-(t*h/m)/r,0,1)
    intensity = ((.32+.73*sun)*fade+.38*(1-fade))[:,:,None]
    tint = lerp(tone('eaa8cb' if not night else '582852'),tone('fff8e9' if not night else 'd185aa'),intensity)
    base[:] = lerp(base,tint,(a*opacity)[:,:,None])

def glitter(base,rng,night=False,phone=False):
    h,w = base.shape[:2]
    m = min(h,w)
    for i in range(290 if not night else 800):
        x,y=rng.random()*w,rng.random()*h
        if abs(x/w-.5)<.29 and y/h<.295 and i<90: continue
        if .26<y/h<.8 and abs(x/w-.5)<.26 and (not night or i%3): continue
        if i<96 and not night:
            radius=rng.uniform(.005,.031)*m
            shade=rng.uniform(.12,.46)
            p=localsquare(x,y,radius*3.2,radius*3.2,w,h)
            sl,xx,yy=p
            d=np.sqrt(xx**2+yy**2)/radius
            power=shade*(.49*np.exp(-d**2*.498)+.48*np.exp(-d**4/.84)+.33*np.exp(-((d-.89)/.139)**2))
        else:
            radius=rng.uniform(.0005,.00285)*m if not night else rng.uniform(.00032,.00152)*m
            if i%15==0:
                radius*=2
            p=localsquare(x,y,radius*9,radius*9,w,h)
            sl,xx,yy=p
            d=(xx**2+yy**2)/radius**2
            power=(.55*np.exp(-d/18)+np.exp(-d/.9))*rng.uniform(.38,.98)
            if i%5==1:
                power += np.exp(-.64*(abs(xx)+abs(yy)+np.sqrt(abs(xx*yy))*4)/radius)
        pix=tone(rng.choice(['fffbaa','fffce2','fff8ed','fffcfc','fff1c3']))
        base[sl]=lerp(base[sl],pix,power[:,:,None])

def sky(phone=False, night=False):
    w,h=(1120,2060) if phone else (2100,1330)
    rng=random.Random(47 if phone else 71)
    x = np.linspace(-1,1,w,dtype='f')[None,:,None]
    y = np.linspace(0,1,h,dtype='f')[:,None,None]
    colors=['ffc0d4','ffcedd','ffe2db','ffcedd','ffd5df','ffb6d0'] if not night else ['2c163c','432454','6c325e','984570','733a60','391a43']
    times=[0,.16,.53,.692,.846,1]
    bg=np.column_stack([np.interp(y.ravel(),times,[tone(c)[i] for c in colors]) for i in range(3)]).astype('f')[:,None,:]
    base = lerp(bg,tone('ff9fc3' if not night else '281537'),np.abs(x)**1.79*(.57 if not night else .67))
    sun=np.exp(-x**2*3.78-((y-.329)/.418)**2)*.845
    base = lerp(base,tone('fff2dc' if not night else 'ad4865'),sun*(1 if not night else .42))
    top = (np.sin(x*14+y*9)*.3+np.sin(x*17-y*16)*.14+.67)
    base += top*tone('010a0b')*(.63 if not night else .28)
    cloudbank(base,rng,.49 if not phone else .51,.135,.39,.006,night,.16,phone)
    cloudbank(base,rng,.605,.124,.59,.005,night,.162,phone)
    cloudbank(base,rng,.705,.107,.82,.0025,night,.134,phone)
    cloudbank(base,rng,.872,.139,.91,.0022,night,.185,phone)
    cloudbank(base,rng,1.015,.083,.78,.0029,night,.109,phone)
    center = np.exp(-x**2*6.8-((y-.855)/.212)**2)
    base = lerp(base,tone('ffe2e6' if not night else '663358'),center*.9)
    glitter(base,rng,night,phone)
    noise=np.random.default_rng(33).normal(0,.82,(h,w,1))
    webp(pil(base+noise), ('phone' if phone else 'wide')+('-sky-dark' if night else '-sky'),89)

def sprites():
    tape = Image.open(out/'trinkets.png')
    for i,name in enumerate(['love','star','blush']):
        width = tape.width//3
        crop=tape.crop((i*width,0,(i+1)*width,tape.height))
        webp(crop.crop(crop.getbbox()),name,93)

def garland():
    width, height = 910,610
    lights=Image.new('RGBA',(width,height))
    blur=Image.new('RGBA',(width,height))
    draw=ImageDraw.Draw(lights)
    flames=ImageDraw.Draw(blur)
    def swag(t):
        return round(t*872),round(91+134*math.sin(math.pi*(t+.026))-125*t)
    pts = [swag(i/300) for i in range(301)]
    draw.line(pts,'#e99263',6)
    draw.line([(x,y-1) for x,y in pts],'#fff0bc',3)
    for n,u in enumerate([.018,.116,.21,.293,.383,.471,.56,.642,.733,.799,.867]):
        x,y = swag(u)
        if n in [1,4,7]:
            length=[153,85,132][n//3]
            draw.line([(x,y),(x,y+length)],'#d88056',4)
            draw.line([(x-1,y),(x-1,y+length)],'#fff1c4',2)
            draw.ellipse((x-7,y-7,x+7,y+7),'#fff7d0')
            y += length
            star = Image.open(assets/'star.webp').convert('RGBA')
            w=[77,96,68][n//3]
            star.thumbnail((w,w))
            star = star.rotate([18,-10,10][n//3],resample=Image.Resampling.BICUBIC,expand=True)
            lights.alpha_composite(star,(x-star.width//2,y-13))
            flames.ellipse((x-w*.57,y-w*.2,x+w*.57,y+w*.84),(255,248,164,215))
        else:
            y+=9
            draw.ellipse((x-16,y-16,x+16,y+16),'#ffbd62')
            draw.ellipse((x-14,y-14,x+14,y+14),'#ffffdf')
            flames.ellipse((x-33,y-33,x+33,y+33),'#fff28e')
    result = Image.new('RGBA',(width,height),(255,245,157,0))
    result.putalpha(blur.getchannel('A').filter(ImageFilter.GaussianBlur(19)))
    result.alpha_composite(lights)
    webp(result.crop((0,0,883,476)),'lights',93)

if __name__=='__main__':
    sprites()
    garland()
    for phone in [False,True]:
        for night in [False,True]:
            sky(phone,night)

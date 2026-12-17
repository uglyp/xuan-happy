"""将手写字排成弧形，用距离场模拟软糖表面。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
import numpy as np

fonts = Path('.work/fonts')
out = Path('.work/out')

def tone(value):
    return np.array([int(value[i:i+2],16) for i in (0,2,4)],dtype=np.float32)

def relief(d,y,edge,shade,pink):
    h = np.sqrt(1-(1-np.clip(d/edge,0,1))**2)
    h = ndimage.gaussian_filter(h,edge*.147)
    yy,xx=np.gradient(h*edge)
    z=1/np.sqrt(1+xx*xx+yy*yy)
    light = z*(.72+.34*xx+.63*yy)
    highlight = np.clip(z*(.9+.19*xx+.39*yy),0,1)**28
    if pink:
        tint = np.clip(y*.89+.144,0,1)
        rgb=(tone('ff8bae')*(1-tint)+tone('fb3361')*tint)
        rgb*=1+(light[:,:,None]-.718)*.155
        rgb+=(np.maximum(light-.761,0)*160+highlight*90)[:,:,None]*np.array([.8,.96,.75])
        rgb-=np.maximum(.36-light,0)[:,:,None]*tone('3c2731')
        rgb+=np.maximum(.12-z,0)[:,:,None]*200
    else:
        rgb=tone('fffbef')*(1+(light[:,:,None]-.71)*.14)
    if shade is not None:
        rgb -= shade[:,:,None]*tone('102b25')
    return rgb.clip(0,255).astype(np.uint8)

def lettering(text,face='Leckerli One',size=292,curve=76,filename='title',extra=4):
    f = ImageFont.truetype(str(fonts/(face+'.ttf')),size)
    a,b,c,d=f.getbbox(text)
    xpad = 92
    ypad = 94
    width,height = c-a+2*xpad, d-b+2*ypad+curve
    lettering = Image.new('L',(width,height))
    ImageDraw.Draw(lettering).text((xpad-a,ypad-b),text,255,stroke_width=extra,font=f)
    alpha = np.asarray(lettering)
    arc = curve*((np.arange(width)-width/2)/(width/2-xpad))**2
    data = np.zeros_like(alpha)
    for i in range(width):
        data[:,i]=np.roll(alpha[:,i],round(arc[i]))
    core=ndimage.gaussian_filter(data.astype('f')/255,2.1)
    dist=(ndimage.distance_transform_edt(core>.5)-ndimage.distance_transform_edt(core<=.5)).astype('f')
    dist=ndimage.gaussian_filter(dist,1.05)
    def layer(d,rgb):
        mask=(np.clip(d+.5,0,1)*255).astype(np.uint8)
        im = Image.new('RGB',(width,height),rgb) if isinstance(rgb,str) else Image.fromarray(rgb)
        im.putalpha(Image.fromarray(mask))
        return im
    back = ndimage.gaussian_filter(dist+size*.079,4)
    table = layer(np.roll(back,17,axis=0),'#f282a6')
    table.alpha_composite(layer(np.roll(back,10,axis=0),'#ffbbbe'))
    shade = ndimage.gaussian_filter(np.roll((dist>0).astype('f'),10,axis=0),6.4)
    table.alpha_composite(layer(back,relief(back,0,18,shade,False)))
    table.alpha_composite(layer(np.roll(dist,6,axis=0),'#e73869'))
    norm = ((np.arange(height)[:,None]-arc[None,:]-ypad)/(d-b))[:,:,None]
    table.alpha_composite(layer(dist,relief(dist,norm,28,None,True)))
    table=table.crop(table.getbbox())
    table.save(out/(filename+'.png'))
    return table

if __name__=='__main__':
    lettering('Happy Birthday')
    lettering('Happy',curve=32,filename='happy')
    lettering('Birthday',curve=30,filename='birthday')

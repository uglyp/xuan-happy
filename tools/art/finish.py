"""把静物与布景渲染导出为网页资源。"""
import argparse
from sky import *

def stage_layers(directory):
    for view in ['wide','phone']:
        for mood in ['day','wish']:
            name = view+'-'+mood
            with Image.open(directory/(name+'.png')) as image:
                webp(image,name,91 if mood=='day' else 88)

def flame():
    w,h = 200,360
    x,y = np.linspace(-1,1,w)[None,:],np.linspace(1,0,h)[:,None]
    x = x+.19*y**2-.129*y
    glow = np.exp(-x*x*1.8-(y-.434)**2*5)
    f = np.maximum(.00001,(1-y)**1.73*y)**.52*1.81
    dist = abs(x/f)
    edge = np.clip(np.minimum(1-dist,(1-y)*7)*11,0,1)
    inner = np.clip(1.6-abs(x/f)*1.65-y*.65,0,1)**1.35
    rgb = lerp(tone('ff610e'),tone('fff68d'),(edge*.57+.64*inner)[:,:,None])
    rgb =lerp(rgb,tone('fffef5'),(.98*np.clip((inner-.30)*2.5,0,1))[:,:,None])
    pixels = np.maximum(edge,np.clip((glow-.14)*.62,0,1))
    im=pil(rgb);im.putalpha(pil(pixels*255))
    webp(im,'flame',92)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', type=Path, metavar='RENDERS')
    args = parser.parse_args()
    if args.stage:
        stage_layers(args.stage)
        return
    stage_layers(out)
    for name in ['title','happy','birthday','balloons-left','balloons-right','box','stamp','envelope']:
        im=Image.open(out/(name+'.png'))
        if name in ['envelope','stamp','box']:
            im=im.crop(im.getbbox())
        webp(im,name,91)
    flame()

if __name__=='__main__':
    main()

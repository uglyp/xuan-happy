"""把渲染图合成到透明舞台上，压缩交付用的资源。"""
from sky import *
from PIL import ImageChops

def shape_layer(name,mode):
    image=Image.open(out/(name+'-'+mode+'.png')).convert('RGBA')
    if name=='phone':
        image.thumbnail((1600,1020),Image.Resampling.LANCZOS)
    w,h=image.size
    alpha = np.asarray(image.getchannel('A'),dtype='f')/255
    x,y = np.linspace(-1,1,w)[None,:],np.linspace(-1,1,h)[:,None]
    pos = .83 if name=='phone' else .86
    # 平滑地面和云之间的透明度，保持人物和地面的接触阴影。
    soft=gaussian_filter(alpha,3.5)
    ground = np.logical_and(y>.165,alpha<.965)
    ground |= np.abs(x)>.845
    ground |= y>.765
    alpha=np.where(ground,.88*soft+.12*alpha,alpha)
    if name=='wide':
        edge=np.hypot((x-.047)/.841,(y-.582)/.417)
    else:
        edge=np.hypot(x/.939,(y-.59)/.471)
    # 柔和的裁剪范围避开玩偶和其他摆件。
    edge_fade=np.clip(1.42-edge,0,.5)*2
    a = np.where((y>.148)&(alpha<.984),alpha*edge_fade,alpha)
    mask = np.clip((a-.007)*1.012,0,1)
    image.putalpha(pil((mask*113).round()*255/113))
    webp(image,name+'-'+mode,91 if mode=='day' else 86)

def smile(name):
    full=Image.open(out/(name+'-day-smile.png'))
    if name=='wide':
        bounds=(.201,.355,.349,.55)
    else:
        bounds=(.168,.407,.322,.565)
    frame=full.crop(tuple(round(t*(full.width if i%2==0 else full.height)) for i,t in enumerate(bounds)))
    w,h=frame.size
    mask = Image.new('L',frame.size)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((10,10,w-10,h-10),radius=44,fill=255)
    frame.putalpha(mask.filter(ImageFilter.GaussianBlur(5)))
    webp(frame,name+'-smile',94)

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
    for name in ['wide','phone']:
        for mode in ['day','wish']:
            shape_layer(name,mode)
        smile(name)
    for name in ['title','happy','birthday','balloons-left','balloons-right','box','stamp','envelope']:
        im=Image.open(out/(name+'.png'))
        if name in ['envelope','stamp','box']:
            im=im.crop(im.getbbox())
        webp(im,name,91)
    flame()

if __name__=='__main__':
    main()

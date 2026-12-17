"""以玩偶的颈部为轴转头，耳朵跟随头部动作，最后眯眼微笑。"""
from math import radians, sin, pi
from pathlib import Path

from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter

# 每个机位只渲染头部的活动区域，坐标为左、上、右、下的百分比。
regions = {'wide': (11, 5, 38, 64), 'phone': (6, 12, 37, 66)}

def render_poses(actor, view):
    from studio import scene, render
    settings = scene.render
    left, top, right, bottom = regions[view]
    settings.use_border = True
    settings.use_crop_to_border = True
    settings.border_min_x, settings.border_max_x = left/100, right/100
    settings.border_min_y, settings.border_max_y = 1-bottom/100, 1-top/100
    settings.use_persistent_data = True
    head = next(c for c in actor.children if c.name == '团子脸')
    parts = head.children
    ears = sorted((e for e in parts if e.name.startswith('耳朵')), key=lambda o: o.location.x)
    base = [ear.rotation_euler.copy() for ear in ears]
    for i in range(16):
        t = i / 15
        tilt = 10.5 * t
        head.rotation_euler.y = radians(-6 + tilt)
        head.rotation_euler.x = radians(-8 - 3.4*sin(t*pi) + 5*t*t)
        head.rotation_euler.z = radians(2 - 6*t)
        head.location.x = .083 * t
        head.location.z = 2.072 + .039*sin(pi*t) - .056*t*t
        for sign, ear, rest in zip([-1,1], ears, base):
            ear.rotation_euler.y = rest.y + radians(sign * (9*sin(pi*t) - 6*t))
            ear.rotation_euler.x = rest.x + radians(7.2 * sin(pi*t) + 3.3*t*sign)
        for child in parts:
            if child.name.startswith('笑眼'):
                for item in child.children:
                    item.hide_render = i < 10
            if child.name.startswith('纽扣眼睛'):
                child.scale.z = {8: .82, 9: .44}.get(i, 1)
                for item in child.children:
                    item.hide_render = i >= 10
        render(f'{view}-turn-{i:02d}')

def pack(view):
    frames = [Image.open(Path('.work/out')/f'{view}-turn-{i:02d}.png') for i in range(16)]
    w,h = frames[0].size
    page = Image.new('RGBA', (4*w, 4*h))
    for i, frame in enumerate(frames):
        # 柔化地面，外圈只保留头部与身体交界处的绒毛。
        alpha = np.array(frame.getchannel('A'), dtype='f')
        x, y = np.arange(w)[None,:]/w, np.arange(h)[:,None]/h
        alpha = np.where((y>.84)&(alpha<245), gaussian_filter(alpha, 3), alpha)
        alpha *= np.clip((1-y)*19,0,1)*np.clip((1-x)*26,0,1)*np.clip(x*14,0,1)
        frame.putalpha(Image.fromarray(alpha.astype('uint8')))
        page.paste(frame, (w*(i%4), h*(i//4)))
    page.save(f'assets/{view}-turn.webp',quality=85,method=6)

if __name__ == '__main__':
    for name in regions:
        pack(name)

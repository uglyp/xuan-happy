"""为三只角色渲染独立帧。网页把每只玩偶放到自己的位置。"""
from math import pi, radians, sin
from pathlib import Path
import argparse

CLIPS = {
    'bunny': (4.94, 10),
    'melody': (4.99, -8),
    'kitty': (3.99, 4),
}
FRAME_COUNT = 16
COLUMNS = 4


def subtree(root):
    yield root
    for child in root.children:
        yield from subtree(child)


def child(root, name):
    return next(node for node in subtree(root) if node.name.startswith(name))


def turn(node, x=0, y=0, z=0):
    for i, degrees in enumerate((x,y,z)):
        node.rotation_euler[i] += radians(degrees)


def bunny_pose(toy, progress):
    arch = sin(pi*progress)
    squeeze = arch**1.15
    head = child(toy,'团子脸')
    turn(head, 8*squeeze, 11*squeeze, -9*squeeze)
    head.location.z -= .15*squeeze
    head.location.y -= .063*squeeze
    for i, ear in enumerate(node for node in head.children if node.name.startswith('耳朵')):
        flutter = sin(pi*max(0,progress-.05)) * sin(2*pi*progress)
        turn(ear, 10*squeeze+5*flutter, (-1)**i*(7*squeeze+13*flutter), -3*squeeze)
    for i, arm in enumerate(node for node in toy.children if node.name.startswith('抱抱的手')):
        arm.location.z += .112*squeeze
        arm.location.x += (-1)**i*.108*squeeze
        turn(arm,-10*squeeze,(-1)**i*11*squeeze)
    pillow = child(toy,'爱心抱枕')
    pillow.scale = (1-.14*squeeze,1+.095*squeeze,1+.057*squeeze)
    pillow.location.z += .103*squeeze
    for feature in head.children:
        if feature.name.startswith(('纽扣眼睛','笑眼')):
            for detail in feature.children:
                detail.hide_render = (squeeze > .76) == feature.name.startswith('纽扣眼睛')


def melody_pose(toy, progress):
    bow = sin(pi*progress)
    head = child(toy,'头巾')
    turn(head, 4*bow, -12*bow, 11*bow)
    head.location.x += .071*bow
    head.location.z -= .056*bow
    turn(child(toy,'左垂耳'),7*bow, 9*bow)
    turn(child(toy,'右垂耳'),-4*bow,-7*bow)
    turn(child(toy,'拿风车的手'),-15*bow, -12*bow, -9*bow)
    # 缓慢起步、快速转动，最后回到与静止帧一致的位置。
    turn(child(toy,'叶轮'),y=360*(progress-sin(2*pi*progress)/(2*pi)))


def kitty_pose(toy, progress):
    swell = sin(pi*progress)
    lifted = min(1, 1.75*swell)
    wave = sin(6*pi*progress)
    head = child(toy,'白猫')
    turn(head,-4*swell,-11*swell,5*swell)
    head.location.z += .039*swell
    for eye in (node for node in head.children if node.name.startswith('眼睛')):
        eye.scale.z *= 1-.82*max(0,1-abs(progress-.38)/.087)
    arm = child(toy,'挥手')
    turn(arm, 36*lifted, -(87+wave*23)*lifted, -5*lifted)
    arm.location.y -= .16*lifted


def render_clip(name, draft):
    from studio import render, scene, studio
    from friends import MODELS
    span, angle = CLIPS[name]
    studio(span,span,span*.925)
    toy = MODELS[name]()
    turn(toy,z=angle)
    baseline = [(node,node.matrix_basis.copy()) for node in subtree(toy)]
    scene.render.use_persistent_data = not draft
    action = {'bunny': bunny_pose, 'melody': melody_pose, 'kitty': kitty_pose}[name]
    for i in ([0, 7] if draft else range(FRAME_COUNT)):
        for node, matrix in baseline:
            node.matrix_basis = matrix
        action(toy,i/(FRAME_COUNT-1))
        render(f'{name}-{i:02d}')


def pack(name, directory):
    from PIL import Image
    frames = [Image.open(directory/f'{name}-{i:02d}.png').convert('RGBA')
              for i in range(FRAME_COUNT)]
    width, height = frames[0].size
    assert all(frame.size == (width,height) for frame in frames)
    sheet = Image.new('RGBA', (COLUMNS*width,COLUMNS*height))
    for i, frame in enumerate(frames):
        sheet.paste(frame, ((i%COLUMNS)*width,(i//COLUMNS)*height))
    sheet.save(f'assets/{name}-motion.webp',quality=85,method=6)
    frames[0].save(f'assets/{name}-still.webp',quality=92,method=6)
    portrait = frames[0].crop(frames[0].getbbox())
    portrait.thumbnail((418,458),Image.Resampling.LANCZOS)
    portrait.save(f'assets/{name}.webp',quality=91,method=6)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('friend', choices=CLIPS)
    parser.add_argument('--draft', action='store_true')
    parser.add_argument('--pack', type=Path, metavar='FRAMES')
    args = parser.parse_args()
    if args.pack:
        pack(args.friend,args.pack)
    else:
        render_clip(args.friend,args.draft)

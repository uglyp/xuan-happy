"""生日舞台共用的正交相机、灯光与造型工具。"""
import os
import sys
import math
from pathlib import Path
from math import cos, sin, pi, tau, sqrt, radians, exp
import random

import bpy
import numpy as np
from mathutils import Vector, Euler, Matrix

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
mobile = 'phone' in sys.argv
night = 'night' in sys.argv
quality = int(os.getenv('SAMPLES', '5'))
scale = int(os.getenv('SCALE', '88'))
directory = Path(os.getenv('OUTPUT', '.work/out'))
directory.mkdir(exist_ok=True, parents=True)
rng = random.Random(1808)

def color(hex_value):
    if not isinstance(hex_value, str):
        return (*hex_value[:3], 1.)
    rgb = tuple(int(hex_value[i:i+2], 16) / 255 for i in range(0, 6, 2))
    return (*(v / 12.92 if v < .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb), 1.)

def create(name, data, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = loc
    obj.rotation_euler = [radians(a) for a in rot]
    return obj

def group(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), size=1):
    node = create(name, None, parent, loc, rot)
    node.scale = (size,) * 3
    return node

def studio(width, height, up, angle=11, light='day', shift=0):
    scene.render.engine = 'CYCLES'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        if not os.getenv('CPU'):
            prefs.compute_device_type = 'METAL'
            prefs.get_devices()
            for device in prefs.devices:
                device.use = device.type == 'METAL'
            scene.cycles.device = 'GPU'
    except (TypeError, KeyError):
        scene.cycles.device = 'CPU'
    scene.cycles.samples = quality
    scene.cycles.use_denoising = not os.getenv('NO_DENOISE')
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .035
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.sample_clamp_indirect = 3
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.render.resolution_x = round(width * scale)
    scene.render.resolution_y = round(height * scale)
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'Khronos PBR Neutral'
    scene.view_settings.exposure = .05
    camera = bpy.data.cameras.new('镜头')
    camera.type = 'ORTHO'
    camera.ortho_scale = max(width, height)
    angle_r = radians(angle)
    offset = up - height / 2
    scene.camera = create('相机', camera, None, (shift, -24*cos(angle_r)+offset*sin(angle_r),
                                                24*sin(angle_r)+offset*cos(angle_r)), (90-angle,0,0))
    scene.world = bpy.data.worlds.new('天光')
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = color('fff6ff' if not night else 'ae86cf')
    bg.inputs['Strength'].default_value = .40 if not night else .11
    if light == 'day':
        area('柔光', (-5, -4.8, 9), (0,0,1), 'fff6ee', 930, 6)
        area('补光', (5,-4,5), (0,0,1.6), 'ffe7f5', 350, 6)
        area('逆光', (3,4.4,6.5), (0,0,1.3), 'fff1d8', 1040, 5)
        area('眼神光', (-2,-8,5.7), (-1,0,1.9), 'fff0eb', 130, 2.5, 1.5)
    elif light == 'night':
        area('星光', (-4,-4,7), (0,0,1), 'b289ed', 190, 6)
        area('月光', (2,4.4,6), (0,0,1.7), 'ffd5dc', 375, 5)
        area('反光', (1,-6,2), (0,0,1.6), 'ff95aa', 58, 5.5)
        area('侧光', (-6,2,4.5), (-1,0,1.6), 'ff79bb', 160, 4.5)

def area(name, loc, target, tint, energy, width, height=None):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.shape = 'DISK' if height is None else 'RECTANGLE'
    data.size = width
    if height is not None:
        data.size_y = height
    data.color = color(tint)[:3]
    obj = create(name, data, None, loc)
    obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return obj

def lamp(loc, energy, tint, radius, parent=None):
    data = bpy.data.lights.new('小灯', 'POINT')
    data.energy = energy
    data.shadow_soft_size = radius
    data.color = color(tint)[:3]
    return create('小灯', data, parent, loc)

def render(name):
    scene.render.filepath = str((directory / (name+'.png')).absolute())
    print('正在渲染', name, len(bpy.data.objects), flush=True)
    bpy.ops.render.render(write_still=True)

def material(tint, rough=.4, metal=0, gloss=0, sss=0, bump=0, shine=0, cloth=0, name=None):
    mat = bpy.data.materials.new(name or str(tint))
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get('Principled BSDF')
    b = bsdf.inputs
    b['Base Color'].default_value = color(tint)
    b['Roughness'].default_value = rough
    b['Metallic'].default_value = metal
    b['Coat Weight'].default_value = gloss
    b['Coat Roughness'].default_value = .2
    b['Sheen Weight'].default_value = cloth
    b['Sheen Roughness'].default_value = .52
    if sss:
        b['Subsurface Weight'].default_value = sss
        b['Subsurface Scale'].default_value = .08
        b['Subsurface Radius'].default_value = (1,.46,.36)
    if shine:
        b['Emission Color'].default_value = color(tint)
        b['Emission Strength'].default_value = shine
    if bump:
        texcoord = tree.nodes.new('ShaderNodeTexCoord')
        noise = tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 73
        noise.inputs['Detail'].default_value = 3.5
        noise.inputs['Roughness'].default_value = .72
        bumpmap = tree.nodes.new('ShaderNodeBump')
        bumpmap.inputs['Strength'].default_value = bump
        bumpmap.inputs['Distance'].default_value = .009
        tree.links.new(texcoord.outputs['Object'], noise.inputs[0])
        tree.links.new(noise.outputs['Fac'], bumpmap.inputs['Height'])
        tree.links.new(bumpmap.outputs[0], b['Normal'])
    return mat

def mesh(name, verts, faces, mat=None, parent=None, loc=(0,0,0), rot=(0,0,0), smooth=True):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    if mat is not None:
        data.materials.append(mat)
    if smooth:
        data.polygons.foreach_set('use_smooth', np.ones(len(data.polygons), dtype=bool))
    return create(name, data, parent, loc, rot)

def surface(name, rings, mat, parent=None, loc=(0,0,0), rot=(0,0,0), closed=True, caps=True, invert=False):
    n = len(rings[0])
    m = len(rings)
    verts = [v for row in rings for v in row]
    faces = []
    for i in range(m-1):
        for j in range(n if closed else n-1):
            a = i*n+j
            b = i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    if closed and caps:
        faces += [tuple(range(n-1,-1,-1)), tuple(range((m-1)*n,m*n))]
    if invert:
        faces = [f[::-1] for f in faces]
    return mesh(name, verts, faces, mat, parent, loc, rot)

def lathe(name, profile, mat, parent=None, loc=(0,0,0), rot=(0,0,0), n=96):
    return surface(name, [[(r*cos(t),r*sin(t),z) for t in angles(n)] for r,z in profile],mat,parent,loc,rot)

def angles(n):
    return (j*tau/n for j in range(n))

def ball(parent, loc, radii, mat, rot=(0,0,0), n=32, power=1, skew=0, name='糖珠'):
    rx,ry,rz = (radii,)*3 if isinstance(radii,(int,float)) else radii
    k = max(n//2,10)
    rings = []
    for i in range(k+1):
        phi = (i/k-.5)*(pi-.0005)
        r = cos(phi)**power * (1+skew*sin(phi))
        z = math.copysign(abs(sin(phi))**power,sin(phi))
        rings.append([(rx*r*cos(t),ry*r*sin(t),rz*z) for t in angles(n)])
    return surface(name,rings,mat,parent,loc,rot)

def box(parent, loc, sizes, mat, bevel=.04, rot=(0,0,0), name='盒子'):
    x,y,z = (s/2 for s in sizes)
    verts = [(a*x,b*y,c*z) for c in (-1,1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    obj = mesh(name,verts,faces,mat,parent,loc,rot)
    mod = obj.modifiers.new('圆角','BEVEL')
    mod.width = bevel
    mod.segments = 6
    mod.harden_normals = True
    obj.modifiers.new('高光','WEIGHTED_NORMAL')
    return obj

def cord(parent, points, thickness, mat, smooth=True, closed=False, name='丝线'):
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = thickness
    curve.bevel_resolution = 4
    curve.resolution_u = 12
    curve.use_fill_caps = True
    sp = curve.splines.new('BEZIER' if smooth else 'POLY')
    sp.use_cyclic_u = closed
    if smooth:
        sp.bezier_points.add(len(points)-1)
        for b,p in zip(sp.bezier_points,points):
            b.co = p
            b.handle_left_type = 'AUTO'
            b.handle_right_type = 'AUTO'
    else:
        sp.points.add(len(points)-1)
        for b,p in zip(sp.points,points):
            b.co = (*p,1)
    curve.materials.append(mat)
    return create(name,curve,parent)

def ring(parent, loc, radius, thickness, mat, rot=(0,0,0)):
    circle = cord(parent,[(radius*cos(t),radius*sin(t),0) for t in angles(96)],thickness,mat,False,True)
    circle.location = loc
    circle.rotation_euler = [radians(a) for a in rot]
    return circle

def heart(parent, loc, size, mat, rot=(0,0,0), depth=.6, name='爱心'):
    w = size/2
    rings = []
    from scipy.ndimage import gaussian_filter1d
    shape = [(sin(th)**3, (13*cos(th)-5*cos(2*th)-2*cos(3*th)-cos(4*th)+2.45)/16) for th in angles(96)]
    outline = gaussian_filter1d(shape, 2.8, axis=0, mode='wrap') * 1.05
    for k in range(49):
        v = (k/48-.5)*(pi-.0003)
        r = cos(v)
        row = []
        for x,z in outline:
            row.append((x*w*r,-w*depth*sin(v),z*w*r + w*.06*(1-r)))
        rings.append(row[::-1])
    return surface(name,rings,mat,parent,loc,rot)

def star(parent, loc, size, mat, rot=(0,0,0), depth=.55, name='星星'):
    from scipy.interpolate import CubicSpline
    points = [((.52 if i%2==0 else .31)*cos(t),(.52 if i%2==0 else .31)*sin(t)) for i,t in enumerate(angles(10))]
    spline = CubicSpline(range(11),points+points[:1],bc_type='periodic')
    outline = [(b,a) for a,b in spline(np.linspace(0,10,100,endpoint=False))]
    from scipy.ndimage import gaussian_filter1d
    outline = gaussian_filter1d(outline, 2.8, axis=0, mode='wrap') * 1.08
    rings = []
    for k in range(33):
        v = (k/32-.5)*(pi-.0004)
        r = cos(v)**.68
        row = [(size*x*r,-size*.5*depth*math.copysign(abs(sin(v))**.86,sin(v)),size*z*r) for x,z in outline]
        rings.append(row[::-1])
    return surface(name,rings,mat,parent,loc,rot)

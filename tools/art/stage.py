"""桌面和手机各用一个机位，为动画保留净空。"""
from studio import *
import cake
import bunny
import party

def floor_falloff(floor):
    # 用相机射线上的透明度把地面羽化进背景，保留原来的漫反射与接触阴影。
    tree = floor.node_tree
    coord = tree.nodes.new('ShaderNodeTexCoord')
    split = tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(coord.outputs['Object'],split.inputs[0])
    masks = []
    for index, start, end in [(1,2.19,6.94),(1,-2.86,-6.2),(0,4.0 if mobile else 5.37,4.96 if mobile else 6.96),
                              (0,-3.8 if mobile else -4.96,-4.96 if mobile else -6.96)]:
        mask = tree.nodes.new('ShaderNodeMapRange')
        mask.interpolation_type = 'SMOOTHERSTEP'
        tree.links.new(split.outputs[index],mask.inputs['Value'])
        mask.inputs['From Min'].default_value=start
        mask.inputs['From Max'].default_value=end
        masks.append(mask.outputs[0])
    while len(masks)>1:
        op = tree.nodes.new('ShaderNodeMath')
        op.operation='MAXIMUM'
        tree.links.new(masks.pop(),op.inputs[0])
        tree.links.new(masks.pop(),op.inputs[1])
        masks.append(op.outputs[0])
    alpha = tree.nodes.new('ShaderNodeMath')
    alpha.operation='SUBTRACT'
    alpha.inputs[0].default_value=1
    tree.links.new(masks[0],alpha.inputs[1])
    tree.links.new(alpha.outputs[0],tree.nodes.get('Principled BSDF').inputs['Alpha'])

def assemble():
    layer = 'phone' if mobile else 'wide'
    mood = 'wish' if night else 'day'
    studio(10 if mobile else 14,6.3,4.97,11,'night' if night else 'day')
    dessert = cake.cake()
    actor = bunny.rabbit()
    actor.rotation_euler.z=radians(12)
    if not mobile:
        actor.location=(-3.309,.276,0)
        party.gift((3.32,.022,.002),1.067,-13,party.lavender,party.lilac,party.silk)
        party.gift((4.664,.69,.002),.702,14,party.pomelo,party.melon,party.linen,False)
        star(None,(2.571,-1.288,.424),.961,party.yolk,(8,-14,-10))
        heart(None,(4.511,-.558,.307),.741,party.sugar,(6,17,11))
        star(None,(-4.547,-.713,.277),.628,party.yolk,(-8,20,-5))
    else:
        actor.location=(-2.52,.669,.0)
        actor.rotation_euler.z = radians(3)
        dessert.location=(.105,-.266,0)
        actor.scale=(.892,)*3
        party.gift((2.804,.509,0),.91,-11,party.lavender,party.lilac,party.silk)
        star(None,(2.652,-.955,.432),.977,party.yolk,(11,-15,-11))
        heart(None,(-2.784,-.713,.269),.651,party.candy,(0,-16,-9))
    if 'solo' not in sys.argv:
        extra = 1 if not mobile else .49
        accents = [
            (-2.697-extra,-1.45,.133,party.vanilla),(-2.442-extra,-1.321,.096,party.lilac),
            (-1.939,-1.751,.121,party.sugar),(-1.711,-1.984,.055,party.gold),
            (2.43+extra,-1.175,.188,party.sugar),(2.789+extra,-1.079,.093,party.linen),
            (1.89,-2.087,.099,party.glitter),(2.029,-2.04,.038,party.candy)
        ]
        for x,y,r,m in accents:
            ball(None,(x,y,r),(r,r,r),m,n=32)
        # 在雾气中只保留接触位置的地面与投影。
        floor = material('ffdfdf',.788,bump=.122)
        floor_falloff(floor)
        mesh('绒毯',[(-14,-9,-.006),(14,-9,-.006),(14,9,-.006),(-14,9,-.006)],[(0,1,2,3)],floor)
    if night:
        area('烛光漫反射',(-.48,-2.05,3.94),(0,0,1.2),'ffb563',88,2.5)
        lamp((-1.68,-1.05,3.47),26,'ffb950',.54)
    if 'motion' in sys.argv:
        from motion import render_poses
        render_poses(actor, layer)
        return
    render(layer+'-'+mood + ('-smile' if 'smile' in sys.argv else ''))

if __name__=='__main__':
    assemble()

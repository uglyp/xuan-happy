"""横竖屏的蛋糕和礼盒。玩偶另拍，布景地面在网页绘制。"""
from studio import *
from bpy_extras.object_utils import world_to_camera_view
import cake
import party

def assemble():
    view = 'phone' if mobile else 'wide'
    mood = 'wish' if night else 'day'
    studio(10 if mobile else 14, 7.2 if mobile else 6.3, 5.70 if mobile else 4.97,
           11, 'night' if night else 'day')
    dessert = cake.cake()
    if mobile:
        dessert.location.y = -.45
        dessert.scale = (.925,)*3

    gift_x = -3.77 if mobile else -5.28
    gift_y = -1.89 if mobile else -2.07
    party.gift((gift_x,gift_y,0), .49 if mobile else .613, 12, party.lavender,party.lilac,party.silk)
    left = 2.56 if mobile else 3.23
    star(None,(left,-1.92,.257),.615,party.yolk,(8,10,14))
    heart(None,(-left,-1.99,.197),.468,party.sugar,(7,16,8))
    accents = [
        (-left+.37,-1.68,.105,party.lilac),(-left-.36,-1.59,.087,party.vanilla),
        (-1.62,-2.05,.077,party.gold),(-1.83,-2.19,.14,party.sugar),
        (1.98,-2.06,.093,party.linen),(2.15,-1.94,.122,party.sugar),
        (gift_x+.66,gift_y-.27,.129,party.candy),(gift_x-.56,gift_y-.34,.089,party.lilac)
    ]
    for x,y,r,mat in accents:
        ball(None,(x,y,r),(r,r,r),mat,n=28)
    if night:
        area('烛光漫反射',(-.48,-2.05,3.94),(0,0,1.2),'ffb563',88,2.5)
        lamp((-1.68,-1.05,3.47),26,'ffb950',.54)
        area('礼盒暖光',(3.1,-3.87,3.66),(3.3,0,1.69),'ffc2a0',42,3.5)
    bpy.context.view_layer.update()
    labels = {'1 芯':(-.363,-.08,3.522),'8 芯':(.411,-.08,3.522),'铭牌':(0,-2.073,.963)}
    for name, point in labels.items():
        projected = world_to_camera_view(scene, scene.camera, dessert.matrix_world @ Vector(point))
        print(f'{view} {name}: {projected.x:.4%}, {1-projected.y:.4%}',flush=True)
    render(view+'-'+mood)


if __name__=='__main__':
    assemble()

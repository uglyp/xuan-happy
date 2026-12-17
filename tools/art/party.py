"""礼物、糖果与背景气球。"""
from studio import *
from scipy.interpolate import CubicSpline

candy = material('f95487',.24,.24,.38)
sugar = material('ff88af',.26,.16,.36)
silk = material('ff467f',.28,.22,.31,cloth=.12)
vanilla = material('ffedbb',.31,.23,.34)
lavender = material('c49cec',.38,.04,.11,bump=.093)
lilac = material('d2aff4',.37,.07,.09,bump=.08)
pomelo = material('ffbc78',.36,bump=.15)
melon = material('ffcd95',.36,bump=.09)
linen = material('fff2de',.44,sss=.062)
gold = material('ffbf34',.2,.49,.43)
yolk = material('ffcf4c',.32,.27,.32)
glitter = material('fff1c9',.22,.52,.36)
stitch = material('ffddce',.41)
sky = material('aadaf7',.32,.11,.32)

def band(parent, path, mat, width, ang, closed=False, thickness=.022):
    count = len(path)
    interp = CubicSpline(range(count),path,bc_type='periodic' if closed else 'natural')
    turns = CubicSpline(range(count),np.deg2rad(ang))
    ribbon = []
    for k in np.linspace(0,count-1,count*8):
        center = Vector(interp(k))
        tangent = Vector(interp(k,1)).normalized()
        phase = turns(k)
        height = Vector((0,1,0))
        side = (height - tangent*tangent.dot(height)).normalized()
        normal = tangent.cross(side).normalized()
        r = cos(phase)*side+sin(phase)*normal
        u = -sin(phase)*side+cos(phase)*normal
        ribbon.append([center+r*t*.5*width+u*(.012*(1-t*t)+.013*cos(t*pi)) for t in np.linspace(-1,1,13)])
    obj = surface('绸缎',ribbon,mat,parent,closed=False)
    mod = obj.modifiers.new('缎带厚度','SOLIDIFY')
    mod.thickness = thickness
    mod = obj.modifiers.new('缎带边缘','BEVEL')
    mod.segments = 3
    mod.width = thickness*.47
    return obj

def tied(parent,mat):
    for side in [-1,1]:
        bow = group('礼结',parent=parent,rot=(0,0,9 if side>0 else -9))
        pts = [(.03,.00,.102),(.28,-.006,.375),(.63,.016,.543),(.839,.076,.433),
               (.812,.04,.247),(.587,-.02,.144),(.274,-.06,.094),(.03,0,.102)]
        band(bow,[(x*side,y,z) for x,y,z in pts],mat,.36,[-38*side,-22*side,-7,8,11,2,18*side,25*side],thickness=.033)
    ball(parent,(0,-.046,.185),(.202,.226,.16),mat,(0,0,5),power=.47,n=52)
    band(parent,[(-.025,0,.131),(-.25,-.17,.167),(-.449,-.427,.105),(-.596,-.765,.082),
                   (-.633,-.916,.008),(-.65,-.981,-.24),(-.76,-1.013,-.431)],
                   mat,.294,[-20,-13,-2,39,76,89,87],thickness=.026)
    band(parent,[(.056,0,.114),(.267,-.224,.233),(.476,-.568,.182),(.63,-.803,.098),
                   (.67,-.929,-.039),(.69,-.988,-.328),(.785,-1.077,-.506)],
                   mat,.284,[2,4,-22,-62,-86,-116,-144],thickness=.026)

def gift(loc,size,rotation,body,top,wrap,polka=True):
    boxset = group('生日礼物',loc,rot=(0,0,rotation),size=size)
    bottom = group('盒身',parent=boxset)
    lid = group('盒盖',(0,0,1.275),boxset)
    box(bottom,(0,0,.663),(1.798,1.672,1.326),body,.089)
    box(lid,(0,0,.16),(1.92,1.775,.367),top,.071)
    for j in [-1,1]:
        box(bottom,(0,j*.838,.637),(.32,.019,1.261),wrap,.009)
        box(lid,(0,j*.89,.158),(.337,.023,.332),wrap,.009)
        box(bottom,(j*.903,0,.637),(.018,.324,1.261),wrap,.008)
        box(lid,(j*.962,0,.158),(.016,.332,.332),wrap,.008)
    box(lid,(0,0,.337),(1.931,.333,.047),wrap,.021)
    box(lid,(0,0,.346),(.338,1.79,.041),wrap,.017)
    knot = group('蝴蝶结',(0,0,.342),lid)
    tied(knot,wrap)
    if polka:
        for i in range(4):
            for j in range(-3,4):
                dx = j*.227+.067*(-1)**i
                if abs(dx)<.215:
                    continue
                ball(bottom,(dx,-.837,.17+.263*i),(.037,.007,.037),linen,n=12)
                ball(bottom,(-.898,dx,.17+.263*i),(.007,.037,.037),linen,n=12)
    tag = group('挂牌',(.212,-.939,1.244),lid.parent,(0,16,0))
    cord(tag,[(-.221,.057,.369),(-.082,.02,.182),(0,.01,.03)],.014,gold)
    heart(tag,(0,0,0),.379,vanilla,depth=.25)
    heart(tag,(0,-.052,.006),.224,candy,depth=.26)
    return boxset

def balloon(parent,loc,width,form,mat,angle=0,lean=0):
    obj = group('气球',loc,parent,rot=(0,angle,lean),size=width)
    if form == 'heart':
        heart(obj,(0,0,0),1,mat,depth=.68)
        z = -.398
    elif form == 'star':
        star(obj,(0,0,0),1,mat,depth=.54)
        z = -.311
    else:
        ball(obj,(0,0,0),(.48,.48,.589),mat,n=80,skew=.16)
        z = -.571
    lathe('气嘴',[(.045,z-.092),(.046,z-.081),(.02,z-.048),(.019,z-.021),(.026,z),(.049,z+.044)],mat,obj,n=32)
    ring(obj,(0,0,z-.041),.021,.008,glitter)
    return obj,Vector((0,0,z-.048))

def strand(parent, loc, size, form, mat, angle, lean, target):
    obj,v = balloon(parent,loc,size,form,mat,angle,lean)
    origin = Vector(loc)+obj.rotation_euler.to_matrix()@(v*size)
    dest = Vector(target)
    delta = dest-origin
    cord(parent,[origin,origin+.13*delta+Vector((-.095,0,-.053)),
               origin+.45*delta+Vector((.146,.1,-.189)),origin+.757*delta+Vector((-.085,0,0)),dest],.0095,glitter)
    return obj

def bunch(which):
    if which == 'left':
        target = (.594,-.15,-2.59)
        strand(None,(-.665,.594,.11),1.279,'oval',lavender,-22,0,target)
        strand(None,(.695,.695,.399),1.12,'oval',vanilla,13,0,target)
        strand(None,(-.078,-.323,.976),1.938,'heart',candy,-12,-9,target)
        strand(None,(.467,-.614,-.138),.923,'star',gold,17,-10,target)
    else:
        target = (-.726,-.25,-2.77)
        strand(None,(-.765,.636,.299),1.526,'oval',vanilla,-12,0,target)
        strand(None,(.646,.671,-.136),1.463,'oval',lilac,21,0,target)
        strand(None,(.43,0,1.167),1.521,'star',gold,16,11,target)
        strand(None,(-.164,-.63,.015),1.567,'heart',sugar,9,14,target)
    from bunny import bow
    bow(None,target,silk,.348,(0,-11 if which=='left' else 9,0))
    for sign in [-1,1]:
        cord(None,[target,Vector(target)+Vector((.09*sign,.028,-.138)),Vector(target)+Vector((.162*sign,.074,-.299)),
                 Vector(target)+Vector((.084*sign,.074,-.536))],.016,silk)
    render('balloons-'+which)

if __name__ == '__main__':
    studio(3.4,5.6,2.2,6,'day')
    bunch(sys.argv[1])

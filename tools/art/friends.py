"""根据生日礼物的参考图塑造绒毛玩偶，手、耳朵和风车可单独活动。"""
from studio import *
import bunny
import cake

plush = material('fff9ee', .67, cloth=.29, bump=.42)
pink = material('f67cac', .56, cloth=.29, bump=.37)
pink_fuzz = material('ff97bc', .66, cloth=.23)
rose = material('e84071', .38, gloss=.16, cloth=.14)
satin = material('fff8f4', .36, gloss=.23, cloth=.17)
skirt = material('f292ad', .53, cloth=.26, bump=.42)
lace = material('ffdeea', .64, cloth=.27)
ink = material('31202b', .32, cloth=.12)
custard = material('ffc155', .34, gloss=.16)
cheeks = material('f690aa', .62, cloth=.24)
petal = material('ffc2d9', .32, gloss=.28)
pearl = material('fff0fa', .34, gloss=.35)
straw = material('c37a96', .46)


def cotton(parent, loc, radii, rotation=(0,0,0), hood=False, **shape):
    piece = ball(parent, loc, radii, pink if hood else plush, rotation, n=72, **shape)
    bunny.cover(piece, pink_fuzz if hood else plush, .031 if hood else .025, 3400)
    return piece


def features(head, width, depth, height, spacing, level, cat=False):
    def front(horizontal, vertical, lift=.024):
        distance = depth*sqrt(1-(horizontal/width)**2-(vertical/height)**2)
        return horizontal, -distance-lift, vertical

    for side in (-1,1):
        eye = group('眼睛', front(spacing*side,level), head, (0,0,side*16))
        ball(eye, (0,0,0), (.077,.048,.115), ink)
        if cat:
            for offset in (-1,0,1):
                z = level + offset*.142 + .006
                start = front(side*1.015,z,.061)
                middle = (side*1.234, -.46, z+offset*.062)
                end = (side*(1.52-.051*(1-abs(offset))), -.314, z+offset*.145)
                cord(head, [start,middle,end], .025, ink)
                ball(head, end, .023, ink, n=20)
        else:
            ball(eye, (-.022,-.047,.043), .018, bunny.catchlight)
            ball(head, front(side*.65,-.168,.024), (.138,.024,.077), cheeks, (0,0,side*26))
    ball(head, front(0,level-.113,.04), (.107,.062,.067), custard, n=48)
    if not cat:
        smile = [front(t,level-.257+.061*(t/.122)**2,.035)
                 for t in np.linspace(-.122,.122,9)]
        cord(head, smile, .018, ink)
        for point in [smile[0], smile[-1]]:
            ball(head, point, .017, ink, n=18)


def dress(parent, fabric, hem):
    # 稍微起伏的裙摆，两层布料在底缘露出一圈浅色滚边。
    def ruffles(profile, material, label):
        rings = []
        for radius, z, amplitude in profile:
            row = []
            for angle in angles(128):
                wave = sin(8*angle+.73) + .29*sin(16*angle+.3)
                r = radius + amplitude*wave
                row.append((r*cos(angle), .72*r*sin(angle), z + .26*amplitude*wave))
            rings.append(row)
        return surface(label,rings,material,parent)
    ruffles([(.002,.368,0),(.681,.381,.043),(.734,.417,.061),
             (.733,.47,.057),(.62,.74,.019),(.57,1.093,.008),(.41,1.234,0),
             (.001,1.243,0)],fabric,'连衣裙')
    ruffles([(.671,.366,.04),(.73,.392,.06),(.741,.419,.061),
             (.731,.442,.06),(.702,.45,.05)],hem,'裙摆滚边')


def collar(parent):
    for side in (-1,1):
        ball(parent,(.18*side,-.543,1.035),(.232,.104,.115),
             satin,(-9,-side*18,side*12),n=48)
    ball(parent,(0,-.633,.963),(.067,.028,.067),custard,n=32)


def windmill(parent):
    base = group('风车杆', (1.0,-.58,.535), parent, (4,19,3))
    cord(base, [(0,0,-.1),(0,0,1.253)], .038, straw, smooth=False)
    cord(base, [(0,-.032,-.08),(0,-.032,1.22)], .013, lace, smooth=False)
    rotor = group('叶轮',(0,-.039,1.253),base,(0,-8,-5))
    # 四面折纸都沿轮轴往同一方向卷起，转起来保留纸面的明暗。
    for j in range(4):
        blade = group('折纸叶片',parent=rotor,rot=(0,90*j,0))
        rings = []
        for t in np.linspace(0,1,25):
            r = .045+.603*t
            w = (.04+.30*sin(pi*t**1.35)**.72) * (1-.05*t)
            rings.append([(w*u+.19*t*t,-.07*sin(pi*t)-.25*t*u*(1-.34*t),
                           r-.20*t*t*u*u) for u in np.linspace(-.9,1,19)])
        paper = surface('花边折纸',rings,petal if j%2 else pearl,blade,closed=False)
        thickness = paper.modifiers.new('纸边','SOLIDIFY')
        thickness.thickness = .021
        bevel = paper.modifiers.new('纸角','BEVEL')
        bevel.width = .012
        bevel.segments = 3
    ball(rotor,(0,-.065,0),(.114,.073,.112),rose,n=48)
    ball(rotor,(-.018,-.133,.019),(.048,.014,.047),pearl,n=32)
    return base


def melody():
    doll = group('美乐蒂')
    for side in (-1,1):
        cotton(doll, (side*.40,-.344,.213), (.307,.355,.227), (5,0,side*21))
    dress(doll, pink, lace)
    collar(doll)
    sleepy_ear = group('左垂耳',(-.882,.064,.414),rot=(0,16,-5))
    other_ear = group('右垂耳',(.899,.064,.432),rot=(0,-19,6))
    for ear, side in [(sleepy_ear,-1),(other_ear,1)]:
        cotton(ear, (side*.380,-.05,-.128), (.47,.304,.379), (0,side*49,0), True)
        cotton(ear, (side*.574,-.069,-.473), (.31,.29,.535), (-5,-side*36,7), True)
    head = group('头巾', (0,0,1.874), doll, (-9,3,-7))
    for ear in (sleepy_ear, other_ear):
        ear.parent = head
    cotton(head, (0,0,0), (1.17,.865,.884), hood=True, power=.91, skew=-.091)
    patch = group('脸', (0,-.411,-.143), head)
    cotton(patch, (0,0,0), (.996,.515,.606), power=.94)
    features(patch, .996,.515,.606,.437,.024)
    bow = bunny.bow(head, (-.143,-.503,.763), satin, 1.29, (1,-11,-4))
    ball(bow,(0,-.183,.008),(.098,.039,.102),petal,n=40)
    ball(bow,(-.017,-.221,.029),(.024,.011,.028),pearl,n=20)

    cotton(doll, (-.659,-.419,.78), (.243,.235,.321), (-23,-26,-20))
    wrist = group('拿风车的手',(.617,-.46,.867),doll)
    spindle = windmill(wrist)
    spindle.location = (.347,-.204,-.417)
    cotton(wrist, (.312,-.196,-.077), (.218,.185,.229), (0,-23,0))
    return doll


def kitty():
    doll = group('Hello Kitty')
    for side in (-1,1):
        cotton(doll,(side*.375,-.267,.233),(.337,.375,.249),(0,0,side*18))
    dress(doll, skirt, lace)
    collar(doll)
    heart(doll,(.064,-.495,.631),.275,rose,(-11,-7,0),depth=.26,name='裙上的心')
    head = group('白猫', (0,0,1.837), doll, (-9,-4,3))
    for side in (-1,1):
        cotton(head, (side*.805,.024,.497), (.304,.301,.431),
               (0,side*25,0),power=.83,skew=-.63)
    cotton(head, (0,0,0), (1.22,.775,.779), power=.84, skew=-.046)
    features(head,1.22,.775,.779,.507,-.11,True)
    bow = bunny.bow(head, (.751,-.484,.598), rose, 1.035, (-2,22,10))
    ball(bow,(0,-.095,.02),(.137,.109,.147),rose,n=56)
    cotton(doll, (-.647,-.286,.834), (.244,.23,.317), (-17,-25,-8))
    shoulder = group('挥手',(.651,-.323,.997),doll,(3,6,0))
    cotton(shoulder,(.128,-.033,-.188),(.227,.21,.345),(-15,-29,-7))
    cotton(shoulder,(.253,-.058,-.405),(.208,.189,.213),(-9,-29,0))
    return doll


MODELS = {'bunny': bunny.rabbit, 'melody': melody, 'kitty': kitty}

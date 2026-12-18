"""奶油、草莓、装饰与两支有灯芯的数字蜡烛。"""
from studio import *
from shapely import Point, LineString, constrained_delaunay_triangles, orient_polygons

cream = material('fff6df',.38,sss=.28,bump=.08)
ivory = material('fffaf3',.33,gloss=.12,sss=.21)
icing = material('ff92b4',.46,sss=.23,bump=.2)
jam = material('e61536',.304,gloss=.32,sss=.21,bump=.09)
seed = material('ffdc8c',.37,sss=.09)
leaf = material('81b657',.45,sss=.18)
tip = material('bed759',.53,sss=.1)
gold = material('ffc362',.22,.53,.26)
pink = material('fc4477',.3,.07,.42,sss=.1)
pale = material('ffced5',.32,sss=.19)
ruby = material('cd2549',.27,.19,.4)
pearl = material('fff8ec',.23,.34,.49)
plate = material('fff4ec',.24,.05,.39)
base = material('ffc5d1',.28,.19,.32)
wax = material('ff779a',.32,sss=.23)
face = material('ff4776',.34,gloss=.16,sss=.14)
twine = material('50242b',.65)
wick = material('ff8c33',.4,shine=2.5)

def copy_tree(root, parent):
    obj = root.copy()
    obj.parent = parent
    scene.collection.objects.link(obj)
    for ch in root.children:
        copy_tree(ch,obj)
    return obj

def berry(parent):
    obj = group('草莓',parent=parent)
    pits = []
    for i,(z,n) in enumerate([(-.74,9),(-.46,11),(-.16,11),(.14,10),(.44,9),(.7,7),(.9,4)]):
        for theta in angles(n):
            t = theta + i*.81 + rng.uniform(-.09,.09)
            h = z+rng.uniform(-.04,.04)
            pits.append((t,h))
    def radius(h):
        return .298*(1-h*.26)*(1-h*h)**.49
    for t,h in pits:
        r = radius(h)-.012
        grain = ball(obj,(r*cos(t),r*sin(t),.31+.386*h),(.009,.012,.02),seed,n=12)
        grain.rotation_euler = (0,math.atan2(radius(h+.001)-radius(h-.001),.000772),t)
    rings = []
    for i in range(86):
        h = sin((i/85-.5)*(pi-.003))
        a = np.arange(144) * tau/144
        u = radius(h)
        r = np.full(144,u)
        for t,hz in pits:
            if abs(h-hz)>.23:
                continue
            dist = ((np.cos(t-a)-1)*(-2)*u**2/.021**2+((hz-h)*.44/.034)**2)
            r -= .020*np.exp(-dist*.55)
        rings.append(list(zip(r*np.cos(a),r*np.sin(a),[.31+.386*h]*len(a))))
    surface('果肉',rings,jam,obj)
    # 果蒂留在底部，尖端略向外卷。
    for i,angle in enumerate(angles(7)):
        stem = group('果蒂',parent=obj,rot=(0,0,math.degrees(angle)))
        leaf_len = rng.uniform(.31,.419)
        blade = []
        for t in np.linspace(.005,.999,20):
            blade.append([(leaf_len*t,.078*sin(pi*t)**.7*b,
                           .018+.08*t+.136*t**4 + .02*b*b*sin(t*pi)) for b in np.linspace(-1,1,9)])
        surface('叶子',blade,leaf if i%2 else tip,stem,closed=False,invert=True)
    return obj

def dollop(parent,loc,size,mat,turn=0):
    # 模拟星形裱花嘴的扭转路径。
    rings = []
    for h,r in [(-.03,.12),(0,.211),(.05,.256),(.11,.267),(.165,.25),(.24,.226),
                (.32,.176),(.39,.131),(.452,.087),(.509,.047),(.54,.022),(.562,.005)]:
        t = max(h,0)/.562
        row = []
        for a in angles(72):
            x = a-2.15*t
            width = r*(1+.16*cos(6*x)-.037*cos(12*x))
            row.append((width*cos(a)+.09*t**3,width*sin(a)+.027*t**4,h))
        rings.append(row)
    obj = surface('奶油花',rings,mat,parent,loc,(0,0,turn))
    obj.scale = (size,)*3
    mod = obj.modifiers.new('柔滑','SUBSURF')
    mod.render_levels = 1
    return obj

def cookie(parent,loc,polygon,depth,mat,rounding):
    # 使用同一套边点铺满轮廓和镂空区域，避免蜡烛的两个小孔被封住。
    geo = orient_polygons(polygon.simplify(.00065))
    faces = []
    vertices = []
    index = {}
    def v(pt,side):
        key = (pt[0],side*depth/2,pt[1])
        if key not in index:
            index[key] = len(vertices)
            vertices.append(key)
        return index[key]
    for ring_path in [geo.exterior,*geo.interiors]:
        for a,b in zip(ring_path.coords,ring_path.coords[1:]):
            faces.append([v(b,-1),v(a,-1),v(a,1),v(b,1)])
    for tri in constrained_delaunay_triangles(geo).geoms:
        pts = list(orient_polygons(tri).exterior.coords)[:3]
        faces += [list(v(a,-1) for a in pts),list(v(a,1) for a in pts[::-1])]
    obj = mesh('数字',vertices,faces,mat,parent,loc)
    mod = obj.modifiers.new('圆滑边缘','BEVEL')
    mod.segments=5
    mod.width=rounding
    mod.use_clamp_overlap=False
    mod.limit_method='ANGLE'
    mod.harden_normals=True
    obj.modifiers.new('平滑面','WEIGHTED_NORMAL')
    return obj

def make_candles(parent):
    one = LineString([(-.245,.735),(.04,.955),(.04,.12)]).buffer(.127,quad_segs=20)
    one = one.union(LineString([(-.165,.116),(.221,.116)]).buffer(.113,quad_segs=20)).buffer(.055).buffer(-.055)
    eight = Point(0,.311).buffer(.354,quad_segs=40).union(Point(0,.758).buffer(.326,quad_segs=40))
    eight = eight.buffer(.084).buffer(-.084)
    eight -= Point(0,.296).buffer(.125,quad_segs=20)
    eight -= Point(0,.783).buffer(.101,quad_segs=20)
    for j,shape in enumerate([one,eight]):
        x = -.413 if j == 0 else .401
        z = 2.315
        candle = group('数字蜡烛',(x,-.08,z),parent)
        cookie(candle,(0,0,0),shape.buffer(.029),.202,wax,.026)
        cookie(candle,(0,-.088,0),shape.buffer(.014),.048,cream,.01)
        cookie(candle,(0,-.114,0),shape.buffer(-.035),.023,face,.01)
        box(candle,(.023 if j == 0 else 0,0,-.198),(.085,.072,.42),pale,.028)
        # 参照灯芯顶点对齐网页上独立跳动的火焰。
        mid = .04 if j == 0 else 0
        cord(candle,[(mid,0,1.057),(mid,0,1.15),(mid+.01,0,1.21)],.018,twine)
        ball(candle,(mid+.01,0,1.207),.019,wick,n=16)
        lamp((mid,0,1.28),14 if not night else 38,'ffb240',.23,candle)
        for k in range(7):
            if j == 0:
                xx,zz = [(-.202,.746),(.03,.91),(.04,.686),(.04,.483),(.04,.26),(-.128,.121),(.182,.121)][k]
            else:
                xx,zz = [(0,.97),(-.21,.797),(.21,.797),(0,.565),(-.228,.29),(.228,.29),(0,.079)][k]
            ball(candle,(xx,-.128,zz),(.024,.008,.024),pale,n=14)

def cake():
    main = group('草莓生日蛋糕')
    # 浅口瓷盘和细细的金边。
    lathe('底托',[(.002,.02),(1.8,.018),(2.13,.04),(2.325,.087),(2.365,.127),(2.37,.156),
                (2.352,.186),(2.29,.192),(2.19,.168),(1.99,.15),(.001,.15)],plate,main,n=176)
    ring(main,(0,0,.169),2.354,.018,gold)
    ring(main,(0,0,.067),2.213,.024,base)
    lathe('蛋糕胚',[(.01,.145),(1.7,.145),(1.854,.19),(1.9,.23),(1.921,.32),(1.921,1.68),
              (1.906,1.774),(1.85,1.863),(1.68,1.898),(.002,1.9)],icing,main,n=176)
    # 奶油沿上缘自然地落下来，每一段长度都不同。
    heights = [.43,.235,.285,.39,.21,.34,.23,.325,.295,.41,.24,.32,.27,.322,.29,.412,.24,.33]
    def drip(t):
        q = ((t+pi/2)/tau*len(heights)) % len(heights)
        idx = round(q)%len(heights)
        return 1.665-heights[idx]*(.5+.5*cos(tau*(q-round(q))))**1.04
    rings = []
    for r, lift, h in [(1.866,.083,0),(1.89,.022,0),(1.92,.006,0),(1.949,.008,0),
                  (1.973,.038,0),(1.982,.083,0),(1.988,.036,.33),(1.99,0,.78),
                  (1.98,0,1),(1.968,.08,1),(1.941,.141,1),(1.897,.179,1),(1.816,.218,1),
                  (1.712,.226,1),(1.448,.23,1),(.14,.23,1)]:
        rings.append([(r*cos(t),r*sin(t),drip(t)*(1-h)+1.733*h+lift) for t in angles(576)])
    surface('流心奶油',rings,cream,main)
    for j,t in enumerate(angles(36)):
        x,y = sin(t),-cos(t)
        ball(main,(1.925*x,1.925*y,.295),(.188,.175,.15),ivory,rot=(0,0,j*10),n=24)
        if j%2==1:
            ball(main,(1.975*x,1.975*y,.418),.048,pearl,n=18)
    for j,t in enumerate(angles(14)):
        a = math.degrees(t)
        x,y = sin(t)*1.924,-cos(t)*1.924
        if j == 0:
            for diameter,depth,mat in [(1.12,-1.954,gold),(1.01,-2.003,ivory)]:
                heart(main,(0,depth,.93),diameter,mat,(-10,0,0),.16)
            continue
        heart(main,(x,y,.878),.375,pink if j%2==0 else ivory,(0,(-1)**j*7,a),depth=.46)
        for delta,r,z,mat in [(.211,.054,1.13,pearl),(.284,.041,.712,gold),(.116,.024,.58,ivory),(.363,.031,1.245,pale)]:
            ball(main,(1.937*sin(t+delta),-1.937*cos(t+delta),z),r,mat,n=16)
    original = berry(main)
    for j,t in enumerate(angles(14)):
        x,y = 1.53*sin(t),-1.53*cos(t)
        if j%2 == 0:
            fruit = copy_tree(original,main) if j else original
            fruit.location=(x,y,1.951)
            fruit.rotation_euler=(radians(13),0,t+radians(rng.uniform(-15,15)))
            fruit.scale=(1.02,)*3
        else:
            dollop(main,(x,y,1.948),1.15,ivory,math.degrees(t)-62)
        ball(main,(1.24*sin(t+.208),-1.24*cos(t+.208),2.019),.079,pearl if j%2==1 else gold,n=20)
    make_candles(main)
    return main

if __name__ == '__main__':
    studio(6.4,5.4,4.44,11,'night' if night else 'day')
    cake()
    box(None,(0,0,-.16),(25,15,.32),material('ffcede'))
    render('cake')

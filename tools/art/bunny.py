"""抱着爱心的长耳邦尼兔。"""
from studio import *
from scipy.interpolate import CubicSpline

fleece = material('f4e8d6',.72,bump=.59,cloth=.32)
fluff = material('fff3e3',.76,cloth=.22)
petal = material('ffacc2',.64,bump=.51,cloth=.32)
cheek = material('ff759c',.63,bump=.4,cloth=.15)
pillow = material('eb547c',.55,cloth=.28,bump=.32)
embroider = material('522833',.7,cloth=.12,bump=.18)
nose = material('d59a97',.58,bump=.41,cloth=.12)
pupil = material('371c22',.2,gloss=.37)
catchlight = material('fffaea',.25,shine=.58 if not night else .13)
ribbon = material('fd487b',.34,.085,.16,bump=.1,cloth=.12)
lightpink = material('ffdae0',.51)
golden = material('ffce54',.26,.24,.21)
fur_random = np.random.default_rng(813)

def cover(obj, mat=fluff, length=.044, density=3800, curl=.48):
    if os.getenv('BARE'):
        return
    # 按网格面片的面积均匀分配纤维，并在绒毛尖端加入卷曲。
    geo = obj.data
    coords = np.empty(len(geo.vertices)*3,dtype=np.float32)
    geo.vertices.foreach_get('co',coords)
    coords = coords.reshape(-1,3)
    norm = np.empty_like(coords)
    geo.vertices.foreach_get('normal',norm.ravel())
    geo.calc_loop_triangles()
    tri = np.empty(len(geo.loop_triangles)*3,dtype=np.int32)
    geo.loop_triangles.foreach_get('vertices',tri)
    tri = tri.reshape(-1,3)
    a,b,c = coords[tri].transpose((1,0,2))
    areas = np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    count = round(areas.sum()*density*float(os.getenv('FUR','1')))
    tri = tri[fur_random.choice(len(areas),size=count,p=areas/areas.sum())]
    u,v = fur_random.uniform(0,1,(2,count,1))
    u = np.sqrt(u)
    def sample(arr):
        a,b,c = arr[tri].transpose((1,0,2))
        return a*(1-u)+b*u*(1-v)+c*u*v
    base = sample(coords)
    axis = sample(norm)
    axis /= np.maximum(.001,np.linalg.norm(axis,axis=1,keepdims=True))
    root = base - .003*axis
    coat = .98+.19*np.sin(base[:,0:1]*73+base[:,1:2]*46)*np.sin(base[:,2:3]*82)
    height = length*fur_random.uniform(.54,1.33,(count,1))*coat
    tangent = np.cross(axis,fur_random.normal(0,.75,(count,3)))
    strand = height*(axis + .65*tangent)
    mid = root+strand*.53+height*np.cross(tangent,axis)*curl
    end = root+strand+height*fur_random.normal(0,.26,(count,3))
    curves = bpy.data.hair_curves.new('绒毛')
    curves.add_curves([3]*count)
    xyz = np.stack([root,mid,end],axis=1).astype(np.float32)
    curves.attributes['position'].data.foreach_set('vector',xyz.ravel())
    rad = curves.attributes.new('radius','FLOAT','POINT')
    radii = fur_random.uniform(.0022,.0042,(count,1))*np.array([1,.72,.07])
    rad.data.foreach_set('value',radii.astype(np.float32).ravel())
    curves.materials.append(mat)
    return create('绒毛',curves,obj)

def bow(parent,loc,mat=ribbon,size=1,rot=(0,0,0),brooch=None):
    obj = group('蝴蝶结',loc,parent,rot,size)
    for side in [-1,1]:
        rings = []
        for i in range(49):
            a = (i/48-.5)*(pi-.002)
            u = sin(a)*.5+.5
            k = (.24+.87*u**.71)*cos(a)**.71
            x = side*(u*.572+.042)
            row=[]
            for t in angles(40):
                y = .168*k*cos(t) - .11*sin(t)**2*(1-u)*k
                z = .392*k*sin(t) + .068*u
                y *= .85-.15*cos(t*4-1.35)
                row.append((x,y,z))
            rings.append(row)
        surface('缎带',rings,mat,obj,invert=side<0)
    ball(obj,(0,-.024,.012),(.149,.158,.183),mat,(0,-4,0),n=48,power=.69)
    if brooch:
        star(obj,(0,-.171,.032),.257,brooch,(0,8,0),depth=.38)
    return obj

def ear(root,side):
    root_joint = group('耳朵',(.72*side,-.04,.62),root)
    profile = CubicSpline(np.linspace(0,1,8), [
        (.62,-.46,-2.05,.002), (.67,-.42,-1.95,.25), (.63,-.33,-1.58,.34),
        (.57,-.235,-1.01,.328), (.48,-.16,-.45,.293), (.33,-.09,-.095,.275),
        (.12,-.07,.046,.222), (-.18,.01,-.09,.005)
    ])
    rings = []
    for step in np.linspace(0,1,64):
        offset,depth,height,radius = profile(step)
        dx,_,dz,_ = profile(step,1)
        tilt = math.atan2(dx,dz)
        rings.append([((offset+radius*cos(angle)*cos(tilt))*side, depth+.80*radius*sin(angle),
                       height-radius*cos(angle)*sin(tilt)) for angle in angles(56)])
    ext = surface('垂耳',rings,fleece,root_joint,invert=side<0)
    cover(ext,length=.061,density=4900)

def rabbit():
    toy = group('小绒兔')
    tail = ball(toy,(-.85,.31,.57),.29,fleece,n=36)
    cover(tail,length=.074,density=3000)
    body = ball(toy,(0,0,.833),(.857,.676,.891),fleece,n=64,skew=-.14)
    cover(body,length=.056)
    for s in [-1,1]:
        foot = group('小脚',(.501*s,-.528,.357),toy,(2,0,s*22))
        sole = ball(foot,(0,0,0),(.389,.45,.389),fleece,n=48)
        cover(sole,length=.044)
        heart(foot,(0,-.441,.042),.251,petal,(-12,0,0),.38)
        for j in [-1,0,1]:
            ball(foot,(j*.114,-.383,.205-.031*abs(j)),(.043,.018,.054),petal,(-28,0,j*13),n=16)
    cushion = heart(toy,(.022,-.913,1.163),1.13,pillow,(0,-5,0),.564,name='爱心抱枕')
    cover(cushion,pillow,.025,2800,.3)
    for s in [-1,1]:
        shoulder = group('抱抱的手',(.65*s,-.38,1.48),toy)
        arm = ball(shoulder,(-.12*s,-.44,-.26),(.248,.237,.411),
                   fleece,(-37,s*38,-s*23),n=56,skew=-.14)
        cover(arm,length=.048)
    head = group('团子脸',(0,0,2.072),toy,(-8,-5,2))
    for side in [-1,1]:
        ear(head,side)
    # 略扁的轮廓和下半张脸的圆润曲线。
    rx,ry,rz = 1.087,.932,1.006
    power,skew = .929,-.078
    face = ball(head,(0,0,0),(rx,ry,rz),fleece,n=112,power=power,skew=skew)
    cover(face,length=.055,density=5890,curl=.46)
    def front(x,z,offset=0):
        s = math.copysign(abs(z/rz)**(1/power),z)
        w = (1-s*s)**(power/2)*(1+s*skew)
        return (x,-ry*sqrt(w*w-(x/rx)**2)-offset,z)
    for s in [-1,1]:
        x,z = .454*s,.004
        eye = group('纽扣眼睛',front(x,z,.035),head,(-4,0,s*17))
        line = [front(x+j*.106,z+.052-.073*j*j,.059) for j in np.linspace(-1,1,9)]
        stitch = group('笑眼',parent=head)
        cord(stitch,line,.024,embroider)
        for point in [line[0],line[-1]]:
            ball(stitch,point,.024,embroider,n=12)
        for thread in stitch.children:
            thread.hide_render = True
        ball(eye,(0,0,0),(.101,.061,.121),pupil,n=48)
        ball(eye,(-.022,-.057,.044),(.023,.010,.025),catchlight,(-14,0,-14),n=24)
        ball(eye,(.035,-.051,-.045),(.010,.008,.010),catchlight,n=12)
        # 腮红贴着脸颊的弧度，越靠近边缘越淡。
        x,z = .707*s,-.212
        rings = []
        for a in np.linspace(.006,1,22):
            rings.append([front(x+.182*a*cos(t),z+.102*a*sin(t),.058-a*a*.045) for t in angles(52)])
        blush = surface('脸红',rings,petal,head,caps=False,invert=True)
        cover(blush,petal,.017,5700)
        for shift in [-.044,.036]:
            ball(head,front(x+shift,z+.011,.065),(.015,.015,.035),lightpink,(0,29,s*25),n=20)
    ball(head,front(0,-.077,.067),(.126,.075,.079),nose,n=48,skew=.38)
    ball(head,front(-.023,-.052,.135),(.024,.011,.012),pale_glow,n=12)
    for s in [-1,1]:
        line = [front(.142*s*x,-.19-.05*math.sin(pi*x),.076) for x in [0,.12,.29,.5,.7,.86,1]]
        cord(head,line,.017,embroider)
        ball(head,line[-1],.017,embroider,n=12)
    cord(head,[front(0,-.082,.068),front(0,-.19,.076)],.017,embroider)
    return toy

pale_glow = material('ffb4b5',.35)
if __name__=='__main__':
    studio(4.6,5.4,4.8,11,'night' if night else 'day')
    actor = rabbit()
    actor.rotation_euler.z=radians(9)
    box(None,(0,0,-.21),(40,24,.4),material('ffccde'))
    render('bunny')

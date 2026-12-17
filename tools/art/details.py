"""悬挂的小星星、爱心、信封和打开时的礼物。"""
from studio import *
from party import gift, candy, lavender, lilac, silk, gold, vanilla, linen, sugar
from bunny import rabbit

def details():
    mode = sys.argv[1]
    if mode=='trinkets':
        studio(5.4,1.62,.832,9)
        heart(None,(-1.8,0,0),1.4,candy,(-6,-15,-15),.57)
        star(None,(0,0,0),1.402,material('ffce4b',.24,.28,.4),(-5,-12,-8))
        heart(None,(1.8,0,0),1.406,sugar,(-5,18,14),.57)
    elif mode=='box':
        studio(3.45,3.45,3,14)
        gift((0,0,0),1.15,-13,lavender,lilac,silk)
    elif mode=='stamp':
        studio(4.36,4.72,4.557)
        rabbit()
    elif mode=='envelope':
        studio(4.5,3,1.511,5)
        e = group('信封',rot=(-5,-6,-11))
        paper = material('ffe1e2',.6,bump=.32)
        inner = material('ffb4c0',.55,bump=.31)
        box(e,(0,0,0),(3.75,.22,2.31),paper,.15)
        pts=[(-1.8,-.112,1.09),(-.152,-.21,-.221),(.152,-.21,-.221),(1.8,-.112,1.09)]
        for f in [[(-1.84,-.115,-1.07),(.01,-.12,.45),(1.84,-.113,-1.07)],pts]:
            obj=mesh('折页',f,[tuple(range(len(f)))],paper,e)
            obj.modifiers.new('厚度','SOLIDIFY').thickness=.036
            obj.modifiers.new('边缘','BEVEL').width=.014
            cord(e,f,.024,inner,False)
        heart(e,(0,-.269,-.109),.95,candy,(0,5,0),.487)
        star(e,(-1.766,-.24,.812),.437,gold,(0,-19,0))
    render(mode)

if __name__=='__main__':
    details()

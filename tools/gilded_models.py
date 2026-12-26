"""Original low-poly props for the Gilded Court. Units are EQ feet, Z up."""
from math import cos, sin, tau
from random import Random

COLORS = "48212d 77182e ad2442 143841 23817b 7f461d ba7021 e79e28 ffc749 ffe391 fff3bd 2b1922 0bd6bc 7edfd5 d43957 553121".split()
WOOD, WINE, RED, INK, JADE, BRONZE, OCHRE, GOLD, SUN, LEMON, IVORY, BLACK, GEM, ICE, RUBY, OAK = range(16)


def model(name):
    rng = Random(225)
    faces = []

    def face(c, *v):
        for i in range(1, len(v)-1):
            faces.append((c, (v[0], v[i], v[i+1])))

    def join(a, b, c):
        for i in range(len(a)):
            face(c if isinstance(c, int) else c[i % len(c)], a[i-1], a[i], b[i], b[i-1])

    def block(x, y, z, w, d, h, c, taper=1):
        def layer(z, t):
            return [(x+i*w*t/2, y+j*d*t/2, z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        a, b = layer(z, 1), layer(z+h, taper)
        join(a, b, c)
        face(c, *a[::-1])
        face(min(IVORY, c+1) if BRONZE <= c <= LEMON else c, *b)

    def lathe(x, y, z, profile, colors, n=10):
        rings = [[(x+r*cos(tau*i/n), y+r*sin(tau*i/n), z+h) for i in range(n)] for r,h in profile]
        face(colors[0], *rings[0][::-1])
        for a,b,c in zip(rings,rings[1:],colors):
            join(a,b,c)
        face(colors[-1], *rings[-1])

    def coin(x,y,z,r,h):
        c = rng.choice((SUN,GOLD,LEMON))
        # A single stack silhouette with a bright rim. Omit hidden undersides.
        base=[(x+r*cos(i*tau/7),y+r*sin(i*tau/7),z) for i in range(7)]
        top=[(a,b,z+h+.045) for a,b,_ in base]
        join(base,top,[c-1,c-2,c-1,c])
        face(c,*top)

    def jewel(x,y,z,r,c=GEM):
        lathe(x,y,z,[(r*.14,0),(r,r*1.3),(r*.45,r*2)], [JADE if c==GEM else WINE,c], 6)

    def trim(x,y,z,w,d):
        block(x,y,z,w,d,.12,BRONZE)
        block(x,y,z+.12,w+.06,d+.06,.1,SUN)

    def standard(x,y,z,h):
        for r,base,height,c in [(1.2,0,.4,BRONZE),(1,.4,.3,SUN),(.7,.7,1,INK),
                                (.85,1.7,.3,GOLD),(.25,2,h-2,BRONZE),(.42,h,.4,SUN)]:
            lathe(x,y,z+base,[(r,0),(r,height)],[c],8)
        jewel(x,y,z+h+.4,.72)
        block(x,y,z+h-.58,5,.25,.25,GOLD)
        block(x,y,z+h-7.4,4,.16,6.8,WINE)
        for s in (-1,1):
            block(x+s*1.8,y,z+h-7.4,.17,.19,6.8,SUN)
            block(x+s*2.28,y,z+h-1.8,.15,.15,1.25,GOLD)
        for i in range(-4,5):
            block(x+i*.4,y,z+h-8.9+abs(i)*.34,.4,.16,1.52-abs(i)*.34,WINE)
            block(x+i*.4,y,z+h-8.95+abs(i)*.34,.4,.19,.14,SUN)
        for w,d,t,c in [(1.45,.23,2.1,GOLD),(.88,.27,1.44,INK),(.45,.29,.94,GEM)]:
            for s in (-1,1):
                a=[(x+i*w,y+j*d,z+h-4) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                b=[(x,y,z+h-4+s*t)]*4
                for j in range(4):
                    tri = [a[j-1],a[j],b[j]]
                    face(c, *(tri if s==1 else tri[::-1]))

    if name == "NCGFLAG":
        standard(0,0,0,14)
    elif name == "NCGSEAL":
        block(0,0,0,15,4,1.2,INK,.92)
        trim(0,0,1.15,14,4)
        block(0,0,1.37,12,3,1.95,INK)
        for side in (-1,1):
            standard(side*7.45,0,0,18)
        # Raised, faceted gold sunburst with an emerald center.
        def ring(r,y):
            return [(cos(i*tau/32)*r, y, 10+sin(i*tau/32)*r) for i in range(32)]
        bands=[(7,-.7),(7,.8),(6.75,1.1),(6.5,1.1),(6.35,1.4),(5.8,1.4),
               (5.55,1.1),(5.25,1.1),(5,1.55),(2.9,1.55),(2.65,1.95),(2.25,1.95),(1.5,2.6)]
        colors=[OCHRE,GOLD,LEMON,BRONZE,GOLD,SUN,INK,GOLD,[BRONZE,OCHRE],LEMON,GOLD,[GEM,JADE]]
        for a,b,c in zip(bands,bands[1:],colors):
            join(ring(*b),ring(*a),c)
        face(INK,*ring(*bands[0]))
        face(GEM,*reversed(ring(*bands[-1])))
        for i in range(16):
            def point(r,a,y):
                return (r*cos(a*tau/16),y,10+r*sin(a*tau/16))
            l,r=point(3,i-.42,1.57),point(3,i+.42,1.57)
            tip,mid=point(4.95 if i%2==0 else 4.25,i,1.57),point(3,i,1.95)
            face(SUN,l,mid,tip)
            face(GOLD,mid,r,tip)
        for x in range(-5,6):
            block(x,1.6,2,.56,.24,.56,GOLD if x%2 else GEM)
        for x in (-5,5):
            for j in range(15):
                coin(x+rng.uniform(-1.7,1.7),rng.uniform(2.5,3.6),0,.41,rng.uniform(.2,1.54))
    elif name == "NCGRUG":
        # Flat overlay without collision. Leave both approach lanes open.
        block(0,0,.025,15,55,.035,WINE)
        for s in (-1,1):
            for x,w,c in [(7.25,.3,GOLD),(6.68,.5,INK),(6.22,.11,LEMON)]:
                block(s*x,0,.06,w,55,.02,c)
            for i in range(-13,14):
                block(s*6.68,i*2,.08,.32,.67,.02,SUN)
            for i in range(-17,18):
                block(i*.41,27.8*s,.04,.25,.65,.05,GOLD)
        for j in range(-2,3):
            for r,c,h in [(4.8,GOLD,.08),(4.3,RED,.1),(3.65,WINE,.12),(1.35,SUN,.14),(.91,JADE,.16)]:
                face(c,(0,10*j-r,h),(r*.8,10*j,h),(0,10*j+r,h),(-r*.8,10*j,h))
    elif name in ("NCGBARS","NCGHOARD"):
        if name == "NCGHOARD":
            block(0,-.85,0,6,3.4,2.75,OAK)
            for z in (.13,2.53):
                trim(0,-.85,z,6.1,3.5)
            block(0,-2.43,2.75,6,.4,2.7,BRONZE)
            block(0,-2.17,2.94,5.5,.15,2.3,WINE)
            trim(0,-2.43,5.35,6.15,.55)
            for x in (-2.76,-1.94,1.94,2.76):
                block(x,-.85,.1,.23,3.58,2.65,GOLD)
                block(x,-2.43,2.75,.23,.64,2.68,GOLD)
            block(0,1,1.7,1.1,.24,1.05,SUN)
            block(0,1.14,2,.24,.1,.47,BLACK)
            for i in range(8):
                for j in range(4):
                    h=.3+min(i,7-i,j*2,6-2*j)*.34+rng.random()*.44
                    coin((i-3.5)*.67,-1.94+j*.69,2.74,.41,h)
            jewel(0,-.68,3.95,.8)
            jewel(1.55,-.75,3.35,.55,RUBY)
        else:
            for i in range(4):
                for j in range(4-i):
                    for k in (-1,1):
                        x=(j-(3-i)*.5)*1.42
                        block(x,k*1.16-.5,.76*i,1.39,2.24,.76,GOLD if (j+k+i)%2 else SUN,.79)
                        block(x,k*1.16-.5,.76*i+.76,.38,.6,.025,OCHRE)
            for x in (-3.6,3.6):
                lathe(x,-.8,0,[(1,0),(.84,.34),(.44,.47),(.26,1.7),(1.1,2.5),(1.2,3.1),(1.34,3.27)],
                      [GOLD,SUN,BRONZE,GOLD,OCHRE,LEMON])
                jewel(x,-.8,3.26,.72,RUBY)
        for i in range(44):
            x=rng.uniform(-4.2,4.2)
            y=rng.uniform(2.15,3.8) if abs(x)<3.35 else rng.uniform(1,3.6)
            coin(x,y,0,rng.uniform(.29,.54),rng.choice([.12,.23,.49,.76,1.25]))
        for i in range(6):
            for j in range(4):
                coin(-1.65+i*.66,1.45+j*.68,0,.47,(4-j)*.37+rng.uniform(.05,.36))
        for x,c in [(-2.85,GEM),(2.07,RUBY)]:
            jewel(x,2.48,.16,.69,c)
    else:
        raise ValueError(name)
    return faces

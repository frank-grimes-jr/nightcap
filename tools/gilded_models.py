"""Gilded Court in feet. Local +Y faces the approach, +Z is up, UV origin bottom left."""
from math import cos, sin, tau
from random import Random
from typing import NamedTuple


class Face(NamedTuple):
    image: str
    points: tuple
    uv: tuple


# Rectangles use the game's 1/256 texture coordinates. Keep the trim sheet
# insets inside each band so filtering doesn't pull in the next fitting.
OAK = ('bedwood', 2, 2, 254, 254)
CEDAR = ('post', 2, 2, 254, 254)
WALNUT = ('counterfrnt', 2, 4, 254, 251)
IRON = ('burnmetal', 4, 4, 252, 252)
STEEL = ('nerbraz', 4, 4, 252, 252)
LOOM = ('ncgloom', 1, 1, 255, 255)
GRIFFIN = ('ncgwing', 1, 1, 255, 255)
ROSE = ('ncgrose', 1, 1, 255, 255)
CACHE = ('ncgmint', 2, 2, 254, 254)
GOLD = ('ncgtrim', 4, 198, 250, 251)
SHADOW = ('ncgcast', 4, 3, 252, 62)
INGOT = ('ncgcast', 2, 193, 254, 255)
HALLMARK = ('ncgcast', 1, 129, 127, 191)
GLINT = ('ncgtrim', 20, 236, 168, 252)
STUDS = ('ncgtrim', 1, 130, 255, 190)
VINE = ('ncgtrim', 1, 69, 255, 126)
LOCK, FLOWER, JEWEL, LION = [('ncgtrim', x+2, 2, x+62, 65) for x in (0, 64, 128, 192)]
RESIDENT = {m[0] for m in (OAK, CEDAR, WALNUT, IRON, STEEL)}
PAINTED = {m[0] for m in (LOOM, GRIFFIN, ROSE, CACHE, GOLD, INGOT)}


def model(name):
    rng = Random(225)
    faces = []
    square = ((0, 0), (1, 0), (1, 1), (0, 1))

    def surface(mat, points, uv=square):
        image, left, bottom, right, top = mat
        coords = [(round(left + u*(right-left)), round(bottom + v*(top-bottom))) for u,v in uv]
        assert len(points) == len(coords)
        for i in range(1, len(points)-1):
            ids = (0, i, i+1)
            faces.append(Face(image, tuple(points[k] for k in ids), tuple(coords[k] for k in ids)))

    def course(a, b, mat, repeat=1):
        # Continuous wraps on turned metal and draped cloth.
        n = len(a)
        for i in range(n):
            j = (i+1) % n
            u = (i*repeat % n)/n
            v = u + repeat/n
            surface(mat, (a[i], a[j], b[j], b[i]), ((u,0), (v,0), (v,1), (u,1)))

    def plank(x, y, z, w, depth, height, mat, taper=1, cap=None, angle=0):
        def layer(scale, level):
            return [(x+(i*w*cos(angle)-j*depth*sin(angle))*scale/2,
                     y+(i*w*sin(angle)+j*depth*cos(angle))*scale/2, level)
                    for i,j in ((-1,-1), (1,-1), (1,1), (-1,1))]
        a, b = layer(1, z), layer(taper, z+height)
        for i in range(4):
            # Run the embossed band along the long direction of a strap.
            vertical = height > (depth if i%2 == 0 else w)
            points = (a[i-1], a[i], b[i], b[i-1])
            surface(mat, points, square[1:]+square[:1] if vertical and mat in (VINE, STUDS) else square)
        surface(cap or mat, b, square[1:]+square[:1] if cap == HALLMARK else square)
        if z > 0:
            surface(mat, a[::-1])

    def disk(mat, ring, center, radius=.49, origin=(.5,.5)):
        # A fan about a real center keeps the tiny rims non-degenerate after UV rounding.
        edge = [(origin[0]+radius*cos(tau*i/len(ring)), origin[1]+radius*sin(tau*i/len(ring)))
                for i in range(len(ring))]
        for i in range(len(ring)):
            surface(mat, (center, ring[i-1], ring[i]), (origin, edge[i-1], edge[i]))

    def circle(x, y, z, r, n):
        return [(x+r*cos(tau*i/n), y+r*sin(tau*i/n), z) for i in range(n)]

    def turned(x, y, z, radius, profile, n=12):
        a = circle(x,y,z,radius,n)
        for h,r,mat in profile:
            b = circle(x,y,z+h,r,n)
            course(a,b,mat,4 if mat == VINE else 1)
            a = b
        disk(mat, a, (x,y,z+h))

    def standard(x, y, h):
        # Iron socket, rubbed brass collars, wood stave and chased spearhead.
        turned(x,y,0,1.06,[(.27,1.06,STEEL),(.36,.91,GOLD),(.62,.84,VINE),
               (.72,.58,SHADOW),(1.35,.38,IRON),(1.51,.54,GOLD),(1.76,.51,VINE),
               (1.89,.19,GOLD),(h,.17,CEDAR),(h+.13,.31,GOLD),(h+.33,.27,STUDS),
               (h+.54,.14,GOLD),(h+.95,.43,SHADOW),(h+1.93,.035,GOLD)])
        plank(x,y,h-.27,6.34,.23,.24,CEDAR)
        for sign in (-1,1):
            px = x+sign*3.12
            turned(px,y,h-.46,.19,[(.31,.32,GOLD),(.64,.13,SHADOW)],8)
            turned(px,y,h-2.11,.22,[(.52,.085,VINE),(.64,.14,GOLD),(1.66,.033,SHADOW)],8)
        # The pole is behind the cloth. The pointed hem follows a single
        # UV island across the folds. Both sides are visible in the tunnel.
        def fold(i,j):
            t = i/16
            fall = (1-j/5)
            return (x+(t-.5)*5.24, y+.33+.13*sin(6*tau*t+.56*fall)+.16*fall,
                    h-.25-fall*(6.06+1.72*(1-abs(2*t-1))))
        for i in range(16):
            for j in range(5):
                ids = ((i+1,j),(i,j),(i,j+1),(i+1,j+1))
                p = [fold(*pair) for pair in ids]
                uv = [(1-u/16, v/5) for u,v in ids]
                surface(GRIFFIN,p,uv)
                surface(GRIFFIN,p[::-1],uv[::-1])
        for k in range(-2,3):
            plank(x+1.13*k,y+.15,h-.49,.29,.62,.51,SHADOW,cap=GOLD)

    def seal():
        # A high-relief compass on a stepped, oak-faced altar.
        plank(0,0,0,15,3.96,.54,STEEL,.96)
        plank(0,0,.54,14.52,3.8,.34,VINE,.96)
        plank(0,0,.88,13.86,3.34,1.9,WALNUT)
        for x in (-6.38,0,6.38):
            plank(x,0,.74,.87,3.6,2.11,IRON)
            plank(x,1.84,1.47,.81,.14,.81,FLOWER)
        plank(0,0,2.78,13.92,3.53,.59,VINE,1.04)
        plank(0,0,3.37,14.64,3.81,.24,SHADOW,.98,GOLD)
        for side in (-1,1):
            standard(side*8.67,-.51,16.45)
        def ring(radius, depth):
            return [(-radius*cos(tau*i/48),depth,9.72+radius*sin(tau*i/48)) for i in range(48)]
        rim = ring(6.64,-.88)
        disk(IRON,rim[::-1],(0,-.88,9.72))
        for radius,y,mat in [(6.84,-.51,GOLD),(6.84,.46,IRON),(6.72,.66,SHADOW),
                             (6.64,.79,GLINT),(6.53,.81,SHADOW)]:
            new = ring(radius,y)
            course(rim,new,mat,8)
            rim = new
        # Aligned concentric relief, including a domed green cabochon.
        def radial(r):
            return [(.5+.484*r/6.53*cos(tau*i/48),.51+.484*r/6.53*sin(tau*i/48)) for i in range(48)]
        uv = radial(6.53)
        for radius,y in [(6.17,1.13),(5.35,1.11),(5.04,.98),(1.36,1.27),(1.09,1.43),(.72,1.67)]:
            new, coords = ring(radius,y), radial(radius)
            for i in range(48):
                surface(ROSE,(rim[i-1],rim[i],new[i],new[i-1]),
                        (uv[i-1],uv[i],coords[i],coords[i-1]))
            rim,uv = new,coords
        for i in range(48):
            surface(ROSE,(rim[i-1],rim[i],(0,1.77,9.72)),(uv[i-1],uv[i],(.5,.51)))

    def rug():
        # Keep one uninterrupted warp border down the length of the aisle.
        # The inner roundel repeats three times, sharing the same selvage.
        segments = [(-27.5,-25.25,0,.125)]
        for i in range(3):
            segments.append((-25.25+i*50.5/3,-25.25+(i+1)*50.5/3,.125,.875))
        segments.append((25.25,27.5,.875,1))
        for a,b,u,v in segments:
            surface(LOOM,[(-7.5,a,.053),(7.5,a,.053),(7.5,b,.053),(-7.5,b,.053)],
                    ((0,u),(1,u),(1,v),(0,v)))
        for side in (-1,1):
            for i in range(46):
                x = -7.28+i*.323
                y = side*(27.57+rng.uniform(-.09,.12))
                surface(SHADOW,[(x-.081,y-.25,.033),(x+.081,y-.25,.033),
                                (x+.081,y+.25,.033),(x-.081,y+.25,.033)])

    def money(x,y,z,r,h):
        # Face UVs pick out individual minted suns from the hoard painting.
        a = circle(x,y,z,r,10)
        b = circle(x,y,z+h,r,10)
        rows = min(6,max(1,round(h/.075)))
        course(a,b,('ncgcast',3,65,253,65+round(10.25*rows)),2)
        disk(CACHE,b,(x,y,z+h+.01),.066,rng.choice([(.314,.90),(.413,.686),(.675,.666)]))

    def spill(x,y,z,w,d,h):
        # One continuous coin field draped over an irregular heap. The rim
        # lands on the floor. A few real stacks break the edge silhouette.
        rings,coords = [],[]
        for depth,level in ((1,0),(.73,.46),(.41,.82)):
            row,uv = [],[]
            for i in range(20):
                angle = i*tau/20
                r = depth*rng.uniform(.79,.99)
                u,v = r*cos(angle),r*sin(angle)
                row.append((x+w*u, y+d*v, z+.012+h*level*rng.uniform(.75,1.17)))
                uv.append((.5+w*u/3.15,.5+d*v/3.15))
            if rings:
                for i in range(20):
                    surface(CACHE,(rings[i-1],rings[i],row[i],row[i-1]),
                            (coords[i-1],coords[i],uv[i],uv[i-1]))
            rings,coords = row,uv
        for i in range(20):
            surface(CACHE,(rings[i-1],rings[i],(x,y,z+h)),(coords[i-1],coords[i],(.5,.5)))

    def chest():
        # Curved open lid. Thin raised straps wrap over staves rather than
        # dividing the grain into unrelated box faces.
        plank(0,-.64,.01,6.19,3.45,2.51,CEDAR,cap=IRON)
        for z in (.09,2.24):
            plank(0,-.64,z,6.38,3.62,.32,VINE,cap=SHADOW)
        for x in (-2.91,-1.92,1.92,2.91):
            plank(x,-.64,.13,.31,3.75,2.46,STUDS,cap=GOLD)
        for x in (-3.17,3.17):
            plank(x,-.64,.82,.14,1.07,1.07,LION)
        plank(0,1.23,1.25,1.13,.22,1.26,LOCK)
        plank(0,1.14,2.5,.32,.33,.27,SHADOW)
        def stave(x,i,outer):
            t = i/8
            return (x, -2.27-.49*t-(.79 if outer else .52)*sin(t*tau/2)-(.23 if outer else 0),
                    2.46+3.02*t)
        for x1,x2,metal in [(-3.12,-2.84,True),(-2.84,-2.04,False),(-2.04,-1.77,True),
                            (-1.77,1.77,False),(1.77,2.04,True),(2.04,2.84,False),(2.84,3.12,True)]:
            for i in range(8):
                for outside in (False,True):
                    p = [stave(x2,i,outside),stave(x1,i,outside),stave(x1,i+1,outside),stave(x2,i+1,outside)]
                    a,b = i/8,(i+1)/8
                    uv = ((a,0),(a,1),(b,1),(b,0)) if metal else ((0,a),(1,a),(1,b),(0,b))
                    mat = STUDS if metal else OAK if outside else WALNUT
                    surface(mat,p[::-1] if outside else p,uv)
            surface(SHADOW,(stave(x1,8,True),stave(x2,8,True),stave(x2,8,False),stave(x1,8,False)))
        for x in (-3.12,3.12):
            for i in range(8):
                p = [stave(x,i,False),stave(x,i,True),stave(x,i+1,True),stave(x,i+1,False)]
                surface(GOLD,p if x<0 else p[::-1])
        plank(0,-2.84,5.25,6.38,.55,.35,VINE,cap=GOLD)
        plank(0,-2.59,3.47,1.31,.21,1.31,JEWEL)
        surface(CACHE,[(-2.91,-2.19,2.57),(2.91,-2.19,2.57),(2.91,.96,2.57),(-2.91,.96,2.57)],
                ((0,0),(2,0),(2,1),(0,1)))
        spill(.08,-.66,2.57,3.04,1.66,.84)
        for x,y in [(-2.24,.32),(-2.59,-.37),(1.79,.43),(2.42,.06),(.45,.69)]:
            money(x,y,2.58,.24,rng.uniform(.31,.69))
        spill(-.76,1.9,0,2.94,1.35,.49)

    def bullion():
        plank(0,-.57,0,6.55,4.21,.31,WALNUT)
        plank(0,-.57,.31,6.59,4.24,.19,STUDS,cap=OAK)
        for level in range(4):
            for j in range(5-level):
                for side in (-1,1):
                    x = (j-(4-level)*.5)*1.16+rng.uniform(-.055,.055)
                    y = -.57+side*.98+rng.uniform(-.063,.063)
                    z = .5+level*.51
                    angle = rng.uniform(-.07,.07)
                    plank(x,y,z,1.11,1.84,.51,INGOT,.86,HALLMARK,angle)
        for sign in (-1,1):
            x = sign*3.59
            turned(x,.35,0,.66,[(.15,.64,SHADOW),(.27,.73,GOLD),(.55,.39,STEEL),
                   (.92,.31,VINE),(1.08,.57,SHADOW),(1.95,1.02,STEEL),(2.28,.94,VINE),
                   (2.49,.71,SHADOW),(2.62,.8,GOLD)],16)
            spill(x,.35,2.62,.77,.77,.28)
        spill(1.04,2.39,0,2.41,1.38,.58)
        plank(-1.72,2.44,.01,1.13,1.78,.49,INGOT,.83,HALLMARK,.52)

    if name == 'NCGFLAG':
        standard(0,0,13.25)
    elif name == 'NCGSEAL':
        seal()
        # Recess the plinth within the existing actor. The two adjacent
        # bullion trays share its placement row and extend behind their pivots.
        faces = [f._replace(points=tuple((x,y-3.65,z) for x,y,z in f.points)) for f in faces]
    elif name == 'NCGRUG':
        rug()
    elif name in ('NCGBARS','NCGHOARD'):
        (chest if name == 'NCGHOARD' else bullion)()
        for i in range(21):
            x = rng.uniform(-4.09,4.09)
            y = rng.uniform(1.6,3.73) if abs(x)>3.3 else rng.uniform(3.12,4.08)
            money(x,y,.008,rng.uniform(.13,.235),rng.choice([.04,.065,.18,.32]))
    else:
        raise ValueError(name)
    return faces

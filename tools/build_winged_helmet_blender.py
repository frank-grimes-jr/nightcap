"""Run inside Blender: editable reference-based winged Paladin helmet.

Creates its own scene; preserves all existing scenes and objects. Coordinates:
X right, -Y front, Z up; meters. Head fitting/export is a separate stage.
"""
import bpy
import bmesh
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/winged-helmet'
OUT.mkdir(parents=True, exist_ok=True)
SCENE = 'Nightcap Winged Paladin Helmet'
if SCENE in bpy.data.scenes:
    raise RuntimeError('Scene already exists; edit it rather than duplicating the build.')
scene = bpy.data.scenes.new(SCENE)
bpy.context.window.scene = scene
scene.unit_settings.system = 'METRIC'
collection = bpy.data.collections.new('HELMET - export geometry')
scene.collection.children.link(collection)
stage = bpy.data.collections.new('STUDIO - excluded from game export')
scene.collection.children.link(stage)

def material(name, color, metallic=0.0, roughness=0.45):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    return mat

silver = material('EQ Silver - human plate', (0.58, 0.64, 0.70), 0.72, 0.36)
gold = material('EQ Gold - human plate', (0.62, 0.39, 0.07), 0.72, 0.3)
ivory = material('Silver Ivory Wing', (0.87, 0.88, 0.82), 0.27, 0.49)


def mesh(name, verts, faces, mat, smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    if data.validate():
        raise RuntimeError('Invalid generated mesh: ' + name)
    data.update()
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    data.materials.append(mat)
    for poly in data.polygons:
        poly.use_smooth = smooth
    return obj

def tube(name, points, radius, mat, sides=6):
    verts, faces = [], []
    looped = (Vector(points[0])-Vector(points[-1])).length < 1e-6
    if looped:
        points=points[:-1]
    for i, point in enumerate(points):
        direction = (Vector(points[(i+1)%len(points)])-Vector(points[i-1]) if looped
                     else Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)]))
        direction.normalize()
        # Use a stable frame through the cheek's vertical tangent.
        axis = direction.cross(Vector((0, 1, 0) if name.startswith('05 ') else (0, 0, 1)))
        if axis.length < 0.01:
            axis = direction.cross(Vector((0, 1, 0)))
        axis.normalize()
        other = direction.cross(axis).normalized()
        for j in range(sides):
            a = 2*math.pi*j/sides
            verts.append(Vector(point)+radius*(axis*math.cos(a)+other*math.sin(a)))
        if i:
            for j in range(sides):
                p=(i-1)*sides+j; q=(i-1)*sides+(j+1)%sides
                faces.append((p,q,q+sides,p+sides))
    if looped:
        start=len(verts)-sides
        for j in range(sides):
            nxt=(j+1)%sides
            faces.append((start+j,start+nxt,nxt,j))
    else:
        faces.extend([tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))])
    return mesh(name, verts, faces, mat, True)

N=28
# Elliptical dome, including a small flattened crown as in the menu art.
verts, faces = [], []
for row in range(10):
    a=(0.04+(math.pi/2-0.04)*row/9)
    for j in range(N):
        t=2*math.pi*j/N
        verts.append((0.175*math.sin(a)*math.sin(t),-0.19*math.sin(a)*math.cos(t),0.238+0.165*math.cos(a)))
    if row:
        for j in range(N):
            p=(row-1)*N+j; q=(row-1)*N+(j+1)%N
            faces.append((p,q,q+N,p+N))
faces.append(tuple(reversed(range(N))))
mesh('01 Silver domed crown',verts,faces,silver,True)
tube('02 Gold brow circlet',[(0.177*math.sin(2*math.pi*j/N),-0.192*math.cos(2*math.pi*j/N),0.238) for j in range(N+1)],.009,gold)

# A continuous cheek and nape plate. Its front edge first curls under the
# eye, then runs down beside the mouth and kicks out at the jaw.
def depth(x, radius=1):
    return -.19 * radius * math.sqrt(max(.001, 1-(x/(.175*radius))**2))

def radius_at(z):
    return 1 + .069 * (max(0, .19-z)/.19)**1.7

def lip(x,z):
    return (x,depth(x,radius_at(z))-.003,z)

cheek = [(.125,.238),(.115,.200),(.116,.183),(.111,.162),
         (.090,.142),(.060,.126),(.052,.099),(.055,.052),
         (.067,.024),(.083,.014)]
steps=18
verts,faces=[],[]
for row,(x,z) in enumerate(cheek):
    r=radius_at(z)
    start=math.asin(x/(.175*r))
    for j in range(steps+1):
        t=j/steps
        angle=start+(2*math.pi-2*start)*t
        # Round the bottom corners and lift the rear rim above the collar.
        lift=(.041*(1-math.exp(-min(t,1-t)*13))-.014*math.sin(math.pi*t)**2)
        verts.append((.175*r*math.sin(angle),-.19*r*math.cos(angle),
                      z+lift*((.238-z)/.224)**3))
        if row and j:
            v=len(verts)-1
            faces.append((v-steps-2,v-steps-1,v,v-1))
shell=mesh('03 Silver cheek and neck plates',verts,faces,silver,True)
solid=shell.modifiers.new('Rolled plate thickness','SOLIDIFY')
solid.thickness=.004
tube('04 Gold lower edge',verts[-steps-1:],.008,gold,6)

# The two arch rims are open at the bottom. Keep the wearer visible all
# the way from the bridge to the chin, including the stock facial texture.
arch=[(.008,.182),(.010,.200),(.017,.215),(.029,.226),(.043,.232),
      (.059,.234),(.078,.232),(.096,.226),(.108,.217),(.115,.200)]
for sign,side in ((-1,'Left'),(1,'Right')):
    points=[lip(sign*x,z) for x,z in arch+cheek[2:]]
    points.append((points[-1][0]+sign*.005,points[-1][1]+.006,points[-1][2]+.001))
    tube('05 '+side+' gold eye and cheek edging',points,.0063,gold,5)
    # Fill only the little spandrels between the arched rim and circlet.
    top=arch+[(.123,.207),(.133,.227)]
    verts,faces=[],[]
    for j,(x,z) in enumerate(top):
        verts.extend([lip(sign*x,z),lip(sign*x,.240)])
        if j:faces.append((2*j-2,2*j,2*j+1,2*j-1))
    trim=mesh('06 '+side+' gold brow',verts,faces,gold,True)
    trim.modifiers.new('Gold thickness','SOLIDIFY').thickness=.004

# Compact gold bridge. The tip ends above the wearer's mouth.
def relief(name,outline,point,back,material):
    n=len(outline)
    vertices=outline+[point]+[(x,y+back,z) for x,y,z in outline]
    faces=[(i,(i+1)%n,n) for i in range(n)]
    faces.extend((i,n+1+i,n+1+(i+1)%n,(i+1)%n) for i in range(n))
    faces.append(tuple(reversed(range(n+1,2*n+1))))
    return mesh(name,vertices,faces,material)

relief('07 Tapered nasal',[(-.022,-.193,.236),(.022,-.193,.236),
       (.009,-.198,.189),(.007,-.205,.151),(0,-.208,.143),
       (-.007,-.205,.151),(-.009,-.198,.189)],(0,-.215,.198),.019,gold)
# A small diamond at the apex replaces the large forehead sun.
relief('08 Crown jewel',[(0,-.017,.414),(.028,-.047,.396),
       (0,-.087,.386),(-.028,-.047,.396)],(0,-.071,.406),.042,gold)

# Long, white primary feathers curl inward near the tip. Secondary feathers
# peel away successively lower down. Each is solid from all camera angles.
for sign,side in ((-1,'Left'),(1,'Right')):
    tube('09 '+side+' wing socket',[(sign*.164,-.022,.235),
         (sign*.185,-.015,.248),(sign*.204,-.006,.283)],.018,gold,8)
    for f in range(10):
        verts,faces=[],[]
        h=1-.079*f
        for row in range(7):
            t=row/6
            u=h*t
            spread=(.018*f+.020)*t**1.7
            x=.179+.079*math.sin(math.pi*.91*u)+spread*.64
            y=-.024+.052*u+.083*u*u+spread*.90
            z=.244+.543*u
            if row==6:
                verts.append((sign*x,y,z))
                for j in range(4):faces.append((20+j,20+(j+1)%4,24))
                continue
            width=(.017+.022*math.sin(math.pi*t**1.24))*(1-t**7)
            for dx,dy in ((-.80*width,-.6*width),(.005,-.006),
                          (.80*width,.6*width),(-.005,.006)):
                verts.append((sign*(x+dx),y+dy,z))
            if row:
                for j in range(4):
                    k=(row-1)*4+j
                    l=(row-1)*4+(j+1)%4
                    faces.append((k,l,l+4,k+4))
        faces.append((3,2,1,0))
        mesh('10 '+side+' white feather %02d'%(f+1),verts,faces,ivory)
for obj in collection.objects:
    bm = bmesh.new(); bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(obj.data); bm.free(); obj.data.update()
    if obj.name.startswith('01 '):
        inward = sum(p.normal.dot(p.center-Vector((0,0,.238))) for p in obj.data.polygons) < 0
    elif obj.name.startswith('03 '):
        inward = sum(p.normal.x*p.center.x+p.normal.y*p.center.y for p in obj.data.polygons) < 0
    elif obj.name.startswith('06 '):
        inward = sum(p.area*p.normal.y for p in obj.data.polygons)>0
    else:
        inward = False
    if inward:
        bm = bmesh.new(); bm.from_mesh(obj.data)
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces)); bm.to_mesh(obj.data); bm.free()
    obj.data.update()

# Reuse the unchanged stock human plate bitmap. Small coherent UV patches
# provide its silver, gold and pale metal, without painting replacement art.
image=bpy.data.images.load(str(OUT/'source-textures/humch0301.bmp'),check_existing=True)
for mat in (silver,gold,ivory):
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image
    tex.interpolation='Closest'
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
for obj in collection.objects:
    layer=obj.data.uv_layers.new(name='Original EQ plate metal')
    mat=obj.data.materials[0]
    for loop in obj.data.loops:
        x,y,z=obj.data.vertices[loop.vertex_index].co
        if mat==gold:u,v=(9.7+.57*math.sin(31*x))/64,(2.7+.63*math.sin(57*z))/128
        elif mat==ivory:u,v=(5.5+.65*math.sin(20*y))/64,(21.5+1.2*math.sin(17*z))/128
        else:u,v=(14+29*x)/64,(39+8*math.cos(13*z))/128
        layer.data[loop.index].uv=(u,1-v)

# Visible studio, intentionally separate from export geometry.
def studio_obj(name,data,location):
    obj=bpy.data.objects.new(name,data);stage.objects.link(obj);obj.location=location;return obj
def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
cam=studio_obj('Helmet inspection camera',bpy.data.cameras.new('Helmet inspection camera'),(1.65,-2.9,1.3))
cam.data.type='ORTHO';cam.data.ortho_scale=.97;aim(cam,(0,0,.40));scene.camera=cam
for name,loc,power,size in [('Key',(-1.4,-2,2.3),160,2),('Fill',(1.5,-1.1,.8),100,1.8),('Rim',(0,1.4,1.8),230,1.4)]:
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
    obj=studio_obj(name,data,loc);aim(obj,(0,0,.5))
world=bpy.data.worlds.new('Helmet charcoal studio');world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.035,.047,.065,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.45;scene.world=world
scene.render.engine='CYCLES';scene.cycles.samples=32
scene.render.resolution_x=900;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(OUT/'helmet-three-quarter.png')
for obj in scene.objects:obj.select_set(False)
for obj in collection.objects:obj.select_set(True)
bpy.context.view_layer.objects.active=shell
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_distance=1.2
        area.spaces.active.region_3d.view_location=(0,0,.40)
        area.spaces.active.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        area.spaces.active.shading.type='MATERIAL'
image.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'winged-paladin-source.blend'),compress=True)
result={'scene':scene.name,'mesh_objects':len(collection.objects),'blend':str(OUT/'winged-paladin-source.blend'),'status':'editable_mesh_draft_not_game_integrated'}

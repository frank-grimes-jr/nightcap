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
shadow = material('Interior Darkened Steel', (0.022, 0.027, 0.033), 0.15, 0.64)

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
    for i, point in enumerate(points):
        direction = Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)])
        direction.normalize()
        axis = direction.cross(Vector((0, 0, 1)))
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
    faces.extend([tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))])
    return mesh(name, verts, faces, mat, True)

N=40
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
tube('02 Gold brow circlet',[(0.177*math.sin(2*math.pi*j/N),-0.192*math.cos(2*math.pi*j/N),0.238) for j in range(N+1)],.006,gold)

# Wraparound back and cheek plates; the mask overlaps both front edges.
verts,faces=[],[]
steps=32
for row in range(2):
    for j in range(steps+1):
        t=math.radians(37+286*j/steps)
        lower=.037+.015*math.cos(t)
        radius=1.0 if row==0 else 1.07
        verts.append((.175*radius*math.sin(t),-.19*radius*math.cos(t),.237 if row==0 else lower))
for j in range(steps):
    faces.append((j,j+1,j+steps+2,j+steps+1))
shell=mesh('03 Flared cheek and neck plates',verts,faces,silver,True)
solid=shell.modifiers.new('Forged plate thickness','SOLIDIFY');solid.thickness=.005
tube('04 Gold lower edge',verts[steps+1:],.005,gold)
for side,j in (('R',0),('L',steps)):
    tube('05 '+side+' face edge',[verts[j],verts[j+steps+1]],.005,gold)

# Closed mask. Rows follow the cheek guard flare. The centre keel runs
# from the arched brow to a point below the rolled lower rim.
def mask_y(x,z):
    return -.216 + .052*(abs(x)/.112)**1.45 + .016*abs(z-.148)/.148

def embossed(name, verts, faces, mat, perimeter, depth):
    # Close the relief back into the supporting plate so its profile remains
    # solid from below and at grazing angles. Keep the front's crisp facets.
    n=len(verts)
    verts=list(verts)+[(x,y+depth,z) for x,y,z in verts[:perimeter]]
    walls=[(i,n+i,n+(i+1)%perimeter,(i+1)%perimeter) for i in range(perimeter)]
    return mesh(name,verts,faces+walls+[tuple(reversed(range(n,n+perimeter)))],mat)

def panel(name, points, mat, depth=.0):
    vertices=[(x,mask_y(x,z)-depth,z) for x,z in points]
    return embossed(name,vertices,[tuple(range(len(vertices)))],mat,len(vertices),depth+.005)

for sign,side in ((-1,'L'),(1,'R')):
    vertices=[]
    faces=[]
    for z,drop in ((.247,0),(.201,0),(.155,0),(.092,0),(.049,.041)):
        for fx in (0,.19,.50,.79,1,1.18):
            x=sign*fx*(.104+.009*(.247-z)/.198)
            h=z-drop*max(0,1-fx**1.5)
            vertices.append((x,mask_y(x,h),h))
    for i in range(4):
        for j in range(5):
            k=i*6+j
            faces.append((k,k+6,k+7,k+1))
    mesh('06 '+side+' sealed visor',vertices,faces,silver)
    # Dark inset eyes have an opaque backing even with the face removed.
    def relief(name, points, mat, depth):
        return panel(name+' '+side,[(x*sign,z) for x,z in points],mat,depth)
    relief('07 Eye recess',[(.010,.205),(.096,.227),(.091,.195),(.068,.181),(.025,.177)],shadow,.006)
    relief('07 Eye glint',[(.023,.194),(.084,.210),(.071,.198),(.034,.190)],ivory,.009)
    relief('07 Swept gold brow',[(0,.224),(.093,.248),(.122,.236),(.091,.225),(.012,.201)],gold,.011)
    relief('07 Malar flange',[(.021,.168),(.066,.174),(.098,.191),(.093,.165),(.051,.135)],ivory,.006)
    # Three raked breathing slots. Their upper edge follows the cheek.
    for j in range(3):
        x=.023+.023*j
        z=.040+.012*j
        relief('07 Vent '+str(j),[(x,z), (x+.009,z+.007), (x+.019,.127+.011*j),
                                   (x+.007,.120+.011*j)],shadow,.006)
    rim=[(abs(x)*sign,y-.004,h) for x,y,h in vertices[-6:-1]]
    tube('07 '+side+' chin piping',rim,.005,gold,5)
    relief('07 Dawn ray',[(.006,.031),(.018,.138),(.008,.165),(0,.132)],gold,.008)
# Faceted golden nasal and the eight-ray dawn emblem on the brow.
embossed('07 Gold central ridge',[(-.023,-.223,.235),(0,-.239,.264),(.023,-.223,.235),
     (.014,-.232,.157),(0,-.235,.118),(-.014,-.232,.157),(0,-.252,.184)],
     [(i,(i+1)%6,6) for i in range(6)],gold,6,.060)
def crown_y(x,z):
    return -.19*math.sqrt(max(.001,1-(x/.175)**2-((z-.238)/.165)**2))
for j in range(8):
    a=j*math.pi/4
    reach=(.098 if j==0 else .054 if j==4 else .072 if j%2==0 else .052)
    def ray_point(r,offset,raise_by):
        x=r*math.sin(a)+offset*math.cos(a)
        z=.293+r*math.cos(a)-offset*math.sin(a)
        return (x,crown_y(x,z)-raise_by,z)
    ray=[ray_point(.014,-.011,.012),ray_point(reach,0,.013),
         ray_point(.014,.011,.012),ray_point(.028,0,.024)]
    embossed('08 Dawn star ray '+str(j),ray,[(0,1,3),(1,2,3),(2,0,3)],gold,3,.030)
def medallion(name,centre,u,v,radius,mat):
    axis=Vector(u).cross(Vector(v)).normalized()
    points=[Vector(centre)+radius*(Vector(u)*math.cos(i*math.pi/6)+
            Vector(v)*math.sin(i*math.pi/6)) for i in range(12)]
    points.append(Vector(centre)+axis*radius*.38)
    embossed(name,points,[(i,(i+1)%12,12) for i in range(12)],mat,12,.013 if mat==ivory else .048)
medallion('08 Sun bezel',(0,-.209,.293),(1,0,0),(0,0,1),.030,gold)
medallion('08 Light well',(0,-.218,.293),(1,0,0),(0,0,1),.017,ivory)

# A compact fan of six forged feathers. Each has a raised spine and two
# beveled faces. Stagger the tips backward and outward from the temple.
for sign,side in ((-1,'L'),(1,'R')):
    tube('09 '+side+' gold socket',[(sign*.168,0,.226),(sign*.194,0,.274),
                                   (sign*.204,.014,.318)],.022,gold,8)
    medallion('09 '+side+' temple boss',(sign*.184,-.030,.256),(1,0,0),(0,0,1),.035,gold)
    medallion('09 '+side+' stud',(sign*.184,-.044,.256),(1,0,0),(0,0,1),.018,ivory)
    for f in range(6):
        verts,faces=[],[]
        for row in range(8):
            t=row/7
            x=.187+.002*f + (.045+.014*f)*t + .023*math.sin(math.pi*t)
            y=-.009+.004*f + (.052+.033*f)*t*t
            z=.265+(.370-.043*f)*t
            width=(.014+.004*f)*(1-t**5)+.014*math.sin(math.pi*t)
            # Diamond section, tapered to a single tip.
            if row==7:
                verts.append((sign*x,y,z))
                for j in range(4):faces.append((24+j,24+(j+1)%4,28))
            else:
                for dx,dy in ((-.65*width,-width),(.006,-.005),(.65*width,width),(-.006,.005)):
                    verts.append((sign*(x+dx),y+dy,z))
                if row:
                    for j in range(4):
                        k=(row-1)*4+j;l=(row-1)*4+(j+1)%4
                        faces.append((k,l,l+4,k+4))
        faces.append((3,2,1,0))
        mesh('10 '+side+' pinion '+str(f),verts,faces,ivory)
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
for mat in (silver,gold,ivory,shadow):
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image
    tex.interpolation='Closest'
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
for obj in collection.objects:
    layer=obj.data.uv_layers.new(name='Original EQ plate metal')
    mat=obj.data.materials[0]
    for loop in obj.data.loops:
        x,y,z=obj.data.vertices[loop.vertex_index].co
        if mat==shadow:u,v=27.5/64,115.5/128
        elif mat==gold:u,v=(10+3*math.sin(24*x))/64,(3+1.4*math.sin(30*z))/128
        elif mat==ivory:u,v=(4+7*y)/64,(16+17*z)/128
        elif obj.name.startswith('06 '):u,v=(6+15*abs(x)/.14)/64,(14+27*abs(.23-z)/.24)/128
        else:u,v=.035+.25*(x+.3)/.6,.20+.20*z/1.1
        layer.data[loop.index].uv=(u,1-v)

# Visible studio, intentionally separate from export geometry.
def studio_obj(name,data,location):
    obj=bpy.data.objects.new(name,data);stage.objects.link(obj);obj.location=location;return obj
def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
cam=studio_obj('Helmet inspection camera',bpy.data.cameras.new('Helmet inspection camera'),(1.65,-2.9,1.3))
cam.data.type='ORTHO';cam.data.ortho_scale=.83;aim(cam,(0,0,.32));scene.camera=cam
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
        area.spaces.active.region_3d.view_location=(0,0,.32)
        area.spaces.active.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        area.spaces.active.shading.type='MATERIAL'
image.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'winged-paladin-source.blend'),compress=True)
result={'scene':scene.name,'mesh_objects':len(collection.objects),'blend':str(OUT/'winged-paladin-source.blend'),'status':'editable_mesh_draft_not_game_integrated'}

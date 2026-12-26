"""Blender background preview. The NPC figures, lighting and cave are stand-ins."""
import bpy
import math
import random
import sys
from pathlib import Path
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from gilded_models import model, COLORS
from gilded_court import DECOR, roster, CENTER, ROOT

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 6
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.render.resolution_x, scene.render.resolution_y = 1450, 870
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new('Cave fill')
scene.world.color = (.16,.19,.24)
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
rng = random.Random(14)


def mat(hexcode, metal=0, glow=0):
    m=bpy.data.materials.new(hexcode)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    color=tuple((k/255)**2.2 for k in bytes.fromhex(hexcode))+(1,)
    bs.inputs['Base Color'].default_value=color
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=.31 if metal else .64
    bs.inputs['Emission Color'].default_value=color
    bs.inputs['Emission Strength'].default_value=glow
    return m


palette=[mat(c, .64 if 5<=i<=10 else .1, 1.15 if i==12 else .16 if 7<=i<=10 else 0)
         for i,c in enumerate(COLORS)]
stone=mat('51444a')
nodes=stone.node_tree.nodes
noise=nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=2
noise.inputs['Detail'].default_value=5
bump=nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value=.55
bump.inputs['Distance'].default_value=.15
links=stone.node_tree.links
links.new(nodes.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs['Vector'])
links.new(noise.outputs['Fac'],bump.inputs['Height'])
links.new(bump.outputs[0],nodes['Principled BSDF'].inputs['Normal'])


def mesh(label, faces):
    obj=bpy.data.meshes.new(label)
    obj.from_pydata([v for c,t in faces for v in t],[],[(j,j+1,j+2) for j in range(0,3*len(faces),3)])
    for m in palette:
        obj.materials.append(m)
    for f,(c,t) in zip(obj.polygons,faces):
        f.material_index=c
    obj.update()
    return obj


def lamp(x,y,z,power,color,size):
    data=bpy.data.lights.new('Cavern light','POINT')
    data.energy=power
    data.color=color
    data.shadow_soft_size=size
    ob=bpy.data.objects.new('Cavern light',data)
    scene.collection.objects.link(ob)
    ob.location=(x,y,z)


models={key:mesh(key,model(key)) for key in sorted(set(k for k,x,y in DECOR))}
for key,x,y in DECOR:
    ob=bpy.data.objects.new(key,models[key])
    scene.collection.objects.link(ob)
    ob.location=(x,y,0)
    if key in ('NCGHOARD','NCGBARS'):
        lamp(x,y+3,5,530,(1,.48,.105),1.4)
    if key=='NCGFLAG':
        lamp(x,y,14,930,(.1,.83,.75),1.4)
lamp(0,-31,14,8000,(1,.62,.25),5)
lamp(-17,-10,22,10500,(1,.73,.5),8)
lamp(18,14,20,10500,(.58,.79,1),9)
lamp(0,29,17,7500,(1,.63,.3),8)
bpy.ops.mesh.primitive_plane_add(size=280)
bpy.context.object.data.materials.append(stone)


def sphere(loc,scale,m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,location=loc)
    ob=bpy.context.object
    ob.scale=scale
    ob.data.materials.append(m)
    return ob


for i in range(64):
    for x,y in [(rng.uniform(-58,58),-56),(rng.choice([-51,51]),rng.uniform(-50,32))]:
        s=rng.uniform(4,10)
        ob=sphere((x,y,rng.uniform(2,21)),(s,s,1.9*s),stone)
        ob.rotation_euler[2]=rng.random()*5
for loc,scale in [((0,-69,20),(90,9,48)),((0,0,63),(130,130,12)),
                  ((62,0,20),(10,100,44)),((-62,0,20),(10,100,44))]:
    sphere(loc,scale,stone)
skin=mat('be8262')
for p in roster():
    x,y=p['x']-CENTER[0],p['y']-CENTER[1]
    h=p['size']/6
    a=p['heading']*math.pi/256
    fabric=mat(p['rgb'].hex(),.45 if p['texture']==3 else .05)
    def at(dx,dy,z):
        return (x+h*(dx*math.cos(a)+dy*math.sin(a)), y+h*(dy*math.cos(a)-dx*math.sin(a)),z*h)
    def cone(r,b,z,d,m):
        bpy.ops.mesh.primitive_cone_add(vertices=10,radius1=r*h,radius2=b*h,depth=h*d,location=at(0,0,z))
        bpy.context.object.data.materials.append(m)
    for s in (-1,1):
        sphere(at(.36*s,0,1),(.31*h,.36*h,h),palette[11])
        sphere(at(.9*s,0,3.6),(.26*h,.29*h,.85*h),fabric)
        sphere(at(.85*s,0,4.26),(.45*h,.44*h,.37*h),palette[7])
        sphere(at(.9*s,.1,2.86),(.22*h,.22*h,.32*h),palette[5])
    cone(.94,.62,1.87,2.6,fabric)
    cone(.68,.91,3.77,1.52,fabric)
    cone(.72,.72,3.03,.24,palette[8])
    cone(.96,.95,.63,.14,palette[7])
    cone(.63,.48,4.65,.24,palette[7])
    sphere(at(0,0,5.29),(.49*h,.48*h,.65*h),skin)
    sphere(at(0,-.14,5.57),(.54*h,.51*h,.51*h),palette[15 if p['gender'] else 11])
    cone(.54,.54,5.62,.13,palette[8])
    for s in (-1,1):
        sphere(at(.17*s,.43,5.33),(.055*h,.052*h,.052*h),palette[11])

out=ROOT/'docs/economy/gilded-court'
out.mkdir(parents=True, exist_ok=True)
bpy.ops.object.camera_add(location=(3,72,29))
cam=bpy.context.object
scene.camera=cam
cam.rotation_euler=(Vector((0,-6,3))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=26
scene.render.filepath=str(out/'court.png')
bpy.ops.render.render(write_still=True)

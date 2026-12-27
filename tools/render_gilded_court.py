"""Render exported Lantern 0.1.7 meshes, materials and tile UVs, never substitute proxy props.

blender -b --factory-startup -P render_gilded_court.py -- <Exports/ecommons> <output>
Keep the local Lantern study directory beside the blend. Textures remain linked.
"""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gilded_court import CENTER, DECOR

parser = argparse.ArgumentParser()
parser.add_argument('export',type=Path)
parser.add_argument('output',type=Path)
parser.add_argument('--old',action='store_true',help='Compare the former palette at the intended presentation angle')
parser.add_argument('--width',type=int,default=1440)
parser.add_argument('--views',nargs='+',default=['court','approach','treasury','crest'])
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
args.output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 5
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 2
scene.render.resolution_x = args.width
scene.render.resolution_y = round(args.width*9/16)
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new('Tunnel')
scene.world.color = (.08,.07,.055)
scene.view_settings.view_transform = 'Khronos PBR Neutral'
materials = {}


def material(path):
    if path in materials:
        return materials[path]
    m = bpy.data.materials.new(path.stem)
    m.use_nodes = True
    tree = m.node_tree
    bs = tree.nodes.get('Principled BSDF')
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(path))
    tex.location = (-460,300)
    tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    # A small ambient component keeps shadowed surfaces legible. All
    # material detail, including metal highlights, is in the game bitmap.
    tree.links.new(tex.outputs['Color'],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value = .105
    bs.inputs['Roughness'].default_value = .93
    bs.inputs['Specular IOR Level'].default_value = .035
    materials[path] = m
    return m


def load_model(root, name, zone=False):
    images = {}
    for line in (root/'MaterialLists'/(name+'.txt')).read_text().splitlines():
        if not line.startswith('#') and ':' in line:
            slot, info, *_ = line.split(',')
            images[int(slot)] = info.split(':')[1]
    vertices, uvs, tris, ids = [],[],[],[]
    for line in (root/'Meshes'/(name+'.txt')).read_text().splitlines():
        code,*fields = line.split(',')
        if code=='v':
            north,height,west = map(float,fields)
            if zone:
                north -= CENTER[1]
                west -= CENTER[0]
            vertices.append((north,west,height) if args.old and not zone else (-west,north,height))
        if code=='uv':
            uvs.append(tuple(map(float,fields)))
        if code=='i':
            slot,a,b,c = map(int,fields)
            if zone:
                xyz = [vertices[k] for k in (a,b,c)]
                if not any(abs(x)<610 and abs(y)<670 and -30<=z<=90 for x,y,z in xyz):
                    continue
                if slot not in images:
                    continue
            tris.append((c,b,a))
            ids.append(slot)
    assert len(vertices)==len(uvs)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],tris)
    palette = sorted(set(ids))
    for slot in palette:
        mesh.materials.append(material(root/'Textures'/(images[slot]+'.png')))
    uv = mesh.uv_layers.new(name='Lantern UV')
    for poly,slot in zip(mesh.polygons,ids):
        poly.material_index = palette.index(slot)
        for i in poly.loop_indices:
            uv.data[i].uv = uvs[mesh.loops[i].vertex_index]
    mesh.update()
    print(name,len(tris),'triangles',*[images[s] for s in palette],flush=True)
    return mesh


def add(name,data,position,group=None):
    ob = bpy.data.objects.new(name,data)
    (group or scene.collection).objects.link(ob)
    ob.location = position
    return ob


def lamp(name,loc,energy,color,radius):
    light = bpy.data.lights.new(name,'POINT')
    light.energy,light.color,light.shadow_soft_size = energy,color,radius
    add(name,light,loc)


court = bpy.data.collections.new('Gilded Court')
scene.collection.children.link(court)
meshes = {}
for key,x,y in DECOR:
    if key not in meshes:
        meshes[key] = load_model(args.export/'Objects',key.lower())
    add(key,meshes[key],(-x,y,0),court)
zone = args.export/'Zone'
if args.old:
    zone = args.export.parents[2]/'study/Exports/ecommons/Zone'
add('East Commonlands',load_model(zone,'ecommons',True),(0,0,0))
# Fixed review lights for the entire gallery, identical in the comparison.
lamp('West',(-28,9,15),8300,(1,.8,.66),4)
lamp('Crossing',(14,-8,20),13400,(.81,.86,1),6)
lamp('Gallery',(-12,-26,19),10200,(1,.83,.69),5)
lamp('Approach',(12,38,15),8400,(1,.91,.88),4)
lamp('East',(38,14,19),8200,(.87,.90,1),7)
lamp('Far passage',(-59,-31,14),7000,(1,.54,.25),8)
views = {
    'court': ((-3,67,11),(0,-14,4.5),28),
    'approach': ((-3,35,5.7),(0,-9,5.1),24),
    'treasury': ((23,18,6.4),(34,9.5,2.45),37),
    'crest': ((8,-13,7),(0,-40,8.2),32),
    'coffer': ((6,-6.5,6.55),(15,-17,2),41),
    'entry': ((4,40,8.0),(17,21,7.1),26),
    'mint': ((9,31,4.5),(15,22,1.75),37),
}
for name,(eye,target,lens) in views.items():
    camera = add(name,bpy.data.cameras.new(name),eye)
    camera.rotation_euler = (Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens = lens
    if name == 'court':
        scene.camera = camera
bpy.ops.wm.save_as_mainfile(filepath=str(args.output/'Gilded Court.blend'),relative_remap=True)
for name in args.views:
    scene.camera = bpy.data.objects[name]
    scene.render.filepath = str(args.output/(name+'.png'))
    bpy.ops.render.render(write_still=True)

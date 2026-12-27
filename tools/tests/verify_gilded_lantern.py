"""Compare the finished client archive as read by Lantern with the Court source."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from gilded_archive import NAMES, ordered
from gilded_court import DECOR


def check(root, name):
    def lines(folder):
        for row in (root/folder/(name.lower()+'.txt')).read_text().splitlines():
            if row and not row.startswith('#'):
                yield row.split(',')

    material = {}
    for slot,entry,*_ in lines('MaterialLists'):
        image = entry.split(':')[1]
        if not (root/'Textures'/(image+'.png')).is_file():
            raise ValueError('Missing Lantern image '+image)
        material[int(slot)] = image
    points,uv,triangles = [],[],[]
    for code,*data in lines('Meshes'):
        if code == 'v':
            north,z,west = map(float,data)
            points.append(tuple(round(k*1024) for k in (-west,north,z)))
        if code == 'uv':
            uv.append(tuple(round(float(t)*256) for t in data))
        if code == 'i':
            slot,a,b,c = map(int,data)
            triangles.append((material[slot],(c,b,a)))
    source = ordered(name)
    if len(source)!=len(triangles) or len(points)!=len(uv):
        raise ValueError(name+' mesh length mismatch')
    for i,((image,indices),face) in enumerate(zip(triangles,source)):
        expected = [tuple(round(x*1024) for x in v) for v in face.points]
        if (face.image != image or expected != [points[j] for j in indices]
                or tuple(uv[j] for j in indices)!=face.uv):
            raise ValueError(f'{name} face {i} texture, position or UV mismatch')
    return Counter(image for image,_ in triangles)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('objects',type=Path,help='Lantern 0.1.7 Exports/ecommons/Objects')
    objects = cli.parse_args().objects
    results = {name:check(objects,name) for name in NAMES}
    total = sum(sum(results[key].values()) for key,_,_ in DECOR)
    print(json.dumps(dict(triangles_per_material=results,placed_triangles=total),indent=2))

"""Transform only the two verified Nightcap skin files in a private output directory."""
import argparse
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
from client_reliquary_ui import add_clickies_button, add_reliquary


PINS = {
    'equi_inventory.xml': 'a026e8ad38023a356ec933f7fcac7a107646b0798c182a9c61082f90072c112d',
    'equi_petinfowindow.xml': '306734eeaf42ffceb8f7a4586d8c0e8348fc95abccbc6930edf7b2a1542cb41b',
}


def update(name, raw):
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError('Review the latest signed skin before updating '+name)
    doc = ET.fromstring(raw)
    if name == 'equi_inventory.xml':
        add_clickies_button(doc)
        button = doc.find("Button[@item='NCR_Open']")
        piece = b'<Pieces>NCR_Open</Pieces>'
        location = raw.index(b'</Page>', raw.index(b'<Page item="IW_InvPage"'))
        edited = raw[:location]+piece+raw[location:]
        addition = ET.tostring(button)
    else:
        first = len(doc)
        add_reliquary(doc)
        edited = raw
        addition = b'\n'.join(ET.tostring(el) for el in list(doc)[first:])
    end = edited.rindex(b'</XML>')
    result = edited[:end]+addition+b'\n'+edited[end:]
    def shape(node):
        return node.tag, node.attrib, (node.text or '').strip(), [shape(child) for child in node]
    assert shape(ET.fromstring(result)) == shape(doc)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('skin', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if not args.skin.is_dir() or args.output.resolve().is_relative_to(args.skin.resolve()):
        parser.error('Stage separately from the installed skin.')
    results = {name:update(name,(args.skin/name).read_bytes()) for name in PINS}
    args.output.mkdir(parents=True,exist_ok=True)
    for name, data in results.items():
        path = args.output/name
        if not path.exists():
            with path.open('xb') as output:
                output.write(data)
        if path.read_bytes()!=data:
            raise ValueError('Existing candidate differs. Choose a fresh output path.')
        print(name,hashlib.sha256(data).hexdigest())

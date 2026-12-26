"""Generate client spell/UI assets in a separate staging directory; never install.

RoF2 field indices are verified against the spells_new repository/export schema.
The input client remains read-only. The signed launcher installs the output later.
Classic robe geometry requires tools/classic-robes-requirements.txt at build time.
"""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from client_pet_armor_ui import add_pet_page
from client_character_stats_ui import add_character_stats
from client_pet_management_ui import add_pet_management
from client_merchant_ui import add_sell_all
from client_target_ui import add_target_details
from client_item_notes_ui import add_item_notes
from client_bazaar_ui import add_bazaar_panel
from client_tradeskill_ui import add_crafting
from client_advanced_loot_ui import add_advanced_loot
from client_reliquary_ui import add_clickies_button, add_reliquary
from client_hub_models import add_models, MODELS
from client_ecommons_hub import recall_spell, hub_files, ROOT
from client_lavastorm import lavastorm_files
from generate_pet_spell_catalog import SOURCE_SHA256
from build_winged_helmet_client import helmet_files
from fiery_defender_flames import defender_archive
from epic05 import load_catalog as epic05_catalog, spell_fields as epic05_fields
from rabid_bear import client_spells as rabid_bear_spells, ILLUSION as RABID_ILLUSION, ILLUSION_NAME as RABID_ILLUSION_NAME
from pet_support_spells import client_spells as pet_support_spells
from pet_content import client_spells as pet_fragment_spells, client_rows as pet_fragment_rows
from wpm_content import client_spells as wpm_spells, client_rows as wpm_rows
from client_spell_cast_times import repair_cast_times


def restore_spell_classes(raw, original):
    if hashlib.sha256(original).hexdigest() != SOURCE_SHA256:
        raise ValueError('Unreviewed original spell eligibility source')
    if any(line.startswith(b'42604^') for line in raw.splitlines()):
        # Accept only the exact independently generated recall afterimage; its
        # custom ID is not part of the original class catalog.
        arrival = json.loads((ROOT/'docs/ecommons-hub/plan.json').read_bytes())['arrival']
        recall_spell(raw, arrival)
    epic_rows = {str(key): row.decode('latin1') for key, row in epic05_fields(epic05_catalog()).items()}
    fragment_rows = {**pet_fragment_rows(), **wpm_rows()}
    native = {}
    for line in original.decode('latin1').splitlines():
        fields = line.split('^')
        if len(fields) == 230 and fields[:2] == ['99001', 'Ancient Attunement']:
            continue
        if len(fields) != 237 or fields[0] in native:
            raise ValueError('Malformed original spell catalog')
        native[fields[0]] = fields
    output, changed, seen = [], [], set()
    for line in raw.decode('latin1').splitlines(keepends=True):
        ending = '\r\n' if line.endswith('\r\n') else '\n' if line.endswith('\n') else ''
        fields = (line[:-len(ending)] if ending else line).split('^')
        if len(fields) != 237 or fields[0] in seen:
            raise ValueError('Malformed or duplicate packaged spell')
        seen.add(fields[0])
        if fields[0] in fragment_rows:
            if '^'.join(fields) != fragment_rows[fields[0]]:
                raise ValueError('Fragment spell differs from reviewed content: '+fields[0])
            output.append('^'.join(fields)+ending)
            continue
        if fields[0] in epic_rows:
            if '^'.join(fields) != epic_rows[fields[0]]:
                raise ValueError('Epic 0.5 spell differs from the reviewed catalog: '+fields[0])
            output.append('^'.join(fields)+ending)
            continue
        if fields[0] == '42604':
            output.append('^'.join(fields)+ending)
            continue
        source = native.get(fields[0])
        # The generated hub recall is independently reviewed and applied after
        # this transform. Every ordinary packaged spell must match native identity.
        renamed_rabid = int(fields[0]) == RABID_ILLUSION and fields[1] == RABID_ILLUSION_NAME and source and source[1] == 'Rabid Bear Effect'
        if not source or (fields[1] != source[1] and not renamed_rabid):
            raise ValueError('Packaged spell identity differs from the original: '+fields[0])
        if fields[104:120] != source[104:120]:
            changed.append(int(fields[0]))
            fields[104:120] = source[104:120]
        output.append('^'.join(fields)+ending)
    if not seen:
        raise ValueError('Empty packaged spell file')
    return ''.join(output).encode('latin1'), changed


def instant_dots(raw):
    output, changed, seen = [], [], set()
    for number, line in enumerate(raw.decode('latin1').splitlines(keepends=True), 1):
        ending = '\r\n' if line.endswith('\r\n') else '\n' if line.endswith('\n') else ''
        body = line[:-len(ending)] if ending else line
        fields = body.split('^')
        if len(fields) != 237:
            raise ValueError(f'Expected 237 RoF2 fields at line {number}')
        try:
            spell_id, cast, formula, duration, good = [int(fields[i]) for i in (0,13,16,17,83)]
            effects = [int(v) for v in fields[86:98]]
            bases = [int(v) for v in fields[20:32]]
        except ValueError as error:
            raise ValueError(f'Non-numeric spell policy field at line {number}') from error
        if spell_id < 0 or spell_id in seen or cast < 0:
            raise ValueError(f'Invalid or duplicate spell at line {number}')
        seen.add(spell_id)
        # CalcBuffDuration_formula treats buffduration=0 as no duration cap.
        timed = 1 <= formula <= 15 or formula in (50,51) or formula >= 200
        dot = not good and timed and any(effect in (0,334) and base < 0 for effect,base in zip(effects,bases))
        if dot and cast:
            fields[13] = '0'
            changed.append(spell_id)
        output.append('^'.join(fields) + ending)
    if not seen:
        raise ValueError('Empty spell file')
    return ''.join(output).encode('latin1'), changed


def ui_xml(raw, kind):
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    root = ET.fromstring(raw, parser=parser)
    if kind == 'inventory':
        labels = root.findall("Label[@item='IW_Class']")
        if len(labels) != 1 or labels[0].findtext('EQType') != '3':
            raise ValueError('Unsupported inventory class label')
        labels[0].find('EQType').text = '10001'
        labels[0].find('Text').text = 'Classes loading'
        add_pet_page(root)
        add_clickies_button(root)
        if root.find("Page[@item='IW_StatPage']") is not None:
            add_character_stats(root)
    elif kind == 'pets':
        add_pet_management(root)
        add_advanced_loot(root)
        add_reliquary(root)
    elif kind == 'tradeskill':
        add_crafting(root)
    elif kind == 'bazaar':
        add_bazaar_panel(root)
    elif kind == 'merchant':
        add_sell_all(root)
    elif kind == 'target':
        add_target_details(root)
    elif kind == 'item_notes':
        add_item_notes(root)
    elif kind == 'aa':
        for name in ('AAW_GeneralList','AAW_ArchList','AAW_ClassList','AAW_SpecialList'):
            matches = root.findall(f"Listbox[@item='{name}']")
            if len(matches) != 1:
                raise ValueError('Missing or duplicate AA list')
            node = matches[0]
            headings = [column.findtext('Heading') for column in node.findall('Columns')]
            if headings != ['Title','Cur/Max','Cost','Category']:
                raise ValueError('Unsupported AA column layout')
            column = ET.SubElement(node, 'Columns')
            ET.SubElement(column, 'Width').text = '180'
            ET.SubElement(column, 'Heading').text = 'Class'
            column = ET.SubElement(node, 'Columns')
            ET.SubElement(column, 'Width').text = '200'
            ET.SubElement(column, 'Heading').text = 'Recommended'
            scroll = node.find('Style_HScroll')
            if scroll is None:
                scroll = ET.SubElement(node,'Style_HScroll')
            scroll.text = 'true'
        screens = root.findall("Screen[@item='AAWindow']")
        if len(screens) != 1:
            raise ValueError('Missing AA window')
        # Widen the lists' actual containers, not just the outer window.
        tab = root.find("TabBox[@item='AAW_Subwindows']")
        pages = [root.find(f"Page[@item='{name}']") for name in
                 ('AAW_GeneralPage','AAW_ArchetypePage','AAW_ClassPage','AAW_SpecialPage')]
        if tab is None or any(page is None for page in pages):
            raise ValueError('Unsupported AA tab/page layout')
        for node in [screens[0], tab, *pages, root.find("STMLbox[@item='AAW_Description']")]:
            if node is None or node.find('Size/CX') is None:
                raise ValueError('Missing AA container size')
            size = node.find('Size/CX')
            size.text = str(int(size.text) + 380)
        for node in root:
            x = node.find('Location/X')
            if x is not None and (int(x.text) >= 490 or node.get('item') in ('AAW_Timer','AAW_Count')):
                x.text = str(int(x.text) + 380)
        from copy import deepcopy
        train = root.find("Button[@item='AAW_TrainFilter']")
        if train is None:
            raise ValueError('Missing native AA filter')
        recommended = deepcopy(train)
        recommended.set('item','NC_AARecommended')
        recommended.find('ScreenID').text = 'NC_AARecommended'
        recommended.find('Text').text = 'Recommended AA'
        recommended.find('TooltipReference').text = 'Show a short list of useful next purchases for your held classes'
        recommended.find('Location/X').text = '95'
        recommended.find('Size/CX').text = '140'
        root.append(recommended)
        ET.SubElement(screens[0],'Pieces').text = 'NC_AARecommended'
        for name in ('AAW_PassiveFilter','AAW_ExpansionFilter','AAW_CatigoryFilter','AAW_ResetFilter'):
            node = root.find(f"*[@item='{name}']")
            if node is None:
                raise ValueError('Missing native AA filter control')
            x = node.find('Location/X')
            x.text = str(int(x.text)+145)
        label=ET.SubElement(root,'Label',item='NC_AARecommendationStatus')
        for tag,value in [('ScreenID','NC_AARecommendationStatus'),('Font','2'),('Text','Select Recommended AA for a starter shortlist'),('NoWrap','true')]:
            ET.SubElement(label,tag).text=value
        location=ET.SubElement(label,'Location')
        ET.SubElement(location,'X').text='5'; ET.SubElement(location,'Y').text='472'
        size=ET.SubElement(label,'Size')
        ET.SubElement(size,'CX').text='970'; ET.SubElement(size,'CY').text='20'
        color=ET.SubElement(label,'TextColor')
        for channel in ('R','G','B'): ET.SubElement(color,channel).text='220'
        ET.SubElement(screens[0],'Pieces').text='NC_AARecommendationStatus'
        height=screens[0].find('Size/CY')
        if height is None: raise ValueError('Missing AA window height')
        height.text=str(int(height.text)+28)
    else:
        raise ValueError('Unknown UI asset')
    return serialize_ui(root)


def serialize_ui(root):
    # RoF2's reader needs the stock lexical Schema declaration. ElementTree
    # otherwise emits ns0:Schema and drops xmlns:dt, which made the game reject
    # the entire skin and silently fall back to Default.
    for schema in root.findall('{EverQuestData}Schema'):
        schema.tag = 'Schema'
        schema.set('xmlns', 'EverQuestData')
        schema.set('xmlns:dt', 'EverQuestDataTypes')
    ET.indent(root, space='\t')
    # RoF2 ParseTag rejects numeric character references (e.g. &#8212;).
    # Encoding directly as us-ascii would silently create those references.
    try:
        body = ET.tostring(root, encoding='unicode', xml_declaration=False).encode('ascii')
    except UnicodeEncodeError as error:
        raise ValueError('RoF2 UI requires ASCII text; numeric character references are unsupported') from error
    return b'<?xml version="1.0" encoding="us-ascii" ?>\n' + body


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--lavastorm', required=True, type=Path, help='reviewed Classic lavastorm.s3d (read only)')
    parser.add_argument('--spell-source', type=Path, help='pinned original spells_us.txt; defaults to client Downloads')
    args = parser.parse_args()
    client, output = args.client.resolve(), args.output.resolve()
    if output == client or client in output.parents or output in client.parents:
        raise ValueError('Output and original client must be separate trees')
    if output.exists():
        raise ValueError('Refusing to overwrite an existing asset generation')
    raw = (client/'spells_us.txt').read_bytes()
    original = (args.spell_source or client/'Downloads/spells_us.txt').read_bytes()
    spells, restored = restore_spell_classes(raw, original)
    spells, restored_cast_times = repair_cast_times(spells)
    spells, ids = instant_dots(spells)
    spells = rabid_bear_spells(spells)
    spells = pet_support_spells(spells)
    spells = pet_fragment_spells(spells)
    spells = wpm_spells(spells)
    plan=json.loads((ROOT/'docs/ecommons-hub/plan.json').read_bytes())
    files = {'spells_us.txt': recall_spell(spells,plan['arrival'])}
    files.update(hub_files(client,plan))
    from gilded_archive import build as court_archive
    files['ecommons_obj.s3d'] = court_archive((client/'ecommons_obj.s3d').read_bytes())
    from client_zone_archives import zone_files
    files.update(zone_files(client))
    from hate_client import files as hate_files
    files.update(hate_files(client))
    files.update(lavastorm_files(args.lavastorm,client))
    for filename, kind in [('EQUI_Inventory.xml','inventory'),('EQUI_AAWindow.xml','aa'),('EQUI_PetInfoWindow.xml','pets'),('EQUI_MerchantWnd.xml','merchant'),('EQUI_TradeskillWnd.xml','tradeskill'),('EQUI_BazaarSearchWnd.xml','bazaar'),('EQUI_TargetWindow.xml','target'),('EQUI_ItemDisplay.xml','item_notes')]:
        files['uifiles/nightcap/'+filename.lower()] = ui_xml((client/'uifiles/default'/filename).read_bytes(),kind)
    files['poknowledge_chr.txt'] = add_models((client/'poknowledge_chr.txt').read_bytes())
    for model in MODELS.values():
        archive = client/model['archive']
        if not archive.is_file() or not 0 < archive.stat().st_size < 32*1024*1024:
            raise ValueError('Missing or unsupported model archive: '+model['archive'])
        files[model['archive']] = archive.read_bytes()
    from client_classic_models import model_files
    files.update(model_files(client))
    helmet_mesh = (ROOT/'assets/winged-helmet/helmet-game-mesh.json').read_bytes()
    helmets, helmet_audit = helmet_files(client, json.loads(helmet_mesh))
    from build_classic_robes import robe_files
    robes, robe_audit = robe_files(helmets)
    files.update(robes)
    files['gequip.s3d'], defender_audit = defender_archive((client/'gequip.s3d').read_bytes())
    from client_loading_screens import loading_files
    gallery, gallery_audit = loading_files()
    files.update(gallery)
    # Validate all inputs before creating any output. Existing user skins stay intact.
    output.mkdir(parents=True)
    for name, data in files.items():
        target = output/name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    audit = {'schema':1, 'features':['three_classes','aa_class_column','instant_dots','target_details','private_item_notes','pet_armor','merchant_sell_all','reliquary','tradeskill_repeat','advanced_loot','compact_hub_models','ecommons_tunnel_hub','gilded_court','ancient_attunement_recall','classic_nektulos','classic_lavastorm','classic_models','winged_paladin_helmet','classic_race_robes'],
             'status':'generated_not_installed',
             'source_spells_sha256':hashlib.sha256(raw).hexdigest(),
             'canonical_spell_source_sha256':SOURCE_SHA256, 'restored_spell_class_ids':restored,
             'restored_spell_cast_time_ids':restored_cast_times,
             'instant_dot_ids':ids, 'skin_activation':'automatic_at_native_ui_load',
             'helmet_mesh_sha256':hashlib.sha256(helmet_mesh).hexdigest(), 'helmet_archives':helmet_audit,
             'robe_archives':robe_audit,
             'fiery_defender_flames':defender_audit,
             'loading_screens': gallery_audit,
             'files':{name:{'size':len(data),'sha256':hashlib.sha256(data).hexdigest()} for name,data in files.items()}}
    (output/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps({'status':audit['status'],'instant_dots':len(ids),'files':list(files)}))


if __name__ == '__main__':
    main()

"""Native SIDL for Packwell's Reliquary and the Inventory launcher."""
import xml.etree.ElementTree as ET


def field(node, name, content):
    ET.SubElement(node, name).text = str(content)


def box(node, x, y, w, h):
    for key, a, b in [('Location', ('X', x), ('Y', y)), ('Size', ('CX', w), ('CY', h))]:
        child = ET.SubElement(node, key)
        field(child, *a)
        field(child, *b)


def control(root, screen, key, text, x, y, w, h, button=False, tip='', color=(232, 227, 212)):
    name = 'NCR_' + key
    if root.find(f"*[@item='{name}']") is not None:
        raise ValueError('Duplicate control ' + name)
    node = ET.SubElement(root, 'Button' if button else 'Label', item=name)
    for tag, value in [('ScreenID', name), ('RelativePosition', 'true'), ('Font', 2), ('Text', text)]:
        field(node, tag, value)
    box(node, x, y, w, h)
    rgb = ET.SubElement(node, 'TextColor')
    for channel, value in zip('RGB', color):
        field(rgb, channel, value)
    if button:
        field(node, 'Template', 'BDT_Normal')
        field(node, 'Style_Checkbox', 'false')
    else:
        field(node, 'NoWrap', 'true')
    field(node, 'TooltipReference', tip or text)
    field(screen, 'Pieces', name)


def add_clickies_button(root):
    page = root.find("Page[@item='IW_InvPage']")
    if page is None:
        return  # Minimal transformation fixtures have no inventory page.
    plot = root.find("Button[@item='IW_PlotItems']")
    if plot is None or plot.findtext('Location/Y') not in {'398', '454'} or plot.findtext('Size/CX') != '65':
        raise ValueError("Unsupported inventory footer")
    control(root, page, 'Open', 'Clickies', 70, int(plot.findtext('Location/Y')), 72, 20, True, "Open Packwell's Reliquary (/clickies)")


def add_reliquary(root):
    name = 'NightcapReliquaryWnd'
    if root.find(f"Screen[@item='{name}']") is not None:
        raise ValueError("Reliquary already present")
    screen = ET.Element('Screen', item=name)
    for key, value in [('ScreenID', name), ('Text', "Packwell's Reliquary"), ('RelativePosition', 'false'),
                       ('DrawTemplate', 'WDT_Def'), ('Style_Titlebar', 'true'), ('Style_Closebox', 'true'),
                       ('Style_Border', 'true'), ('Style_Sizable', 'false'), ('Style_Minimizebox', 'false'),
                       ('Style_Transparent', 'false'), ('Style_VScroll', 'false'), ('Style_HScroll', 'false')]:
        field(screen, key, value)
    box(screen, 12, 5, 608, 460)

    def button(*args):
        control(root, screen, *args[:6], True, *args[6:])

    def label(*args, color=(232, 227, 212)):
        control(root, screen, *args, color=color)

    gold = (255, 206, 120)
    label('Rank', '', 12, 9, 382, 20, color=gold)
    label('Space', '', 400, 9, 100, 20)
    button('Refresh', 'Refresh', 504, 6, 78, 24, 'Register carried click items and update timers')
    x = 10
    for i, (text, width) in enumerate(zip(
            ['All', 'Favorites', 'Travel', 'Battle', 'Escape', 'Utility', 'Journal', 'Hunts'],
            [46, 83, 67, 64, 69, 65, 77, 68])):
        button('View'+str(i), text, x, 36, width, 26)
        x += width + 4
    label('Hint', '', 12, 70, 568, 19, color=(185, 211, 231))
    label('Empty', '', 32, 190, 530, 23)
    for i in range(6):
        n, y = str(i), 94 + 45*i
        button('Icon'+n, '', 10, y+2, 35, 35)
        label('Name'+n, '', 52, y, 236, 19, color=gold)
        label('Detail'+n, '', 52, y+19, 404, 19, color=(182, 202, 220))
        label('Clue'+n, '', 52, y+19, 528, 19, color=(182, 202, 220))
        label('Charges'+n, '', 290, y, 80, 19)
        label('Status'+n, '', 372, y, 84, 19)
        button('Star'+n, '+ Fav', 460, y, 50, 20, 'Toggle favorite for this relic')
        button('Pin'+n, '+ Travel', 460, y+21, 120, 20, 'Add or remove from the selected loadout')
        button('Use'+n, 'Use', 514, y, 66, 20, 'Use this carried item on your current target')
    button('Kit', 'Edit   Travel', 10, 372, 134, 25, 'Cycle through the four loadouts to edit')
    button('Back', 'Previous', 165, 372, 84, 25)
    label('Page', '', 264, 377, 81, 20)
    button('Next', 'Next', 350, 372, 71, 25)
    button('Close', 'Close', 503, 372, 78, 25)
    root.append(screen)

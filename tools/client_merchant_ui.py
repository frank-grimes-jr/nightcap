"""Add the shared merchant sell-all control without altering native controls."""
from copy import deepcopy
import xml.etree.ElementTree as ET


def add_sell_all(root):
    screens = root.findall("Screen[@item='MerchantWnd']")
    buttons = root.findall("Button[@item='MW_Sell_Button']")
    if len(screens) != 1 or len(buttons) != 1 or any(
            node.get('item') == 'NC_MerchantSellAll' for node in root):
        raise ValueError('Unsupported or already extended merchant window')
    # Keep the review action across the window from the ordinary Sell button.
    # Follow the right edge when the window is resized, below the action row.
    stock = buttons[0]
    expected = {'TopAnchorToTop': 'false', 'BottomAnchorToTop': 'false',
                'LeftAnchorToLeft': 'true', 'RightAnchorToLeft': 'true',
                'BottomAnchorOffset': '31'}
    if any(stock.findtext(key) != value for key, value in expected.items()):
        raise ValueError('Unsupported merchant footer layout')
    # Mail merchants expose a note editor in this footer. Reserve space for
    # the review button while leaving the textbox anchored to both sides.
    note = root.find("Editbox[@item='MW_Note_Edit']")
    if note is not None:
        if note.findtext('RightAnchorToLeft') != 'false' or note.findtext('RightAnchorOffset') != '10':
            raise ValueError('Unsupported merchant note layout')
        note.find('RightAnchorOffset').text = '130'
    button = deepcopy(stock)
    button.set('item', 'NC_MerchantSellAll')
    for key, value in {
        'ScreenID': 'NC_MerchantSellAll', 'Text': 'Sell All...',
        'LeftAnchorToLeft': 'false', 'RightAnchorToLeft': 'false',
        'LeftAnchorOffset': '122', 'RightAnchorOffset': '10',
        'TopAnchorOffset': '27', 'BottomAnchorOffset': '5',
        'TooltipReference': 'Review the items and payout from your Sale Satchel. Nothing sells until you confirm.',
    }.items():
        child = button.find(key)
        if child is None:
            child = ET.SubElement(button, key)
        child.text = value
    root.append(button)
    ET.SubElement(screens[0], 'Pieces').text = 'NC_MerchantSellAll'

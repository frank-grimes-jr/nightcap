"""SIDL composition checks for the live and default inventory geometry."""
import itertools
import unittest
import xml.etree.ElementTree as ET
from client_reliquary_ui import add_clickies_button, add_reliquary


def rect(node):
    x,y,w,h = [int(node.findtext(key)) for key in ('Location/X','Location/Y','Size/CX','Size/CY')]
    return x,y,x+w,y+h


class ReliquaryLayout(unittest.TestCase):
    def test_layout(self):
        root = ET.fromstring('<XML><Screen item="NightcapAdvancedLootWnd"/></XML>')
        add_reliquary(root)
        screen = root.find("Screen[@item='NightcapReliquaryWnd']")
        self.assertIsNotNone(root.find("Screen[@item='NightcapAdvancedLootWnd']"))
        pieces = [p.text for p in screen.findall('Pieces')]
        self.assertEqual(len(pieces),len(set(pieces)))
        self.assertEqual(len(pieces),6*9+8+10)
        for view in ('items','hunts','empty'):
            boxes = {}
            for name in pieces:
                loc = name[4:].rstrip('0123456789')
                if loc=='Empty' and view!='empty':
                    continue
                if view=='empty' and loc in ('Name','Detail','Status','Clue','Use','Star','Icon','Pin','Charges'):
                    continue
                if view=='hunts' and loc in ('Detail','Use','Star','Pin','Kit'):
                    continue
                if view!='hunts' and loc=='Clue':
                    continue
                box=rect(root.find("*[@item='"+name+"']"))
                self.assertTrue(box[0]>=0 and box[1]>=0 and box[2]<=594 and box[3]<=424,name)
                boxes[name]=box
            for first,second in itertools.combinations(boxes,2):
                x,y,r,b=boxes[first]
                u,v,s,t=boxes[second]
                self.assertFalse(x<s and u<r and y<t and v<b, (view,first,second))
        with self.assertRaises(ValueError):
            add_reliquary(root)

    def test_inventory(self):
        for baseline in (398,454,500):
            root=ET.fromstring('<XML><Page item="IW_InvPage"/><Button item="IW_PlotItems">'
                               f'<Location><Y>{baseline}</Y></Location><Size><CX>65</CX></Size></Button></XML>')
            if baseline==500:
                with self.assertRaises(ValueError):
                    add_clickies_button(root)
                continue
            add_clickies_button(root)
            self.assertEqual(rect(root.find("Button[@item='NCR_Open']")),(70,baseline,142,baseline+20))
            self.assertEqual(root.findtext('Page/Pieces'),'NCR_Open')
            with self.assertRaises(ValueError):
                add_clickies_button(root)


if __name__=='__main__':
    unittest.main()

"""parts.py <out.png>: chair, lamp and drawers on their own"""
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from furniture import *
g = mt('C9D3C6', .9); box((0, 0, -.1), (60, 60, .2), g, 0); box((0, 9, 10), (60, .2, 30), g, 0)
with At(-3.6, 0, 0, 38): chair()
with At(.2, 0, 0, 0, k=1.45): lamp()
with At(4.6, 1.5, 0, 205): desk(w=4.6, drawers=1)
world('C9D6DE', .55); light('AREA', (-7, -11, 12), (0, 0, 2), 1900, 6, 'FFE9CF'); light('AREA', (9, -9, 7), (2, 0, 2), 800, 7, 'CFE0FF')
shoot(sys.argv[1], (0, -24, 5.5), (.6, 0, 2.25), 72, res=(1600, 760), pct=60, samples=12)

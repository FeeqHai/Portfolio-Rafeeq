"""propsheet.py <out.png> sheet|desk"""
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from props import *
world('C9D6DE', .6)
if sys.argv[2] == 'sheet':
    g = mt('B9C9B4', .9); box((0, 0, -.1), (80, 80, .2), g, 0)
    A = [(lambda: mat(2.3, 1.15), 1), (keyboard, 1.3), (mouse, 2.6), (lambda: (monitor(), lightbar()), .68), (laptop_stand, 1.05), (headphones, 1.45), (speakers, 1.5), (speaker_puck, 2.2), (mic, 1.6), (phone, 1.7), (calc_clock, 1.9), (mug, 2.4), (shaker, 1.6), (plant, 1.6), (books, 1.5), (notes, 2.2), (cube, 2.4), (gamepad, 2.2)]
    MK = {}
    for i, (f, k) in enumerate(A):
        x, y = (i % 3-1)*3.5, (0, -3.9, -7.1, -9.9, -12.9, -15.7)[i//3]
        with At(x, y, 0, 180, k=k): f()
        MK[str(i+1)] = (x-1.55, y-1.15, 0)
    light('AREA', (-8, -14, 16), (0, -8, 0), 3800, 8, 'FFE9CF'); light('AREA', (9, -16, 12), (0, -8, 0), 1500, 8, 'CFE0FF')
    shoot(sys.argv[1], (0, -33, 31), (0, -8.15, .3), 78, res=(1080, 1660), pct=100, samples=10, marks=MK)
else:
    box((0, 3.6, 5), (60, .2, 20), mt('8DB596', .85, bump=9), 0); box((0, 0, -.1), (60, 40, .2), mt('A8754A', .42, coat=.15), 0); box((0, 3.45, .35), (60, .14, .7), mt('E9E4D4', .5), .04)
    with At(0, 0, 0, 180):
        rafeeqs_desk()
    light('AREA', (-7, -9, 11), (0, 1, 2), 1300, 6, 'FFE9CF'); light('AREA', (8, -8, 7), (0, 1, 2), 500, 7, 'CFE0FF')
    shoot(sys.argv[1], (0, -11.5, 7.2), (0, 1.5, 2.45), 62, res=(1080, 760), pct=100, samples=10)

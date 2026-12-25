"""street.py <out.png> <percent> <samples>: the street outside the door; every building is a project"""
from kit import *
OUT, PCT, SMP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); random.seed(7)
def lift(p):
    a = rad(p); piv = .42 if p > 0 else -.52; y, z = np.array([(-.726, 0), (-.777, .008), (-.812, .045), (-.819, .12), (.426, 0), (.477, .008), (.512, .045), (.519, .12)]).T
    return -float(min(0, (-(y-piv)*math.sin(a)+z*math.cos(a)).min()))
ft = lambda y, z, p: dict(p=(.42, y, z+lift(p)), pitch=p, yaw=4)
WALK = dict(body=(0, 0, -.05), pelvis=(3, 0, 6), chest=(3, 0, -10), head=(-3, -4, -14), footL=ft(-.62, .02, 20), footR=ft(.55, 0, -30), armL=dict(w=(1.18, .52, 1.55)), armR=dict(w=(1.16, -.72, 1.68)), face=dict(eyes='happy', mouth='smile', blush=.5, brow=(.05, .02, .07)))
CX = -5.9; c = person('varsity', WALK, CX, -2.2, 46)
CREAM, INK, WHITE, WOOD, STEEL = mt('F3EBD8', .55), mt('24262B', .5), mt('F4F2EC', .5), mt('A8713F', .5), mt('B9C0C4', .35, .8)
GLOW = mt('FFD58C', .5, emit=2.2); LEAF = [mt(q, .7) for q in ('74AD66', '86BD70', '639A5C')]
# ---- ground
box((0, 1.5, -.15), (90, 10.6, .3), mt('CDBFAE', .8, bump=6), .05); box((0, -3.95, -.17), (90, .4, .34), mt('E8E2D6', .7), .06); box((0, -14, -.45), (90, 20, .3), mt('56535F', .85, bump=12), 0); box((0, 40, -.6), (200, 70, .3), mt('8A9A78', .9), 0)
for i in range(-14, 15): box((i*3.2, 1.0, .0), (.05, 9.4, .012), mt('B3A595', .9), .002)
for i in range(-8, 9): box((i*5.5, -8.0, -.295), (2.7, .3, .02), mt('EFE7CF', .7), .005)
def tree(x, y, h=4.2, k=1.):
    with At(x, y, 0, k=k):
        pipe([(0, 0, 0), (.1, 0, h*.5), (0, 0, h)], .22, mt('7A5238', .8))
        for i in range(7): a = i*.9; ball((math.cos(a)*.95*(i > 0), math.sin(a)*.8*(i > 0), h+.6+.75*(i % 3)*.6), 1.15, LEAF[i % 3], (1, 1, .85))
def pot(x, y, col='C9705A', k=1.):
    with At(x, y, 0, k=k):
        cyl((0, 0, .4), .38, .8, mt(col, .6), r2=.5, bev=.04)
        for i in range(8): a = i*2.4; ball((math.cos(a)*.35, math.sin(a)*.35, 1.0+.12*(i % 4)), .3, LEAF[i % 3], (1, 1, .9))
def sign(t, x, y, z, w, h, col, size, fg=CREAM): box((x, y, z), (w, .22, h), mt(col, .5), .08); word(t, (x, y-.13, z), size, fg, .035, bev=.008)
def window(x, z, w, h, y, m=GLOW, fr=WHITE): box((x, y, z), (w+.28, .16, h+.28), fr, .03); box((x, y-.06, z), (w, .08, h), m, .01); box((x, y-.11, z), (.08, .06, h), fr, .01); box((x, y-.11, z), (w, .06, .08), fr, .01); box((x, y-.2, z-h/2-.2), (w+.5, .4, .1), fr, .02)
def awning(x, y, z, w, d, cols, n=9, drop=24):
    with At(x, y, z, 0, drop):
        for i in range(n): q = w/n; box((-w/2+q*(i+.5), -d/2, 0), (q+.005, d, .07), mt(cols[i % 2], .7), .01); cyl((-w/2+q*(i+.5), -d+.02, 0), q/2, .07, mt(cols[i % 2], .7), rot=(0, 0, 0), bev=.01)
# ---- 1. Inspection Report: a workshop with a tank and gauges to inspect
F = 3.2
with At(-13.0, F, 0):
    box((0, 3, 4.6), (9.0, 6, 9.2), mt('8FA6BE', .75, bump=8), .08); box((0, 2.9, 9.3), (9.5, 6.4, .35), WHITE, .06); box((0, -.02, .4), (9.06, .1, .8), mt('5F7891', .7), .03)
    box((1.5, -.05, 2.35), (4.9, .2, 4.7), WHITE, .05); box((1.5, .1, 2.2), (4.5, .3, 4.4), mt('FFCF8A', .5, emit=.9), 0)
    for i in range(6): box((1.5, -.1, 4.35-i*.3), (4.5, .12, .28), mt('DDE3E6', .4, .3), .04)
    cyl((2.0, -.45, 1.35), .85, 2.3, mt('D9674E', .4, coat=.3), bev=.25); pipe([(2.0, -.45, 2.5), (2.0, -.45, 3.0), (2.5, -.45, 3.1), (3.4, -.3, 3.1), (3.4, -.3, 0)], .11, STEEL); cyl((2.0, -1.33, 1.6), .36, .12, WHITE, rot=(90, 0, 0)); box((2.05, -1.41, 1.68), (.06, .04, .3), mt('D23A2A', .5), .01, (0, 35, 0)); cyl((2.0, -.45, .1), 1.0, .2, INK)
    sign('Inspection Report', 0, -.15, 5.75, 8.2, 1.25, '27435E', .86); window(-2.6, 7.6, 1.5, 1.5, -.02); window(0, 7.6, 1.5, 1.5, -.02, mt('6F88A3', .2)); window(2.6, 7.6, 1.5, 1.5, -.02)
    with At(-2.9, -.35, 0, 0, -7):                         # the clipboard
        box((0, 0, 1.85), (2.1, .14, 3.1), WOOD, .06); box((0, -.09, 1.75), (1.8, .04, 2.7), mt('FFFFFF', .7), .01); box((0, -.12, 3.3), (.9, .16, .3), STEEL, .05)
        for i in range(4): z = 2.65-i*.6; box((-.6, -.13, z), (.32, .03, .32), mt('B9E08F', .6), .02); pipe([(-.7, -.17, z), (-.62, -.17, z-.09), (-.46, -.17, z+.12)], .03, mt('2F6B47', .5)); box((.2, -.12, z), (.9, .02, .1), mt('B8BEC4', .7), .005)
# ---- 2. MasakGramPrompt: a warung
with At(-1.2, F-.2, 0):
    box((0, 3.4, 3.0), (9.4, 5, 6.0), mt('F2D9A6', .75, bump=8), .08); box((0, .85, 2.75), (8.4, .2, 4.3), mt('E9B96A', .6, emit=.55), .02)
    for x in (-4.5, 4.5): box((x, -.3, 2.6), (.26, .26, 5.2), WOOD, .04)
    box((0, -.35, .95), (9.0, 1.5, 1.9), mt('1F8F7A', .55), .08); box((0, -.45, 1.95), (9.4, 1.9, .16), WOOD, .05)
    for i in range(12): box((-4.12+i*.75, -1.12, .95), (.06, .04, 1.5), mt('187463', .6), .01)
    awning(0, .3, 5.45, 9.9, 2.7, ('E0584A', 'FBF3E2'), 11, 20)
    box((0, 1.6, 6.9), (8.6, .3, 1.6), WOOD, .06); sign('MasakGramPrompt', 0, 1.4, 6.95, 8.2, 1.3, 'FBF3E2', .86, mt('C8402F', .5))
    # food on the counter
    T = 2.03
    with At(-3.3, -.5, T): cyl((0, 0, .42), .62, .84, STEEL, bev=.08); cyl((0, 0, .88), .66, .1, STEEL, bev=.04); ball((0, 0, .97), .1, INK); [pipe([(s*.6, 0, .55), (s*.85, 0, .6), (s*.6, 0, .4)], .05, INK) for s in (-1, 1)]
    for i, q in enumerate(('E8862E', 'F4F0E4', '6BA25C')):
        with At(1.0+i*1.15, -.7, T): cyl((0, 0, .1), .32, .2, mt('F7F5EF', .3, coat=.5), r2=.5, bev=.02); ball((0, 0, .2), .4, mt(q, .6), (1, 1, .55))
    with At(4.05, -.5, T): [cyl((0, 0, .05+.09*j), .42, .06, mt('F7F5EF', .3, coat=.5), bev=.02) for j in range(6)]
    for i in range(3): rod((-2.9+i*2.9, -.4, 5.2), (-2.9+i*2.9, -.4, 4.55), .02, INK); ball((-2.9+i*2.9, -.4, 4.4), .2, mt('FFE2AE', emit=7))
    for i, q in enumerate(('E0584A', 'F0C050', '7CC08A', 'E8862E', '5FA3D9', 'F7F5EF')): cyl((-2.0+i*.75, .55, 3.6), .2, .55, mt(q, .5), bev=.04)
    box((-.1, .6, 3.27), (5.2, .5, .1), WOOD, .02)
with At(5.0, -.6, 0):                                      # stools and a table
    cyl((0, 0, 1.5), 1.0, .1, mt('F7F5EF', .4), bev=.04); cyl((0, 0, .75), .09, 1.5, STEEL); cyl((0, 0, .05), .55, .1, STEEL); cyl((.2, -.1, 1.75), .17, .42, mt('E8A050', .15, coat=.4), r2=.2); 
    for x in (-1.45, 1.4): cyl((x, -.35, .8), .42, .12, mt('E0584A', .4), bev=.04); [rod((x+.3*math.cos(a), -.35+.3*math.sin(a), .75), (x+.42*math.cos(a), -.35+.42*math.sin(a), 0), .05, mt('E0584A', .4)) for a in (.8, 2.4, 3.9, 5.5)]
# ---- 3. SRS Digital Patrol: the neighbourhood watch hut
with At(11.6, F, 0):
    for x in (-3, 3):
        for y in (0, 3.6): box((x, y, .5), (.4, .4, 1.0), mt('C9C3B8', .8), .04)
    box((0, 1.8, 1.05), (7.0, 4.6, .24), WOOD, .04); box((0, 2.9, 3.6), (6.4, 2.4, 5.0), mt('D9A01C', .7), .06); box((0, 1.0, 1.95), (6.4, .2, 1.6), mt('B97F2E', .65), .04)
    for x in (-3.1, 3.1): box((x, .9, 3.6), (.24, .24, 5.0), WOOD, .03)
    window(-1.7, 4.0, 1.5, 1.7, 1.66); box((1.5, 1.66, 3.2), (1.9, .12, 3.9), WHITE, .03); box((1.5, 1.6, 3.15), (1.6, .1, 3.7), mt('2F4F7A', .5), .02)
    P_ = [(-4.4, 6.0), (0, 8.7), (4.4, 6.0), (4.4, 6.3), (0, 9.05), (-4.4, 6.3)]; poly(P_, 4.8, 5.4, mt('B5483A', .6), .04); poly([(-3.9, 6.05), (0, 8.5), (3.9, 6.05)], 4.4, 4.0, mt('F2E4C4', .7), .02)
    sign('SRS Patrol', 0, .15, 6.62, 4.7, 1.05, '1F2E4A', .72); rod((0, 0, 8.9), (0, 0, 9.5), .06, INK); ball((0, 0, 9.65), .24, mt('FF5A4A', .4, emit=2.5))
    with At(-3.0, -1.6, 0): cyl((0, 0, .8), .3, 1.6, WHITE, bev=.05); bar = At(0, -.1, 1.45, 0, 0, -32); bar.__enter__(); [box((.5+i*.8, 0, 0), (.8, .16, .26), mt(('E0584A', 'F7F5EF')[i % 2], .5), .01) for i in range(5)]; bar.__exit__()
# ---- 4. the next one, only its corner shows
with At(20.6, F, 0): box((0, 3, 4.4), (8, 6, 8.8), mt('E3A3B8', .75, bump=8), .08); box((0, 2.9, 8.9), (8.5, 6.4, .3), WHITE, .06); window(-2.4, 6.9, 1.5, 1.6, -.02); sign('IDEAS', -1.4, -.15, 4.95, 4.4, 1.2, '7A2F55', .85); window(-2.2, 2.4, 2.2, 2.6, -.02)
# ---- street things
for x in (-8.0, 6.6):
    with At(x, -3.2, 0): cyl((0, 0, .2), .26, .4, INK); pipe([(0, 0, .2), (0, 0, 7.0), (.25, 0, 8.0), (1.2, 0, 8.3)], .09, INK); cyl((1.45, 0, 8.22), .42, .3, INK, r2=.14); ball((1.45, 0, 8.05), .24, mt('FFE2AE', emit=9))
tree(-7.2, 6.6, 6.4, 1.25); tree(6.6, 6.0, 6.0, 1.2); tree(16.4, 6.4, 6.4, 1.2); pot(-8.1, 1.9); pot(-17.9, 2.3, 'E8C15A'); pot(4.4, 2.2, 'E8C15A', .9); pot(7.6, 1.9)
with At(14.2, -2.6, 0, -28):                                # the cat
    G, D = mt('E9A25A', .8), mt('F7EBD8', .8); ball((0, 0, .62), .5, G, (.92, .9, 1.2)); ball((0, -.2, .55), .38, D, (.8, .8, 1.1)); ball((0, -.12, 1.5), .5, G, (1.12, .95, .92))
    for s in (-1, 1): cyl((s*.33, -.08, 1.95), .2, .36, G, r2=.02, rot=(0, s*18, 0), bev=.01, n=20); ball((s*.19, -.58, 1.55), .055, INK); ball((s*.17, -.42, .12), .16, D, (1, 1.3, .8)); ball((s*.09, -.6, 1.4), .09, D)
    ball((0, -.67, 1.45), .045, mt('D8606A', .5)); pipe([(.3, .35, .2), (.8, .3, .2), (1.0, .1, .5), (.95, .1, .95)], .11, G)
# ---- far away
sky = pic((0, 90, 26), 210, 118, img(HERE+'/sky.png', 1.0)); sky.visible_shadow = False
for i in range(34):
    x = -52+i*3.2+random.uniform(-.8, .8); h = random.uniform(8, 17); box((x, 46+random.uniform(0, 8), h/2), (random.uniform(3, 4.6), 3, h), mt(['8C7FA6', '9A88AC', '7F769F'][i % 3], .9), .02)
    for j in range(int(h*1.1)): 
        if random.random() < .5: box((x+random.uniform(-1.1, 1.1), 43.9, 2+j*.8), (.34, .1, .44), mt('FFD995', .5, emit=1.3), 0)
for x in (15.0, 20.0): cyl((x, 50, 8), 1.7, 16, mt('B5A4C2', .8), r2=1.35, n=8); cyl((x, 50, 17.8), 1.2, 3.6, mt('B5A4C2', .8), r2=.1, n=8)
box((17.5, 50, 9.6), (4, 1, .7), mt('B5A4C2', .8))
for i in range(5): ball((-44+i*22, 38, -3), 11, mt('6F8F6C', .9), (1.5, .4, .85))
# ---- evening light
world('A9A3CF', .55); light('SUN', (-14, -22, 13), (0, 0, 2), 4.2, 4, 'FFD2A6'); light('AREA', (10, -20, 12), (3, 0, 4), 1500, 12, 'C9C4FF'); light('AREA', (CX-3, -11, 7), (CX, -2, 3), 420, 3, 'FFE9D2')
light('AREA', (CX+5, 1.5, 7), (CX, -2.2, 4), 200, 2, 'FFD9A0')
MK = dict(head=(CX, -2.2, 6.1), masak=(-1.2, F, 7.9), inspection=(-13, F, 9.2), srs=(11.6, F, 9.2), ideas=(19, F, 8.8))
shoot(OUT, (0, -40, 5.2), (0, 0, 5.05), 44, pct=PCT, samples=SMP, marks=MK)

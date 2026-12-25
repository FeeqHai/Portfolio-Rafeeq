"""roomfilm.py <out folder> <percent> <samples> <name,name,...>: the room in every state the page needs.
Each state is a crop of the same picture, so the page can lay it on the base picture exactly."""
from kit import *
from seatpose import ST as SEAT
OUT, PCT, SMP, WANT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4].split(',')
P = SEAT['idle']['pose']
c = person('grey_hoodie', P, 0, 0, 0); random.seed(4)
from props import *                                       # after person(): it empties the scene, materials included
W, WT, WOOD, WOOD2, CREAM, INK, GREEN = mt('8DB596', .85, bump=9), mt('E9E4D4', .5), mt('B07B4A', .45, coat=.2, bump=0), mt('8A5A34', .5), mt('F3EBD8', .55), mt('1D2022', .5), mt('B9E08F', .55)
BK = 5.2                                                  # the back wall
# ---- shell
box((0, BK+.2, 7), (40, .4, 16), W, 0); box((0, BK-.05, .35), (40, .14, .7), WT, .04)
for i in range(26): box((-16+i*1.28+.6, -4, -.1), (1.25, 24, .2), mt(['A8754A', 'A06D42', 'B07D50', '9A683E'][i*7 % 4], .42, coat=.15), .02)
box((-13.2, -3, 7), (.4, 20, 16), mt('82AA8B', .85, bump=9), 0); box((-12.95, -3, .35), (.14, 20, .7), WT, .04)
# ---- his name, painted wood letters on the wall, the laptop's "&" sits between them
word('Rafeeq', (-2.3, BK-.12, 7.35), 2.2, CREAM, .10, 'RIGHT', bev=.02, track=.97); word('Haiqal', (2.3, BK-.12, 7.35), 2.2, CREAM, .10, 'LEFT', bev=.02, track=.97)
# ---- what he is, smaller letters under each name; the last word tips over to the next one
LX, LZ = 5.74, 5.70
word('A software developer', (-9.05, BK-.05, 6.07), .455, CREAM, .035, 'LEFT', bev=.006)
CASE = mt('17191B', .38, coat=.2); box((LX, BK-.13, LZ), (5.66, .26, 1.07), CASE, .05); box((LX, BK-.262, LZ), (5.44, .012, .87), mt('07090A', .35), .004)   # the LED sign; the page draws the lights
for x in (-2.72, 2.72):
    for z in (-.42, .42): cyl((LX+x, BK-.265, LZ+z), .035, .02, mt('8C9296', .3, .9), rot=(90, 0, 0), bev=.004)
# ---- desk against the wall, the way Rafeeq arranged it, and his chair
with At(.88, 1.95, 0, 180): rafeeqs_desk()
n0 = set(bpy.data.objects); chair(); CHAIR = [(o, o.matrix_world.copy()) for o in set(bpy.data.objects)-n0]
# ---- left: TV corner (Playground)
with At(-6.45, 3.7, 0):
    box((0, 0, .95), (4.7, 1.7, .14), WOOD, .05); box((0, 0, .18), (4.7, 1.7, .14), WOOD, .05)
    for x in (-2.28, -.1, 2.28): box((x, 0, .56), (.14, 1.66, .7), WOOD, .03)
    for i, q in enumerate(('E0645A', 'F0C050', '5FA3D9', '7CC08A', 'EFE7D6', '8D77C9')): box((-1.9+i*.2, -.35, .53), (.16, .8, .55), mt(q, .5), .02)
    box((1.15, -.3, .42), (1.3, .9, .32), mt('ECECEC', .4), .08); box((1.15, -.76, .42), (1.3, .03, .05), mt('8FD0FF', .4, emit=2), .01)
    box((0, .25, 2.72), (4.0, .22, 2.45), INK, .08); cyl((0, .3, 1.2), .12, .5, INK); box((0, .2, 1.05), (1.6, .8, .07), INK, .03); pic((0, .13, 2.72), 3.78, 2.24, img(HERE+'/tv.png', 1.3))
with At(-5.3, 2.5, 0, -24, tilt=0):                       # controller on the cabinet's corner
    pass
def pad(col, dot):
    soft((0, 0, .16), (1.0, .62, .26), mt(col, .45), 2.6); soft((-.42, -.22, .13), (.38, .62, .26), mt(col, .45), 2.3, (0, 0, -18)); soft((.42, -.22, .13), (.38, .62, .26), mt(col, .45), 2.3, (0, 0, 18))
    box((-.27, .06, .29), (.24, .08, .05), INK, .015); box((-.27, .06, .29), (.08, .24, .05), INK, .015)
    for (x, y), q in zip(((.27, .17), (.38, .06), (.16, .06), (.27, -.05)), dot): cyl((x, y, .29), .05, .05, mt(q, .4), bev=.01)
    for x in (-.13, .13): cyl((x, -.13, .32), .075, .1, INK, bev=.02)
D4 = ('F0C050', 'E0645A', '5FA3D9', '7CC08A')
# ---- beanbag, rug, controller in front of it
cyl((-8.0, -1.6, .03), 3.1, .06, mt('EADFC8', .95, bump=30), bev=.02, n=80); cyl((-8.0, -1.6, .05), 2.45, .05, mt('C9705A', .95, bump=30), bev=.01, n=80); cyl((-8.0, -1.6, .065), 2.2, .05, mt('EADFC8', .95, bump=30), bev=.01, n=80)
b_ = soft((0, 0, 0), (3.1, 2.9, 2.0), mt('E3A63C', .8, bump=14), 2.3)
for v in b_.data.vertices:                                # a beanbag: flat bottom, back pulled up, a dent to sit in
    q = v.co; t = max(0, q.z); q.y += .42*t*t; q.z += .95*t*float(smooth((q.y+.3)/1.3)); q.x *= 1-.16*t; q.z -= .45*math.exp(-(q.x**2+(q.y+.35)**2)/.5)*(t > 0); q.z = max(q.z, -.86)
b_.matrix_world = Matrix.Translation((-9.0, -.7, .93))@Euler((0, 0, rad(22))).to_matrix().to_4x4()
with At(-6.6, -2.9, .1, 24, k=.8): pad('F1F1EE', D4)
# ---- left wall: window onto the town at night, bed under it
with At(-13.0, 0, 0, 90):                                 # local x runs along the wall (world +y), local -y looks into the room
    pass
# ---- right of the desk: certificates and the photo
def frame(x, z, w, h, path, fr=CREAM, mat_=.12):
    with At(x, BK, z): box((0, -.07, 0), (w+.34, .14, h+.34), fr, .03); box((0, -.13, 0), (w+.12, .05, h+.12), mt('FFFFFF', .7), .005); pic((0, -.16, 0), w, h, img(path))
n0 = set(bpy.data.objects); frame(5.5, 4.05, 2.0, 1.42, HERE+'/cert1.png', WOOD2); frame(8.0, 4.05, 2.0, 1.42, HERE+'/cert2.png', WOOD2)
CERT = [(o, o.matrix_world.copy()) for o in set(bpy.data.objects)-n0]
# ---- weights (About: gymrat)
def bell(x, y, z, r=.36, l=1.25, col='26292C', turn=0):
    with At(x, y, z, turn):
        rod((-l/2, 0, 0), (l/2, 0, 0), .075, mt('C6CACC', .25, .9))
        for s in (-1, 1): cyl((s*(l/2-.02), 0, 0), r, .34, mt(col, .5), bev=.07, rot=(0, 90, 0), n=6); cyl((s*(l/2+.16), 0, 0), r*.5, .04, GREEN, rot=(0, 90, 0), bev=.01)
with At(6.72, 3.85, 0):
    for x in (-2.0, 2.0): box((x, .2, 1.25), (.16, .3, 2.5), INK, .03); box((x, 0, .08), (.2, 1.7, .16), INK, .03)
    for z in (.75, 1.95):
        for y in (-.28, .3): box((0, y, z+.12*(y > 0)), (4.0, .12, .12), INK, .02)
        for i in range(3): bell(-1.28+i*1.28, 0, z+.43, .30+.05*(z < 1), .82, turn=90)
n0 = set(bpy.data.objects); bell(4.6, -2.3, .42, .42, 1.5, turn=-28); BELL = [(o, o.matrix_world.copy()) for o in set(bpy.data.objects)-n0]; bell(6.5, -3.2, .42, .42, 1.5, turn=12)
box((8.0, -.9, .06), (3.2, 5.0, .08), mt('4E7FB0', .8, bump=30), .03)
# ---- the door to the street, half open, evening light behind it
DX = 11.1
box((DX, BK-.08, 4.3), (3.7, .3, 8.6), WT, .05); pic((DX, BK-.25, 4.05), 2.9, 7.9, img(HERE+'/out.png', 1.5))
n0 = set(bpy.data.objects)
with At(DX+1.45, BK-.2, 0, 62): box((-1.42, 0, 4.05), (2.84, .2, 7.9), mt('D9674E', .5, coat=.1), .04); [box((-1.42, -.1, z), (2.0, .06, 2.6), mt('CB5A43', .5), .03) for z in (2.2, 5.6)]; ball((-2.55, -.25, 3.8), .17, mt('E2B75A', .25, .9))
HINGE = Matrix.Translation((DX+1.45, BK-.2, 0)); DOOR = [(o, HINGE.inverted()@o.matrix_world) for o in set(bpy.data.objects)-n0]
light('AREA', (DX-.2, BK-.5, 4.5), (DX-3, -4, 0), 420, 2.4, 'FFB27A', 6)
box((DX-.3, 2.9, .06), (2.7, 1.7, .1), mt('6B7F5A', .95, bump=30), .04)
# ---- far left: window and plant
with At(-11.1, BK, 6.3):
    box((0, -.1, 0), (3.0, .26, 3.9), WT, .05); pic((0, -.25, 0), 2.5, 3.4, img(HERE+'/town.png', 1.1)); box((0, -.27, 0), (.1, .08, 3.5), WT, .02); box((0, -.27, 0), (2.5, .08, .1), WT, .02); box((0, -.35, -2.1), (3.4, .6, .14), WT, .04)
with At(-11.5, 3.4, 0):
    cyl((0, 0, .75), .62, 1.5, mt('E9E4D4', .5), r2=.8, bev=.05); cyl((0, 0, 1.48), .7, .06, mt('3A2A20', .9))
    for i in range(11):
        a = i*2.4; r = .7+.75*random.random(); h = 2.6+2.0*random.random(); x, y = r*math.cos(a), r*math.sin(a)*.8; pipe([(0, 0, 1.4), (x*.4, y*.4, h*.7), (x, y, h)], .035, mt('3E6B3A', .6)); ball((x, y, h), .55, mt(['4F8F4A', '5FA356', '437E45'][i % 3], .5, coat=.2), (1, .12, .72), (random.uniform(-50, -10), random.uniform(-30, 30), rad(0)+a*57+90))
# ---- light
world('C9D6DE', .5)
light('AREA', (-7, -11, 12), (0, 0, 3), 2300, 7, 'FFE9CF'); light('AREA', (9, -11, 8), (2, 0, 3), 950, 8, 'CFE0FF'); light('AREA', (3.2, .3, 10.5), (0, 0, 4), 420, 5, 'FFF0DC'); light('AREA', (-9, 0, 11), (-6, 5, 3), 260, 3, 'FFD9A8')
MK = dict(led0=(LX-2.72, BK-.268, LZ+.435), led1=(LX+2.72, BK-.268, LZ-.435), projects=(1.5, .6, 1.4), tv0=(-8.34, 3.57, 3.84), tv1=(-4.56, 3.57, 1.6), window0=(-12.6, BK, 8.2), window1=(-9.6, BK, 4.3), desk0=(-.6, 2, 4.4), desk1=(4.4, .6, 1.7), rack0=(4.5, 3.6, 3), rack1=(8.9, 3.6, 0), lamp0=(-2.9, 4.6, 4.4), lamp1=(-1.6, 4.6, 1.7), playground=(-6.45, 3.8, 4.15), experience=(6.75, BK, 3.3), about=(5.4, -2.6, 1.0), outside=(DX-.4, BK, 8.1), head=(0, 0, 6), laptop=(.85, -1.9, 2.3))
bpy.context.scene.render.use_persistent_data = True
Rz = lambda a, ax='Z': Matrix.Rotation(rad(a), 4, ax)
def setup(pose=None, x=-2.35, y=.1, turn=48, bell_=(0, 0), cert=0, door=0):
    c.pose(pose or P)
    for o, _ in c.facebits: o.parent = c.handle            # a new face is new objects: they must ride on the chair too
    c.handle.location = (x, y, 0); c.handle.rotation_euler = (0, 0, rad(turn)); spot = Matrix.Translation((x, y, 0))@Rz(turn)
    for o, m in CHAIR: o.matrix_world = spot@m
    for o, m in BELL: q = Matrix.Translation((4.6, -2.3, .42)); o.matrix_world = Matrix.Translation((0, 0, bell_[0]))@q@Rz(bell_[1], 'Y')@q.inverted()@m
    for o, m in CERT: x_ = 5.5 if m.translation.x < 6.75 else 8.0; q = Matrix.Translation((x_, BK, 4.93)); o.matrix_world = q@Rz(cert*(1 if x_ < 6 else .8), 'Y')@q.inverted()@m
    for o, m in DOOR: o.matrix_world = HINGE@Rz(door)@m
HIM = 's0 s2 s4 w0 w1 w2 w4 idle blink tv cert gym door r1 r2 r3 t2 t3'.split()
THINGS = {'bell1': dict(bell_=(.55, -14)), 'bell2': dict(bell_=(1.0, 10)), 'cert1': dict(cert=1.8), 'cert2': dict(cert=3.4), 'cert3': dict(cert=-1.8), 'cert4': dict(cert=-3.4), 'door1': dict(door=16), 'door2': dict(door=30)}
WIDE = ('tv', 'w2')                                        # drawings whose hair reaches further out
BOX = dict(wide=(.26, .30, .70, .92), him=(.30, .33, .70, .92), bell=(.655, .66, .80, .945), cert=(.64, .456, .862, .615), door=(.82, .21, 1., .85))      # left, top, right, bottom
CAM = dict(loc=(0, -29, 6.4), tgt=(0, 0, 4.75), lens=45.5, pct=PCT)
def border(b):
    R = bpy.context.scene.render; R.use_border = R.use_crop_to_border = b is not None
    if b: R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = b[0], b[2], 1-b[3], 1-b[1]
def only_him(path):
    "his outline and the chair's, so the page can lay him in front of the TV and the sign"
    mine = {o for o, _ in CHAIR}|{c.handle}|set(c.handle.children_recursive); off = [o for o in bpy.data.objects if o not in mine and o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render]
    for o in off: o.hide_render = True
    S = bpy.context.scene; R = S.render; S.cycles.samples = 4; S.cycles.use_denoising = False; R.film_transparent = True; R.image_settings.color_mode = 'RGBA'; R.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)
    for o in off: o.hide_render = False
if WANT == ['all']: WANT = ['base']+HIM+list(THINGS)
part = os.environ.get('PART')                             # PART=0/2 and PART=1/2: two processes share the work
if part: i_, n_ = map(int, part.split('/')); WANT = WANT[i_::n_]
for k in WANT:
    if os.path.exists(f'{OUT}/{k}.png'): continue
    if k == 'base':                                       # the empty room: he and his chair always come from a crop
        setup(**SEAT['idle']); mine = [o for o, _ in CHAIR]+list(c.handle.children_recursive); was = [o.hide_render for o in mine]
        for o in mine: o.hide_render = True
        border(None); shoot(OUT+'/base.png', samples=SMP, marks=MK, **CAM)
        for o, h in zip(mine, was): o.hide_render = h
        continue
    setup(**(SEAT[k] if k in HIM else {**SEAT['idle'], **THINGS[k]})); border(BOX['wide' if k in WIDE else 'him' if k in HIM else k[:-1]]); shoot(f'{OUT}/{k}.png', samples=SMP, **CAM)
    if k in HIM: only_him(f'{OUT}/{k}_m.png')

"""props.py: more things for the desk. Same rule as furniture.py: built around its own origin, the front looks towards +Y (his side)."""
from furniture import *
def lightbar(w=3.3, h=1.75):
    z = .75+h; sweep([(-w*.36, .10, z+.075), (0, .10, z+.075), (w*.36, .10, z+.075)], FRAME, .07, .05, (0, 1, 0), p=2.4); box((0, .115, z+.026), (w*.68, .05, .012), mt('FFF0D8', .5, emit=3.5), .004)
    box((0, -.01, z+.045), (.30, .20, .09), FRAME, .03); box((0, -.10, z-.09), (.26, .05, .26), FRAME, .02)
def laptop_stand():
    slab(1.05, .86, .035, .10, .035, STEEL, -.05, .012); X = (1, 0, 0)
    sweep(curve([(0, -.34, .05), (0, -.30, .22), (0, -.14, .42), (0, -.05, .545)], 6), STEEL, .20, .022, X, p=5); cyl((0, -.34, .055), .04, .5, FRAME, rot=(0, 90, 0), bev=.01); cyl((0, -.05, .535), .035, .5, FRAME, rot=(0, 90, 0), bev=.01)
    slab(1.35, 1.0, .03, .10, .60, STEEL, 0, .01)
    for s in (-1, 1): sweep(curve([(s*.45, .46, .588), (s*.45, .635, .588), (s*.45, .665, .62), (s*.45, .665, .70)], 5), STEEL, .07, .014, X, p=4)
    with At(0, 0, .587): laptop(108, '2F6F62')
def speaker_puck(): cyl((0, 0, .13), .25, .24, mt('2B2D31', .95, bump=60), bev=.05); cyl((0, 0, .255), .19, .02, DARK, bev=.005); [ball((.05*(i-1.5), .0, .268), .013, mt('8FD0FF', .4, emit=5)) for i in range(4)]
def speakers():
    for s in (-1, 1):
        with At(s*.36, 0, 0): box((0, 0, .42), (.5, .5, .84), DARK, .05); cyl((0, .25, .28), .17, .04, mt('4A4D52', .6), rot=(90, 0, 0), bev=.015); ball((0, .26, .28), .07, DARK, (1, .5, 1)); cyl((0, .25, .62), .08, .04, mt('4A4D52', .6), rot=(90, 0, 0), bev=.015)
def shaker(): g = mt('8FBF72', .35, coat=.3); cyl((0, 0, .38), .2, .76, mt('D9DEDC', .25, coat=.5), r2=.25, bev=.03); cyl((0, 0, .82), .27, .16, g, bev=.03); cyl((.1, 0, .95), .08, .12, g, bev=.02); [box((0, .225+.012*i, .25+.12*i), (.12, .02, .015), DARK, .003) for i in range(4)]
def phone():
    box((0, 0, .03), (.42, .4, .06), DARK, .02); box((0, -.1, .2), (.12, .06, .34), DARK, .02)
    with At(0, 0, .12, tilt=14): box((0, 0, .42), (.42, .05, .86), DARK, .03); pic((0, .028, .42), .37, .79, mt('86B7E8', .3, emit=.9), rot=(-90, 0, 180)); box((0, .032, .62), (.24, .004, .07), mt('FFFFFF', .5, emit=1.4), .001)
def mic():
    lathe([(0, .075), (.10, .073), (.22, .055), (.265, .035), (.27, .012), (.26, 0), (0, 0)], FRAME); cyl((0, 0, .26), .032, .42, FRAME, bev=.004); cyl((0, 0, .085), .06, .04, FRAME, bev=.012)
    lathe([(0, .44), (.09, .445), (.145, .475), (.16, .53), (.16, .74), (0, .74)], FRAME); lathe([(.150, .73), (.166, .735), (.166, .765), (.150, .77)], STEEL)
    o = lathe([(.155, .76), (.157, .90)]+[(.157*math.cos(rad(a)), .93+.16*math.sin(rad(a))) for a in range(0, 91, 9)], weave('55585E', .022, solid=True)); uv = o.data.uv_layers.new()
    for l, q in zip(o.data.loops, uv.data): v = o.data.vertices[l.vertex_index]; q.uv = ((l.vertex_index % 96)*.0110, v.co.z)
    cyl((0, .16, .62), .035, .03, STEEL, rot=(90, 0, 0), bev=.008)
def cube():
    Q = ('E0645A', 'F0C050', '5FA3D9', '7CC08A', 'F6F1E4', 'E8894A'); r = random.Random(5); box((0, 0, .22), (.44, .44, .44), DARK, .03)
    for i in range(3):
        for j in range(3): a, b = (i-1)*.142, (j-1)*.142; box((a, .222, .22+b), (.125, .012, .125), mt(r.choice(Q), .4), .004); box((a, -.222, .22+b), (.125, .012, .125), mt(r.choice(Q), .4), .004); box((.222, a, .22+b), (.012, .125, .125), mt(r.choice(Q), .4), .004); box((-.222, a, .22+b), (.012, .125, .125), mt(r.choice(Q), .4), .004); box((a, b, .442), (.125, .125, .012), mt(r.choice(Q), .4), .004)
def notes():
    for i in range(3): box((0, 0, .03+.05*i), (.5, .5, .045), mt(('F0C050', '8FD0A8', 'F2A0A0')[i], .8), .004, (0, 0, i*9-9))
    with At(.12, .02, .16, 35): cyl((0, 0, .02), .03, .6, mt('E8894A', .5), rot=(90, 0, 0), bev=.004, n=6); cyl((0, .33, .02), .03, .07, mt('F3EBD8', .7), r2=.004, rot=(-90, 0, 0), bev=0, n=6)
def books():
    for i, (q, w, d) in enumerate((('C75B4A', 1.15, .8), ('E8C15A', 1.05, .75), ('3E6FA8', .95, .7))): box((0, 0, .11+.2*i), (w, d, .18), mt(q, .6), .03, (0, 0, i*7-5)); box((.03, .02, .11+.2*i), (w, d-.06, .13), mt('F4EFE2', .8), .01, (0, 0, i*7-5))
def gamepad():
    c_ = mt('F1F1EE', .45); soft((0, 0, .16), (.62, .4, .17), c_, 2.6)
    for s in (-1, 1): soft((s*.27, .12, .13), (.24, .42, .17), c_, 2.3, (0, 0, -s*18)); cyl((s*.1, .08, .26), .05, .07, DARK, bev=.012)
    box((-.18, -.04, .245), (.15, .05, .03), DARK, .008); box((-.18, -.04, .245), (.05, .15, .03), DARK, .008)
    for (x, y), q in zip(((.18, .03), (.25, -.04), (.11, -.04), (.18, -.11)), ('F0C050', 'E0645A', '5FA3D9', '7CC08A')): cyl((x, y, .245), .032, .03, mt(q, .4), bev=.006)
def calc_clock(): box((0, 0, .24), (.95, .3, .46), mt('C79A68', .5), .05); [box((x, .152, z), (w, .006, h), mt('F3EBD8', .5, emit=2), .001) for x, z, w, h in CLK]
CLK = []
for k, d in zip((.33, .13, -.13, -.33), '2139'):        # 21:39, the time on the screen in Rafeeq's photo
    S7 = {'1': 'bc', '2': 'abged', '3': 'abgcd', '9': 'abcdfg'}[d]; g = dict(a=(0, .1, .11, .022), g=(0, 0, .11, .022), d=(0, -.1, .11, .022), b=(-.055, .05, .022, .1), c=(-.055, -.05, .022, .1), f=(.055, .05, .022, .1), e=(.055, -.05, .022, .1)); CLK += [(k+g[s][0], .24+g[s][1], g[s][2], g[s][3]) for s in S7]
CLK += [(0, .28, .022, .022), (0, .2, .022, .022)]
def speaker():
    box((0, 0, .435), (.5, .5, .81), FRAME, .045); [cyl((x, y, .017), .04, .034, RUBBER, bev=.006) for x in (-.18, .18) for y in (-.18, .18)]
    for z, r in ((.30, .185), (.645, .095)):
        with At(0, .25, z, tilt=-90): lathe([(r, -.004), (r, .012), (r*.93, .018), (r*.88, .014)], STEEL); lathe([(r*.9, .010), (r*.82, .024), (r*.72, .010), (r*.34, -.002), (r*.32, .012), (0, .032)], mt('3C3F44', .6))
def rafeeqs_desk(lamplight=130):
    """Rafeeq's own arrangement, 25 Dec: monitor in the middle, a speaker each side of its foot, mat + keyboard + mouse in front,
    laptop on the right turned in towards him, lamp + headphones + mic + mug on the left. Local +x is his left."""
    desk(w=7.4, d=2.6, y=-1.97, drawers=-1)
    for f, x, y, t, k in ((lambda: mat(3.5, 1.15), 0, -1.35, 0, 1), (lambda: (monitor(), lightbar()), 0, -2.75, 0, 1), (speaker, 1.0, -2.7, -8, .74), (speaker, -1.0, -2.7, 8, .74), (laptop_stand, -2.65, -2.1, -24, 1), (headphones, 2.34, -2.75, -15, 1), (mic, 1.72, -2.25, 0, .95), (mug, 2.4, -1.45, 160, 1), (keyboard, .25, -1.35, 0, 1), (mouse, -1.1, -1.35, 0, 1), (lamp, 3.2, -2.75, 180, 1)):
        with At(x, y, TOP+(.02 if f in (keyboard, mouse) else 0), t, k=k): f()
    light('SPOT', (2.8, -2.5, TOP+1.8), (1.6, -1.8, TOP), lamplight, .15, 'FFCF8A').data.spot_size = rad(120)

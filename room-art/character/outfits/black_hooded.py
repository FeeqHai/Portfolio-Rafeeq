"""Black zip jacket with a hood lying down, from his reference drawing."""
from chibi import *
from outfitA_kit import *
from outfitB_kit import Drape, Body
def build(c):
    BLK = c.mat('Jacket black', '131417', .6, sheen=.08, bump='cotton', spec=.4); BND = c.mat('Jacket band', '1C1D21', .7, sheen=.1, bump='cotton'); LIN = c.mat('Hood lining', 'CFD0D2', .85, sheen=.25, bump='knit')
    TAPE = c.mat('Zip tape', '2C2D33', .6); MET = c.mat('Zip metal', '9A9DA5', .3, metal=.8); TONE = c.mat('Tonal print', '4A4C54', .55); SEAM = c.mat('Seam', '08090A', .6)
    TEE = c.mat('Tee white', 'DAD6CE', .8, bump='cotton'); PANT = c.mat('Trousers charcoal', '393A41', .85, sheen=.15); PBND = c.mat('Trouser band', '2F3036', .85, bump='cotton')
    SHOE = c.mat('Sneaker black', '1F2024', .45, spec=.5); PAN = c.mat('Sneaker panel', '2E2F35', .7, sheen=.2); SOLE = c.mat('Sneaker sole', 'A8A6A2', .55); WHT = c.mat('Flash white', 'DCD8D0', .5); LACE = c.mat('Lace dark', '4A4C54', .7)
    k = dict(sway=1., clear=.06)
    # ---- tee, hanging over the trousers
    c.neck(); SR = [(1.30, .80, .635), (1.6, .78, .615), (1.95, .74, .55), (2.4, .66, .49), (2.75, .48, .41), (2.93, .37, .35)]
    tee = lambda u, v, o=0: (*sup(2*pi*u, *[q+o for q in lerpk(SR, 1.30+1.63*v)]), 1.30+1.63*v)
    c.add('Shirt', grid(72, 26, tee, caps=False), TEE, solid=.03, sway=.25, clear=.04)
    c.add('Shirt hem', tube([tee(i/48, .008, .004) for i in range(50)], .022, .022, RAD, n=100, nu=8), TEE, sway=.25, clear=.045)
    c.add('Shirt neck rib', tube([(*sup(2*pi*i/40, .375, .36, 2), 2.93) for i in range(42)], .045, .035, lambda p: np.array([p[0], p[1], .6]), n=84, nu=10), TEE)
    # ---- trousers, gathered into an ankle band
    leg = c.pants(PANT, r=((0, .40, .47), (.3, .41, .47), (.5, .415, .46), (.62, .39, .43), (.72, .33, .37)), end=.66, folds=.016)
    def ank(u, v, o=0): b = [0, .03, .05, .03][min(3, int(v*3+.5))]; x, y = sup(2*pi*u, .335+b*.5+o, .375+b*.5+o); return (x, -y, .60+.13*v)
    ribbed(c, 'Trouser band.L', [PBND], [(0, 0), (1, None)], ank, 34, .005, 'leg.L'); ribbed(c, 'Trouser band.R', [PBND], [(0, 0), (1, None)], ank, 34, .005, 'leg.R')
    # ---- jacket body
    JK = [(1.2, .87, .70), (1.32, .90, .725), (1.6, .87, .71), (2.1, .80, .65), (2.5, .69, .56), (2.75, .57, .48), (2.92, .45, .42)]; c.TORSO = list(JK)
    gap = lambda v: rad(np.interp(v, [0, .08, .16, .3, 1], [78, 52, 31, 27, 25]))
    def jack(u, v, off=0):
        z = 2.92-1.72*v; r = lerpk(JK, z); g = gap(v); a = g+(2*pi-2*g)*u; w = .010*math.sin(9*a+3*z)*smooth((v-.55)/.3)*smooth((1-v)/.1)+.008*math.sin(15*z+2*math.sin(2*a))*smooth((v-.3)/.3)
        w *= min(1, 12*min(u, 1-u)); x, y = sup(a, r[0]+off+w, r[1]+off+w); return np.array((x, y, z))
    c.add('Jacket', grid(96, 40, jack, closed=False), BLK, solid=.08, **k)
    def hem(u, v, o=0): z = 1.17+.15*v; g = gap(1.); x, y = sup(g+(2*pi-2*g)*u, *[q+o+.012+.012*math.sin(pi*v) for q in lerpk(JK, z)]); return np.array((x, y, z))
    ribbed(c, 'Jacket hem band', [BND], [(0, 0), (1, None)], hem, 60, .006, closed=False, solid=.085, per=6, **k)
    c.add('Seam hem', tube([jack(u, .895, .042) for u in np.linspace(.01, .99, 60)], .010, .008, RAD, n=120, nu=8), SEAM, **k)
    vv = np.linspace(.15, .995, 14)
    for u, n in ((0, 'R'), (1, 'L')):
        c.add('Zip tape.'+n, tube([jack(u, v, .0) for v in vv], .038, .056, RAD, n=60), TAPE, **k)
        ins = -1 if u == 0 else 1; T = []
        L = cat([jack(u, v, .03) for v in vv], 44)
        for i, p in enumerate(L): e = -1 if u == 0 else 1; T.append(ell(p+np.array([e*.040, -.0, 0]), (.020, .028, .011), nu=10, nv=6))
        c.add('Zip teeth.'+n, join(*T), MET, sub=0, **k)
    p = jack(1, .86, .07)+[-.035, 0, 0]; c.add('Zip slider', join(ell(p, (.035, .025, .045)), ell(p+[0, -.018, -.095], (.022, .014, .062))), MET, **k)
    # pockets: raised welt, dark opening line
    for sd, n in ((-1, 'R'), (1, 'L')):
        P = lambda o, dx=0: [front(JK, (x+dx)*sd, z, .04+o) for x, z in ((.47, 1.84), (.52, 1.71), (.575, 1.58), (.62, 1.46))]
        c.add('Pocket welt.'+n, tube(P(.006), .044, .022, lambda p: np.array([p[0]*.5, -1., 0]), n=20, prof=lambda v: min(1, 6*min(v, 1-v)+.55)), BND, **k); c.add('Pocket line.'+n, tube(P(.012, -.046), .010, .010, lambda p: np.array([p[0]*.5, -1., 0]), n=20, nu=8), SEAM, **k)
    # tonal chest detail: a little label made of plain bars
    for i, (a, b) in enumerate(((.42, .62), (.42, .57), (.42, .60))): c.add(f'Chest print {i}', tube([front(JK, x, 2.27-.052*i, .043) for x in np.linspace(a, b, 5)], .017, .006, lambda p: np.array([p[0]*.6, -1., 0]), n=14, nu=10), TONE, **k)
    # ---- hood: a soft bowl lying on the back; lining inside, shell outside, piped edge
    # keys by angle from the front (deg): (angle, seam rx, seam ry, seam z, rim rx, rim ry, rim z, belly out, bottom z)
    K = [(26, .50, .50, 2.56, .60, .58, 2.55, .02, 2.44), (45, .44, .46, 2.66, .67, .64, 2.68, .05, 2.54), (70, .41, .42, 2.80, .70, .66, 2.88, .08, 2.62), (100, .41, .40, 2.84, .69, .70, 2.985, .10, 2.58), (140, .41, .40, 2.84, .69, .80, 2.99, .14, 2.36), (180, .41, .40, 2.84, .69, .84, 2.98, .16, 2.20)]
    A_ = np.arange(-60, 421.); E_ = np.minimum(np.abs(A_), np.abs(360-A_)); G = np.exp(-.5*(np.arange(-24, 25)/9.)**2); G /= G.sum()
    TB = [np.convolve(np.interp(E_, [q[0] for q in K], [q[i] for q in K]), G, 'same') for i in range(1, 9)]      # softened, so no corner at the back
    def hk(u): d = 26+(360-52)*u; return rad(d), [float(np.interp(d, A_, q)) for q in TB]
    def rim(u): a, q = hk(u); return np.array((*sup(a, q[3], q[4], 2.1), q[5]))
    def lining(u, v): a, q = hk(u); n = np.array((*sup(a, q[0], q[1], 2.1), q[2])); r = rim(u); return n+(r-n)*v+np.array([0, 0, -.05*math.sin(pi*v)])
    def shell(u, v):
        a, q = hk(u); r = rim(u); b = np.array((*sup(a, *[w+.03 for w in lerpk(JK, q[7])]), q[7])); o = np.array((*sup(a, 1, 1, 2), 0)); f = .018*math.sin(5*pi*v+1)*smooth(abs(u-.5)*-5+1.6)*math.sin(pi*v); return r+(b-r)*v+o*((q[6]+.06)*math.sin(pi*v)**.8+f)
    c.add('Hood lining', grid(96, 10, lining, closed=False), LIN, solid=.04); c.add('Hood', grid(96, 18, shell, closed=False), BLK, solid=.05)
    c.add('Hood edge', tube([rim(u) for u in np.linspace(0, 1, 50)], .038, .038, RAD, n=130, nu=12), BND)
    c.add('Hood seam', tube([shell(.5, v)+[0, .026, 0] for v in np.linspace(.04, .97, 10)], .012, .010, (0, 1, 0), n=30, nu=8), SEAM)
    # ---- sleeves
    s = c.sleeves(BLK, folds=.016); c.cuffs(BND, r=.268)
    c.both('Sleeve seam', tube([s(pi/2, q, .002) for q in np.linspace(.05, 1.16, 16)], .010, .008, (1., 0, 0), n=60, nu=8), SEAM, 'arm')
    # ---- shoes
    c.shoes(SHOE, SOLE); K_ = ShoeKit(c); K_.panel('Toe panel', PAN, [((0, -.52, .30), (0, .80, .60))]); K_.laces(LACE, ys=(-.60, -.53, -.46))
    for n, sd in (('out', 1), ('in', -1)): c.both('Flash '+n, tube([K_.side(y, z, .008, sd) for y, z in ((-.36, .24), (-.30, .31), (-.24, .38), (-.18, .45))], .036, .012, (sd, 0, .3), n=16, nu=12), WHT, 'foot')
    Drape(c, Body(JK))

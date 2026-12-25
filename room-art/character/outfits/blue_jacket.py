"""The current blue and orange jacket, rebuilt for v3. Use it as the example for new outfits."""
from chibi import *
from outfitB_kit import Drape, Body
def build(c):
    BLUE = c.mat('Jacket blue', '1E55C2', .7, sheen=.25, bump='cotton'); ORNG = c.mat('Orange trim', 'EE9A35', .55); TAN = c.mat('Collar lining', 'E9AE62', .75)
    TEE = c.mat('Tee white', 'E2DFD8', .8, bump='cotton'); PANT = c.mat('Trousers', '31333C', .85, bump='cotton'); WHT = c.mat('Rubber white', 'DBD7CF', .5); DARK = c.mat('Badge dark', '3A2A3C', .6)
    c.neck(); c.shirt(TEE); leg = c.pants(PANT); c.shoes(BLUE, WHT, toe=WHT, lace=TAN)
    # open jacket body: u runs round the back from one front edge to the other
    JK = [(1.2, .82, .68), (1.32, .85, .70), (1.6, .84, .69), (2.1, .79, .64), (2.5, .69, .56), (2.75, .57, .48), (2.92, .45, .42)]; c.TORSO = [(z, a, b) for z, a, b in JK]
    def jack(u, v, off=0):
        z = 2.92-1.72*v; r = lerpk(JK, z); g = rad(np.interp(v, [0, .3, 1], [33, 25, 24])); x, y = sup(g+(2*pi-2*g)*u, r[0]+off, r[1]+off); return np.array((x, y, z))
    k = dict(sway=1., clear=.09); RD = lambda p: np.array([p[0], p[1], .001])
    c.add('Jacket', grid(72, 30, jack, closed=False), BLUE, solid=.08, **k)
    for u, n in ((0, 'R'), (1, 'L')): c.add('Jacket trim.'+n, tube([jack(u, v, .012) for v in np.linspace(.02, 1, 9)], .05, .055, RD), ORNG, **k)
    c.add('Jacket hem trim', tube([jack(u, .985, .02) for u in np.linspace(0, 1, 33)], .045, .05, RD, n=100), ORNG, **k)
    def coll(u, v, off=0):
        g = rad(33+4*v); a = g+(2*pi-2*g)*u; e = abs(2*u-1)**4; r = .45+.2*v+.1*e*v+off; x, y = sup(a, r, r*.95, 2); return np.array((x, y, 2.86+(.13+.05*e)*v))
    c.add('Collar', grid(64, 6, coll, closed=False), BLUE, solid=.05); c.add('Collar trim', tube([coll(u, 1) for u in np.linspace(0, 1, 40)], .042, .042, RD, n=120, nu=10), ORNG)
    s = c.sleeves(BLUE); c.cuffs(BLUE); c.both('Sleeve stripe', tube([s(pi/2, q, .004) for q in np.linspace(.0, 1.25, 18)], .055, .02, lambda p: np.array([1., 0, 0]), n=50), ORNG, 'arm')
    c.both('Trouser stripe', tube([leg(pi/2, q, .0) for q in np.linspace(.12, .74, 7)], .05, .02, (1, 0, 0)), ORNG, 'leg')
    # pockets, badge, shirt zip, belt
    def front(x, z, off): q = lerpk(JK, z); return np.array((x, -q[1]*(1-(abs(x)/q[0])**2.4)**(1/2.4)-.04-off, z))
    for sd, n in ((-1, 'R'), (1, 'L')): c.add('Pocket trim.'+n, tube([front(x*sd, z, .012) for x, z in ((.46, 1.82), (.51, 1.68), (.57, 1.54), (.61, 1.42))], .032, .026, lambda p: np.array([p[0]*.5, -1., 0]), n=16), ORNG, **k)
    bq = rz(24); c.add('Badge', ell(front(.45, 2.24, .012), (.085, .03, .10), bq), ORNG); c.add('Badge inner', ell(front(.45, 2.24, .034), (.05, .02, .062), bq), DARK)
    SR = ((1.25, .72, .52), (1.9, .74, .54), (2.4, .66, .49), (2.75, .48, .41), (2.93, .37, .35)); sf = lambda z, o: np.array((0, -lerpk(SR, z)[1]-o, z))
    c.add('Shirt zip', tube([sf(z, .008) for z in np.linspace(1.55, 2.84, 9)], .02, .018, (0, -1, 0), n=30, nu=8), ORNG); c.add('Zip pull', ell(sf(2.70, .035), (.032, .02, .065)), ORNG)
    BLT = c.mat('Belt', '15151A', .45); SIL = c.mat('Buckle', 'D5D8DE', .3, metal=.7); c.add('Belt', grid(72, 5, lambda u, v: (*sup(2*pi*u, .775, .59), 1.42+.11*v), caps=False), BLT, solid=.03)
    c.add('Buckle', mapv(ell((0, -.61, 1.475), (.085, .02, .055), nu=4*7), lambda p: p), SIL)
    Drape(c, Body(JK))

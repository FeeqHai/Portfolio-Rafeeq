"""Navy tracksuit: open zip jacket over a white tee, two thin white stripes on sleeves and trousers, off-white sneakers."""
from outfitB_kit import *
def build(c):
    NAVY = c.mat('Track navy', '182242', .6, sheen=.12, bump='cotton', spec=.3); RIB = c.mat('Track rib', '121A33', .75, sheen=.1); LIN = c.mat('Track lining', '2F3A5E', .75); STR = c.mat('Track stripe', 'DAD6CE', .55)
    TEE = c.mat('Tee white', 'DAD6CE', .82, bump='cotton'); SHOE = c.mat('Sneaker off-white', 'D9D4C9', .5); SOLE = c.mat('Sneaker sole', 'CFC9BC', .6); PAN = c.mat('Sneaker suede', 'C2BAAA', .85, sheen=.3); ZIP = c.mat('Zip metal', 'B9BECA', .32, metal=.65); THR = c.mat('Track thread', '46527C', .7)
    c.neck(); c.shirt(TEE); leg = trousers(c, NAVY, r=((0, .40, .49), (.35, .41, .465), (.55, .415, .47), (.66, .385, .44), (.80, .355, .41)), end=.765, folds=.021)
    # sneakers
    sn = Sneaker(c, SHOE, SOLE); sn.panel('Toe bumper', PAN, [((0, -.60, .2), (0, 1, .55))]); sn.panel('Heel patch', NAVY, [((0, .24, .3), (0, -1, -.25))]); sn.collar(NAVY); sn.laces(STR)
    # jacket
    K = soften([(1.14, .855, .665), (1.30, .875, .705), (1.42, .88, .715), (1.7, .855, .70), (2.1, .80, .65), (2.5, .69, .56), (2.75, .56, .475), (2.90, .455, .42)]); c.TORSO = K; B = Body(K, .013, (1.3, 1.85)); k = dict(sway=1., clear=.09)
    gap = lambda z: rad(np.interp(z, [1.18, 1.6, 2.4, 2.90], [31, 25, 25, 33])); Z0, Z1, ZT = 1.16, 1.32, 2.90
    def jk(u, z, off=0): g = gap(z); return B.at(g+(2*pi-2*g)*u, z, off)
    c.add('Jacket', grid(110, 46, lambda u, v: jk(u, ZT-(ZT-1.27)*v, .012*(v > .9)-.03*max(0, (v-.96)/.04)**2), closed=False), NAVY, solid=.075, **k)
    ribbed(c, 'Jacket hem rib', RIB, lambda u, v, o: jk(u, Z1-(Z1-Z0)*v, o-.004-.04*float(smooth((.38-v)/.3))), 74, .008, closed=False, solid=.085, **k)
    def coll(u, v, off=0):
        g = rad(33+3*v); a = g+(2*pi-2*g)*u; e = abs(2*u-1)**5; r = .455+.035*math.sin(pi*v*.8)+.075*v+.07*e*v+off; x, y = sup(a, r, r*.95, 2.1); return np.array((x, y, 2.845+(.165+.02*e)*v))
    c.add('Collar', grid(80, 9, coll, closed=False), NAVY, solid=.06); c.add('Collar lining', grid(80, 7, lambda u, v: coll(.004+.992*u, .06+.86*v, -.034), closed=False), LIN, solid=.012)
    c.add('Collar seam', tube([coll(u, .0, .012) for u in np.linspace(0, 1, 44)], .024, .026, RAD, n=130, nu=10), RIB)
    # zip: tape, teeth and a pull on the left edge
    for u, n in ((0, 'R'), (1, 'L')):
        P = [jk(u, z, .004) for z in np.linspace(2.86, 1.19, 26)]; Q = [coll(u, .9), coll(u, .5)]+P; sg = 1 if n == 'L' else -1
        c.add('Zip tape.'+n, tube(Q, .034, .046, RAD, n=70, nu=12), RIB, **k)
        c.add('Zip teeth.'+n, tube([p+np.array([-sg*.030, -.026, 0]) for p in Q], .015, .017, RAD, n=300, nu=8, prof=lambda v: .82+.18*math.cos(2*pi*50*v)), ZIP, **k)
        c.add('Placket stitch.'+n, stitches([B.at((gap(z)+.17)*(-1 if u else 1), z, .041) for z in np.linspace(2.80, 1.36, 20)], RAD), THR, **k)
    zp = jk(1, 1.36, .05)+np.array([-.03, -.01, 0]); c.add('Zip slider', ell(zp, (.036, .026, .045)), ZIP, **k); c.add('Zip pull', tube([zp+[0, -.022, -.02], zp+[0, -.03, -.08], zp+[0, -.028, -.13]], .021, .011, (0, -1, 0), n=10, nu=10), ZIP, sway=1.3, clear=.09)
    # sleeves, cuffs, two stripes from the collar to the cuff
    s = c.sleeves(NAVY, folds=.015); c.cuffs(RIB)
    for i, d in enumerate((-1, 1)):
        c.both(f'Sleeve stripe {i}', tube([s(pi/2+d*.165, q, .003) for q in np.linspace(.0, 1.26, 46)], .023, .014, lambda p: np.array([p[0], p[1], .001]), n=92, nu=10), STR, 'arm')
        c.both(f'Trouser stripe {i}', tube([leg(pi/2+d*.125, q, .0) for q in np.linspace(.0, .675, 34)], .023, .014, (1, 0, 0), n=68, nu=10), STR, 'leg')
    # welt pockets, chest mark
    for sd, n in ((-1, 'R'), (1, 'L')): c.add('Welt pocket.'+n, tube([B.front(sd*x, z, .042)for x, z in ((.50, 1.86), (.545, 1.74), (.585, 1.62), (.62, 1.50))], .030, .018, lambda p: np.array([p[0]*.5, -1., 0]), n=20, prof=lambda v: min(1, .55+4*min(v, 1-v))), RIB, **k)
    m = lambda x, z: B.front(x, z, .043); fr = lambda p: np.array([p[0]*.6, -1, 0])
    c.add('Chest mark', join(tube([m(.36, 2.27), m(.40, 2.295), m(.44, 2.32)], .015, .012, fr, n=14, nu=10), ell(m(.475, 2.27), (.017, .014, .017))), STR, **k)          # an invented mark: a dash and a dot
    Drape(c, B)

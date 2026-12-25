"""Maroon varsity jacket, cream sleeves, letter R. Original design."""
from chibi import *
from outfitA_kit import *
from outfitB_kit import Drape, Body
def build(c):
    MAR = c.mat('Varsity wool', '7A1F2E', .85, sheen=.45, bump='cotton'); CRM = c.mat('Sleeve leather', 'CABA9B', .45, bump='leather', coat=.12, spec=.45); RIB = [c.mat('Rib maroon', '6B1826', .85, sheen=.3), c.mat('Rib cream', 'D6CAB2', .85, sheen=.3)]
    TEE = c.mat('Tee cream', 'D9D1C0', .8, bump='cotton'); JEAN = c.mat('Jeans', '25344F', .85, sheen=.25); CUFF = c.mat('Jean cuff', '7D90AC', .9, bump='denim'); STI = c.mat('Stitch', 'C58A45', .7)
    CHEN = c.mat('Chenille', 'DAD0BA', .95, sheen=.6, bump='knit'); FELT = c.mat('Felt', '1F2F52', .95, sheen=.3); SNAP = c.mat('Snap', 'D2C6AC', .25, coat=.5); RING = c.mat('Snap ring', 'B59A62', .3, metal=.8); SEAM = c.mat('Seam maroon', '521320', .8)
    UP = c.mat('Sneaker cream', 'D5CCB9', .6, bump='leather'); SUE = c.mat('Sneaker suede', '2A3C60', .9, sheen=.5); GUM = c.mat('Gum sole', 'A8703F', .5); LACE = c.mat('Lace cream', 'DCD5C6', .8); ACC = c.mat('Sneaker maroon', '8A2636', .7)
    k = dict(sway=1., clear=.06)
    c.seam = .0; c.neck(); c.shirt(TEE); leg = c.pants(JEAN, r=((0, .40, .47), (.35, .395, .45), (.6, .375, .42), (.80, .35, .39)), end=.70)
    c._legprof = ((0, .40, .47), (.35, .395, .45), (.48, .40, .45), (.54, .445, .495), (.80, .445, .495))     # so the hem clears the turn-up as well
    # ---- turned-up jeans cuff with a rolled lower edge
    def turn(u, v, o=0): q = .55+.18*v; w, d = .388+.012*math.sin(pi*v), .435+.012*math.sin(pi*v); x, y = sup(2*pi*u, w+o, d+o); return np.array([x, -y, q])
    O2 = lambda p: np.array([p[0], p[1], 0.])
    c.both('Jeans cuff', grid(64, 7, turn, caps=False), CUFF, 'leg', solid=.05); c.both('Jeans cuff fold', tube([turn(i/40, 1) for i in range(42)], .034, .030, O2, n=84, nu=12), CUFF, 'leg')
    c.both('Jeans cuff stitch', tube([turn(i/40, .22, .024) for i in range(42)], .008, .008, O2, n=84, nu=8), STI, 'leg'); c.both('Jeans side stitch', tube([leg(pi/2, q, .0) for q in np.linspace(.08, .56, 7)], .010, .010, (1, 0, 0), n=30, nu=8), STI, 'leg')
    # ---- jacket: snapped shut to mid chest, open above
    JK = [(1.2, .88, .71), (1.32, .895, .72), (1.6, .865, .705), (2.1, .80, .65), (2.5, .70, .57), (2.75, .57, .48), (2.92, .45, .42)]; c.TORSO = list(JK)
    gz = lambda z: rad(float(np.interp(z, [1.1, 2.06, 2.16, 2.3, 2.5, 2.7, 2.92], [.2, .2, 2.5, 8.5, 17, 25, 33])))
    def jack(u, v, off=0): z = 2.86-1.56*v; r = lerpk(JK, z); g = gz(z); x, y = sup(g+(2*pi-2*g)*u, r[0]+off, r[1]+off); return np.array((x, y, z))
    c.add('Jacket', grid(97, 46, jack, closed=False), MAR, solid=.08, **k)
    def hem(u, v, o=0): z = 1.12+.23*v; x, y = sup(2*pi*u, *[q+o+.015+.012*math.sin(pi*v) for q in lerpk(JK, max(z, 1.2))]); return np.array((x, y, z))
    ST = [(0, 0), (.26, 1), (.42, 0), (.58, 1), (.74, 0), (1, None)]; ribbed(c, 'Jacket hem rib', RIB, ST, hem, 72, .009, solid=.075, per=6, **k)
    c.add('Seam hem', tube([jack(u, .957, .042) for u in np.linspace(0, 1, 60)], .010, .008, RAD, n=120, nu=8), SEAM, **k)
    # placket on his left edge laps over the right one
    zz = np.r_[np.linspace(1.36, 2.02, 7), np.linspace(2.12, 2.85, 9)]; F_ = lambda p: np.array([p[0]*.5, -1., 0])
    ed = lambda z, u, o: jack(u, (2.86-z)/1.56, o)
    c.add('Edge', tube([ed(z, 1, .0) for z in zz], .035, .052, RAD, n=70), MAR, **k); c.add('Placket', tube([ed(z, 0, .022) for z in zz], .072, .042, F_, n=80, nu=20), MAR, **k)
    c.add('Placket stitch', tube([ed(z, 0, .058)+[-.048, 0, 0] for z in zz], .006, .010, F_, n=80, nu=8), SEAM, **k)
    def snap(n, p): q = rx(0); c.add(f'Snap ring {n}', ell(p, (.050, .018, .050)), RING, **k); c.add(f'Snap {n}', ell(p+[0, -.012, 0], (.038, .018, .038)), SNAP, **k)
    for i, z in enumerate((1.50, 1.74, 1.98)): snap(i, ed(z, 0, .070))
    snap(3, ed(2.44, 0, .066)); snap(4, front([(z, a, b) for z, a, b in JK], 0, 1.235, .070))
    # ---- striped stand-up rib collar
    def coll(u, v, o=0): g = rad(33+3*v); r = .500+.055*v+o; x, y = sup(g+(2*pi-2*g)*u, r, r*.96, 2); return np.array((x, y, 2.835+.150*v))
    ribbed(c, 'Collar', RIB, [(0, 0), (.30, 1), (.48, 0), (.64, 1), (.82, 0), (1, None)], coll, 40, .006, closed=False, solid=.055, per=6)
    c.add('Collar seam', tube([jack(u, .0, .012) for u in np.linspace(0, 1, 40)], .040, .036, RAD, n=120, nu=12), MAR)
    c.add('Collar edge', tube([coll(u, 1) for u in np.linspace(0, 1, 40)], .032, .030, RAD, n=120, nu=12), RIB[0])
    # ---- sleeves
    s = c.sleeves(CRM, folds=.015); r_ = lambda v: .272*float(np.interp(v, [0, .12, .8, 1], [1.0, 1.05, 1.0, .93]))
    for n in 'LR': ribbed(c, 'Cuff.'+n, RIB, ST, lambda u, v, o=0: ((r_(v)+o)*math.sin(2*pi*u), (r_(v)+o)*math.cos(2*pi*u), 1.24+.22*v), 32, .008, 'arm.'+n, solid=.045)
    # ---- pockets: leather welts
    for sd, n in ((-1, 'R'), (1, 'L')):
        P = lambda o: [front(JK, x*sd, z, .04+o) for x, z in ((.44, 1.86), (.49, 1.75), (.54, 1.64), (.585, 1.53))]
        c.add('Pocket welt.'+n, tube(P(.006), .048, .024, F_, n=20, prof=lambda v: min(1, 6*min(v, 1-v)+.55)), CRM, **k)
    # ---- letter R: felt under chenille
    cx, cz, w, h = .40, 2.13, .115, .165
    S_ = [[(-w, -h), (-w, 0), (-w, h)], [(-w-.045, -h), (-w+.045, -h)], [(-w-.045, h), (0, h), (.06, h-.005), (w, h*.72), (w+.004, h*.45), (w*.8, .035), (.03, .0), (-w, .0)], [(.0, .0), (.055, -h*.45), (w-.01, -h)], [(w-.045, -h), (w+.05, -h)]]
    def letter(name, rr, th, off, mat, vox):
        parts = [tube([front(JK, cx+x, cz+z, off) for x, z in p], rr, th, F_, n=max(10, 7*len(p)), nu=12, prof=lambda v: 1) for p in S_]
        parts += [ell(front(JK, cx+x, cz+z, off), (rr, th, rr), nu=12, nv=8) for p in S_ for x, z in (p[0], p[-1])]; V, F, _ = blob(parts, vox, 3); c.add(name, (V, F, V[:, (0, 2)]*1.3), mat, sub=0, **k)
    letter('Letter felt', .066, .022, .048, FELT, .010); letter('Letter R', .040, .036, .062, CHEN, .009)
    # ---- star patch between the shoulders
    def star(name, r, th, off, mat, vox):
        P = [(r*(1 if i % 2 == 0 else .46)*math.sin(i*pi/5), r*(1 if i % 2 == 0 else .46)*math.cos(i*pi/5)) for i in range(10)]; V = []; n = 10
        O = np.array(cat(P+[P[0]], 101))[:100] if 0 else np.array([np.array(P[i])*(1-t)+np.array(P[(i+1) % 10])*t for i in range(10) for t in np.linspace(0, 1, 9)[:-1]]); m = len(O)
        rings = [(1, off-.04), (1, off+th*.5), (.97, off+th*.85), (.90, off+th), (.6, off+th*1.05), (.3, off+th*1.05), (.02, off+th*1.05)]
        for k_, o_ in rings: V += [front(JK, q[0]*k_, 2.02+q[1]*k_, o_, 1) for q in O]
        F = [(j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i) for j in range(len(rings)-1) for i in range(m)]+[tuple((len(rings)-1)*m+i for i in range(m))]; V = np.array(V); c.add(name, (V, F, V[:, (0, 2)]*1.3), mat, **k)
    star('Star felt', .30, .02, .048, FELT, 0); star('Star patch', .235, .035, .062, CHEN, 0)
    # ---- shoes
    c.shoes(UP, GUM); K_ = ShoeKit(c); K_.panel('Toe guard', SUE, [((0, -.62, .30), (0, .62, .78))]); K_.laces(LACE, ys=(-.60, -.53, -.46))
    for n, sd in (('out', 1), ('in', -1)): c.both('Side bar '+n, tube([K_.side(y, z, .008, sd) for y, z in ((-.40, .23), (-.30, .33), (-.22, .42), (-.16, .50))], .045, .012, (sd, 0, .3), n=16, nu=12), ACC, 'foot')
    Drape(c, Body(JK))

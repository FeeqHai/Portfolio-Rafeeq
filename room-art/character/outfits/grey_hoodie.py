"""Grey pullover hoodie with drawstrings and kangaroo pocket, black joggers, light sneakers."""
from outfitB_kit import *
def build(c):
    GREY = c.mat('Hoodie grey', '74757A', .88, sheen=.35, bump='cotton', spec=.2); RIB = c.mat('Hoodie rib', '65666B', .9, sheen=.25, spec=.2); LIN = c.mat('Hood lining', '55575E', .95, spec=.1); THR = c.mat('Hoodie thread', '55575D', .8); CORD = c.mat('Drawcord', '2A2B30', .7); TIP = c.mat('Cord tip', 'C9CCD2', .3, metal=.7)
    TEE = c.mat('Tee white', 'DAD6CE', .82, bump='cotton'); JOG = c.mat('Joggers black', '25262B', .88, sheen=.3, bump='cotton', spec=.2); JRB = c.mat('Joggers rib', '1D1E22', .9, sheen=.2, spec=.2); SHOE = c.mat('Sneaker white', 'DAD6CE', .5); SOLE = c.mat('Sneaker sole', 'CBC6BB', .6); PAN = c.mat('Sneaker grey', 'B4B3B0', .8, sheen=.2)
    c.neck(); c.add('Neck rib tee', tube([(*sup(2*pi*i/40, .375, .36, 2), 2.90) for i in range(42)], .05, .035, lambda p: np.array([p[0], p[1], .6]), n=84, nu=10), TEE)
    trousers(c, JOG, r=((0, .40, .49), (.25, .405, .47), (.42, .41, .47), (.52, .38, .435), (.60, .30, .345)), end=.60, folds=.018); c.cuffs(JRB, r=.315, a=.50, b=.74, ribs=34, space='leg', name='Ankle rib', ky=1.14)
    sn = Sneaker(c, SHOE, SOLE); sn.panel('Toe bumper', PAN, [((0, -.62, .2), (0, 1, .55))]); sn.panel('Heel patch', PAN, [((0, .24, .3), (0, -1, -.25))]); sn.collar(SHOE, rx_=.325, ry_=.385, w=.055, th=.038); sn.laces(PAN)
    # body
    K = soften([(1.08, .865, .65), (1.24, .88, .685), (1.34, .905, .725), (1.48, .91, .735), (1.8, .87, .705), (2.15, .81, .65), (2.5, .70, .565), (2.72, .56, .47), (2.84, .44, .40)]); c.TORSO = [(z, max(a, .88) if z < 1.5 else a, max(b, .72) if z < 1.5 else b) for z, a, b in K]; B = Body(K, .014, (1.35, 1.9), 8, .6); k = dict(sway=1., clear=.09)
    c.add('Hoodie', grid(128, 48, lambda u, v: B.at(2*pi*u, 1.25+(2.84-1.25)*v, .012*(v < .12)-.075*max(0, 1-v/.05)**2)), GREY, **k)
    ribbed(c, 'Hoodie hem rib', RIB, lambda u, v, o: B.at(2*pi*u, 1.10+.215*v, o-.004-.05*float(smooth((v-.62)/.3))), 84, .009, solid=.07, **k)
    c.sleeves(GREY, r=((-.10, .15), (.0, .22), (.16, .25), (.5, .28), (.9, .325), (1.2, .33), (1.30, .27)), folds=.016); c.cuffs(RIB)
    # hood lying round the neck: one soft roll, thin at the throat, deep behind the head
    A_ = [0, 22, 50, 90, 135, 180]; tab = dict(r=[.50, .555, .62, .665, .70, .72], z=[2.60, 2.70, 2.80, 2.835, 2.75, 2.60], w=[.075, .11, .155, .205, .235, .25], h=[.10, .115, .125, .125, .20, .33], t=[0, 5, 10, 14, 10, 0]); ang = np.linspace(-180, 180, 361)
    cur = {q: np.convolve(np.pad(np.interp(np.abs(ang), A_, v), 14, mode='wrap'), np.hanning(17)/np.hanning(17).sum(), 'same')[14:-14] for q, v in tab.items()}
    def hood(a, b, off=0):
        "a: round the neck, 0 = throat. b: round the roll, 0 = outward, 90 = up, 180 = toward the neck"
        g = lambda q: float(np.interp((math.degrees(a)+180) % 360-180, ang, cur[q])); w, h, t = g('w')+off, g('h')+off, rad(g('t')); cb, sb = math.cos(b), math.sin(b); e = .85; X = w*np.sign(cb)*abs(cb)**e; Y = h*np.sign(sb)*abs(sb)**e
        R_ = g('r')+X*math.cos(t)+Y*math.sin(t); return np.array([math.sin(a)*R_, -math.cos(a)*R_, g('z')+Y*math.cos(t)-X*math.sin(t)])
    c.add('Hood', grid(120, 32, lambda u, v: hood(2*pi*u, -2*pi*v), caps=False), GREY)
    out = lambda b: (lambda p: hood(math.atan2(p[0], -p[1]), b, .1)-hood(math.atan2(p[0], -p[1]), b))
    ring = lambda b, off, n=73: [hood(2*pi*i/(n-1), b, off) for i in range(n+1)]
    E_ = rad(112); c.add('Hood edge', tube(ring(E_, .004), .055, .026, out(E_), n=222, nu=12), GREY); c.add('Hood stitch', stitches(ring(rad(80), .000), out(rad(80)), n=500), THR)
    c.add('Hood lining', grid(80, 6, lambda u, v: hood(2*pi*u, rad(150))*np.array([1, 1, 0])*(1-v*.45)+np.array([0, 0, hood(2*pi*u, rad(150))[2]-.08*v]), caps=False), LIN, solid=.02)
    c.add('Hood back seam', tube([hood(pi, rad(q), .002) for q in np.linspace(75, -60, 12)], .014, .012, lambda p: np.array([0, 1, .4*(p[2]-2.6)]), n=40, nu=8), THR)
    # drawstrings
    for sd, n in ((-1, 'R'), (1, 'L')):
        e = hood(sd*rad(17), rad(-5), .008); q0 = np.array([e[0], e[1], e[2]]); x = .15; L_ = 2.10 if sd > 0 else 2.04
        c.add('Eyelet.'+n, tube([q0+np.array([.036*math.cos(t), -.004, .036*math.sin(t)]) for t in np.linspace(0, 2*pi+.3, 20)], .012, .012, (0, -1, 0), n=40, nu=8), TIP, sway=1.)
        P = [q0+[0, .02, 0], q0+[0, -.035, -.02]]+[B.front(sd*(x+.012*math.sin(9*z)), z, .035) for z in np.linspace(2.42, L_, 5)]
        c.add('Drawstring.'+n, tube(P, .021, .021, (0, -1, 0), n=50, nu=10), CORD, sway=1.5, clear=.09); d = P[-1]; c.add('Drawstring tip.'+n, tube([d+[0, 0, .015], d+[0, -.002, -.04], d+[0, -.003, -.095]], .027, .027, (0, -1, 0), n=12, nu=12), TIP, sway=1.5, clear=.09)
    # kangaroo pocket: a raised panel with curved hand openings
    pw = lambda z: float(np.interp(z, [1.35, 1.38, 1.42, 1.54, 1.63, 1.73, 1.83, 1.88], [.505, .525, .53, .53, .505, .43, .36, .335])); ZB, ZP = 1.345, 1.88
    def pk(u, z, off=0): t = 2*u-1; w = pw(z); edge = abs(t)**10*float(smooth((z-1.50)/.12)); return B.front(t*w, z, .036+.032*edge+off)
    c.add('Pocket', grid(56, 34, lambda u, v: pk(u, ZB+(ZP-ZB)*v), closed=False), GREY, solid=.04, **k)
    fr = lambda p: np.array([p[0]*.5, -1, 0])
    for sd, n in ((-1, 'R'), (1, 'L')):
        u = lambda i: .5+sd*(.5-i); ed = np.linspace(1.53, 1.865, 14); c.add('Pocket edge rib.'+n, tube([pk(u(.018), z, .012) for z in ed], .034, .026, fr, n=44), RIB, **k)
        c.add('Pocket opening.'+n, tube([pk(u(-.022), z, -.030) for z in ed[1:]], .022, .012, fr, n=44, prof=lambda v: min(1, .3+4*min(v, 1-v))), CORD, **k)
        c.add('Pocket stitch side.'+n, stitches([pk(u(.085), z, .022) for z in np.linspace(1.53, 1.82, 12)], fr), THR, **k); c.add('Pocket stitch low.'+n, stitches([pk(u(.045), z, .022) for z in np.linspace(1.51, 1.39, 8)], fr), THR, **k)
    for z, q in ((1.838, .1), (1.808, .1)): c.add(f'Pocket stitch {z}', stitches([pk(u, z, .022) for u in np.linspace(q, 1-q, 24)], fr), THR, **k)
    Drape(c, B)

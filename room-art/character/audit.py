"""Clipping and motion checks. Depths are in model units (he is about 6.2 tall). Numbers > .04 are visible."""
from chibi import *
def _ev(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); V = np.empty(len(m.vertices)*3, np.float32); m.vertices.foreach_get('co', V); F = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return V.reshape(-1, 3).astype(float), F
def _depth(V, B):
    "how deep points V sit inside closed mesh B"
    (W, F), T = B; lo, hi = W.min(0), W.max(0); V = V[((V > lo) & (V < hi)).all(1)]; d = 0.
    for v in V[::max(1, len(V)//500)]:
        p, n, _, r = T.find_nearest(Vector(v))
        if p is not None and (p-Vector(v)).dot(n) > 0 and r > d:
            h = T.ray_cast(Vector(v), Vector((.31, .17, .93)))
            if h[0] is not None and h[1].dot(Vector((.31, .17, .93))) > 0: d = r
    return d
def check(c, tol=.04):
    O = {p['name']: p['o'] for p in c.parts if not p['o'].hide_render}; M = {}; R = {}
    def g(n):
        if n not in M: V, F = _ev(O[n]); M[n] = ((V, F), BVHTree.FromPolygons([Vector(v) for v in V], F))
        return M[n]
    def put(k, d, t=tol):
        if d > t: R[k] = round(float(d), 3)
    hand = {n: next(k for k in O if k.startswith('Hand ') and k.endswith(n)) for n in 'LR'}; hv = {n: g(hand[n])[0][0] for n in 'LR'}
    for n in 'LR':
        put(f'hand.{n} in head', _depth(hv[n], g('Head'))); put(f'hand.{n} in trousers', _depth(hv[n], g('Pants')), .05)
        q = c.tinv_xy(hv[n]); r = np.array([lerpk(c.TORSO, min(max(z, 1.15), 2.9)) for z in q[:, 2]]); k = ((np.abs(q[:, 0])/r[:, 0])**2.4+(np.abs(q[:, 1])/r[:, 1])**2.4)**(1/2.4); k[(q[:, 2] < 1.15) | (q[:, 2] > 2.9)] = 9; put(f'hand.{n} in body clothes', max(0, (1-k.min()))*r[:, 1].mean(), .06)
        sl = [k for k in O if k.startswith('Sleeve.'+n) or k == 'Sleeve.'+n]; ot = 'R' if n == 'L' else 'L'
        if f'Sleeve.{n}' in O:
            C = c.L['arm.'+n][0]; V = g(f'Sleeve.{n}')[0][0]; s_ = np.array([np.argmin(((C-v)**2).sum(1)) for v in V])/len(C); put(f'sleeve.{n} in head', _depth(V, g('Head'))); far = V[s_ > .45]
            put(f'sleeve.{n} in trousers', _depth(far, g('Pants')), .06)
            if f'Sleeve.{ot}' in O: put(f'sleeve.{n} in sleeve.{ot}', _depth(far, g(f'Sleeve.{ot}')), .06); put(f'hand.{n} in sleeve.{ot}', _depth(hv[n], g(f'Sleeve.{ot}')), .06)
        sh = g(f'Shoe.{n}')[0][0]; so = g(f'Sole.{n}')[0][0]; put(f'foot.{n} under floor', -so[:, 2].min(), .012)
    put('hand in hand', _depth(hv['L'], g(hand['R'])), .05); put('shoe in shoe', _depth(g('Sole.L')[0][0], g('Sole.R')), .02)
    for k in O:                                            # trousers poking through the jacket, collars and hoods in the jaw
        if k.startswith(('Collar', 'Hood', 'Track collar', 'Neck rib')): put(f'{k} in head', _depth(g(k)[0][0], g('Head')), .05)
    gl = np.concatenate([g(k)[0][0] for k in O if k.startswith('Glasses rim')]); put('hand near glasses', max(_depth(gl, g(hand[n])) for n in 'LR'), .02)
    return R
def motion(c, clip):
    R = {}; E = list(clip.EXPOSE); H = [b-a for a, b in zip(E, E[1:]+[clip.N])]
    if len(set(H)) < 3: R['holds'] = f'only {len(set(H))} different hold lengths'
    prev = None
    for f in E+[clip.N]:
        P = {**REST, **clip.pose(f)}; c._spine(P); c.L = {}; c.handk = {}; c._headframe(P); s = {}
        for n, sd in (('L', 1), ('R', -1)):
            c._legcurve(P, n, sd); o, B = c.L['foot.'+n]; q = np.array([[.3, -.6, 0], [-.3, -.6, 0], [0, .4, 0]]); s[n] = o+q@B.T
        if prev:
            for n in 'LR':
                dn = (s[n][:, 2] < .012)&(prev[n][:, 2] < .012); d = np.linalg.norm((s[n]-prev[n])[:, :2], axis=1)
                if dn.all() and d.min() > .02: R.setdefault('foot sliding', []).append([f, n, round(float(d.min()), 3)])
        prev = s
    a, b = ({**REST, **clip.pose(x)} for x in (0, clip.N)); c._spine(a); c._headframe(a); x = c.hO.copy(); c._spine(b); c._headframe(b)
    if np.linalg.norm(x-c.hO) > .01: R['loop seam'] = 'first and last pose differ'
    return R

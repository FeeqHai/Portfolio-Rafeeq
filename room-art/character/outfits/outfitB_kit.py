"""Tailoring helpers shared by navy_track.py and grey_hoodie.py (wardrobe artist outfitB)."""
from chibi import *
RAD = lambda p: np.array([p[0], p[1], .001])
class Body:
    "a garment surface K=[(z,rx,ry)..] with soft cloth folds; every trim is drawn on the same surface, so nothing floats or sinks"
    def __init__(s, K, fold=.014, zf=(1.35, 1.75), n=7, ph=0.): s.K = K; s.fold = fold; s.zf = zf; s.n = n; s.ph = ph
    def wave(s, a, z):
        k = float(smooth((s.zf[1]-z)/(s.zf[1]-s.zf[0]))); return s.fold*k*math.sin(s.n*a+s.ph+2.5*z)*(.7+.3*math.sin(3*a+1))
    def at(s, a, z, off=0):
        r = lerpk(s.K, z); w = off+s.wave(a, z); x, y = sup(a, r[0]+w, r[1]+w); return np.array((x, y, z))
    def front(s, x, z, off=0, side=-1):
        r = lerpk(s.K, z); a = math.atan2(x, r[1]*.9)
        for _ in range(12): p = s.at(a, z, off); a += (x-p[0])*1.1
        return s.at(a, z, off)*np.array([1, -side, 1])
def soften(K, n=40):
    "turns a few profile keys into a smooth curve"
    q = cat([k for k in K], n); q = q[np.argsort(q[:, 0])]; return [tuple(r) for r in q]
def ribbed(c, name, mat, fn, ribs, depth=.008, space='torso', closed=True, solid=.05, per=8, nv=9, **k):
    "elastic rib band. fn(u,v,off)->point"
    nu = ribs*per+(0 if closed else 1); return c.add(name, grid(nu, nv, lambda u, v: fn(u, v, depth*math.cos(ribs*2*pi*u)), closed, False), mat, space, solid=solid, sub=0, **k)
def stitches(P, up, w=.0085, on=.034, gap=.026, n=300):
    "a row of small thread dashes along a path. up(p) = outward direction"
    L = cat(P, n); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; at = lambda q: np.array([np.interp(q, l, L[:, i]) for i in range(3)]); m = max(1, int(l[-1]/(on+gap))); st = l[-1]/m
    return join(*[tube([at(st*i+gap/2), at(st*i+st/2), at(st*(i+1)-gap/2)], w, w*.8, up, n=5, nu=6, prof=lambda v: .6+.4*math.sin(pi*v)) for i in range(m)])
def foot(a, q, k=1.): x, y = sup(a, .44*q*k, .64*q*k, 2.35); return x*(1.0-.10*y), y-.15
class Sneaker:
    "low sneaker: Char.shoes plus panels, a padded opening and laces that lie on its surface"
    def __init__(s, c, upper, sole, h=.44):
        s.c = c; c.shoes(upper, sole, h=h)
        def up(u, v): r = max(.02, math.cos(v*pi/2)**.60); x, y = foot(u*2*pi, r*.98); return (x, y+.15*v*v, .13+h*math.sin(v*pi/2))
        s.m = grid(120, 60, up); s.bs = BVHTree.FromPolygons([Vector(v) for v in s.m[0]], s.m[1])
    def top(s, x, y, off=.01):
        p, n, *_ = s.bs.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1))); n = n if n[2] > 0 else -n; return np.array(p)+np.array(n)*off
    def side(s, y, z, off=.01, sd=1):
        p, n, *_ = s.bs.ray_cast(Vector((3*sd, y, z)), Vector((-sd, 0, 0))); n = n if n[0]*sd > 0 else -n; return np.array(p)+np.array(n)*off
    def panel(s, name, mat, cuts, off=.012, solid=.024):
        bm = bmesh.new(); vs = [bm.verts.new(tuple(v)) for v in s.m[0]]; [bm.faces.new([vs[i] for i in f]) for f in s.m[1]]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
        for v in bm.verts: v.co += v.normal*off
        for co, no in cuts: bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
        bm.verts.index_update(); V = np.array([v.co[:] for v in bm.verts]); F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); s.c.both(name, (V, F, V[:, :2]), mat, 'foot', solid=solid, sub=1)
    def collar(s, mat, rx_=.33, ry_=.385, cy=.0, w=.05, th=.045):
        P = []
        for i in range(43): x, y = sup(2*pi*i/40, rx_, ry_, 2.1); P.append(s.top(x, y+cy, .012))
        s.c.both('Shoe opening', tube(P, w, th, (0, 0, 1), n=126, nu=12), mat, 'foot')
    def laces(s, mat, ys=(-.62, -.54, -.46), w=.145):
        for i, y in enumerate(ys): s.c.both('Lace', tube([s.top((w+.012*i)*t, y+.02*abs(t), .012) for t in np.linspace(-1, 1, 7)], .027, .021, (0, -.4, 1), n=18, nu=10), mat, 'foot')
def trousers(c, mat, r, hip=(.735, .555), top=1.55, end=.69, folds=.018):
    "like Char.pants, but the seat curves into the legs so there is no ledge across the front. Returns leg(a,s,off)"
    c.leg_r = max(q[1] for q in r); c._legprof = r
    def leg(a, q, off=0):
        w, d = lerpk(r, q); f = folds*math.sin(26*q+2*math.sin(a))*smooth((q-.22)/.25); x, y = sup(a, w+off+f, d+off+f); return np.array([x, -y, q])
    PZ = [(.90, .55, .33), (.94, .66, .42), (1.0, .72, .475), (1.10, hip[0]+.02, .515), (1.25, hip[0]+.01, .55), (1.40, hip[0], hip[1]), (top, hip[0]*.96, hip[1])]
    pel = grid(56, 22, lambda u, v: (*sup(2*pi*u, *lerpk(PZ, .90+(top-.90)*v)), .90+(top-.90)*v)); L = grid(44, 30, lambda u, v: leg(2*pi*u, -.06+(end+.06)*v)); k = len(L[0])
    c.add('Pants', join(pel, L, (L[0], [f[::-1] for f in L[1]], L[2])), mat, segs=[(len(pel[0]), 'torso'), (k, 'leg.L'), (k, 'leg.R')], remesh=.026); return leg

class Drape:
    """Thigh clearance for layered garments. Char.pose pushes every part with clear > 0 onto the same radius, which flattens ribs and swallows pockets
    when a knee comes up. Here one smooth push is worked out for the garment surface and given to all layers alike, so trims keep their height."""
    NA, NZ = 96, 26
    def __init__(s, c, body, air=.055, z=(1.06, 2.2)):
        s.c = c; s.air = air; s.z = z; s.P = []; A = np.arange(s.NA)*2*pi/s.NA; Z = np.linspace(*z, s.NZ); K = [lerpk(body.K, q) for q in Z]
        s.G = np.array([(*sup(a, *r), q) for q, r in zip(Z, K) for a in A]); s.N = unit(s.G*[1, 1, 0]); k = np.exp(-np.linspace(-2, 2, 11)**2); s.k = k/k.sum()
        for p in c.parts:
            if p['clear'] and p['space'] == 'torso': p['clear'] = 0.; s.P.append((p['o'], *s._w(p['V'])))
        s.base = c.pose; c.pose = s.pose
    def _w(s, V):
        a = (np.arctan2(V[:, 0], -V[:, 1]) % (2*pi))/(2*pi)*s.NA; q = np.clip((V[:, 2]-s.z[0])/(s.z[1]-s.z[0]), 0, 1)*(s.NZ-1); i = a.astype(int) % s.NA; j = np.minimum(q.astype(int), s.NZ-2); f, g = a-np.floor(a), q-j; I = (i+1) % s.NA
        return np.stack([j*s.NA+i, j*s.NA+I, (j+1)*s.NA+i, (j+1)*s.NA+I], 1), np.stack([(1-f)*(1-g), f*(1-g), (1-f)*g, f*g], 1)
    def pose(s, P):
        c = s.c; s.base(P); G = c.tmap(s.G); N = unit(c.tmap(s.G+s.N*.05)-G); t = np.zeros(len(G)); hem = np.array(c.lag.get('hem', (0, 0, 0)), float); G = G+np.clip((2.3-s.G[:, 2:])/1.1, 0, 1)**1.5*hem
        X = c.sp[2][0][:, 0]
        for n, sd in (('L', 1), ('R', -1)):
            C = c.L['leg.'+n][0]; C = np.concatenate([C, C[-1:]]); R_ = np.array([sum(lerpk(c._legprof, q))/2 for q in np.linspace(0, LL, len(C))])+s.air; own = smooth((s.G[:, 0]*sd+.22)/.34); tn = np.zeros(len(G))
            for _ in range(7):
                d = np.linalg.norm((G+N*tn[:, None])[:, None]-C[None], axis=2)-R_[None]; need = -d.min(1); k = .04; tn += np.where(need > k, need, np.where(need < -k, 0, (need+k)**2/(4*k)))*.8
            t = np.maximum(t, np.minimum(tn, .5)*own)
        t = t.reshape(s.NZ, s.NA); h = len(s.k)//2; W = np.max([np.roll(t, i, 1) for i in (-2, -1, 0, 1, 2)], 0); W = sum(w*np.roll(W, i-h, 1) for i, w in enumerate(s.k)); E_ = np.pad(W, ((h, h), (0, 0)), mode='edge'); W = sum(w*E_[i:i+s.NZ] for i, w in enumerate(s.k)); W[-1] = 0
        D = N*W.reshape(-1, 1)
        for o, I, w in s.P:
            v = np.empty(len(I)*3, np.float32); o.data.vertices.foreach_get('co', v); o.data.vertices.foreach_set('co', (v.reshape(-1, 3)+(D[I]*w[..., None]).sum(1)).astype(np.float32).ravel()); o.data.update()
        bpy.context.view_layer.update()

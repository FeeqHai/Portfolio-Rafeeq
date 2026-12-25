"""Shared tailoring helpers for black_hooded.py and varsity.py (wardrobe artist outfitA)."""
from chibi import *
RAD = lambda p: np.array([p[0], p[1], .001])            # tube thickness points away from the body
def front(K, x, z, off=0, side=-1):
    "point on a garment profile K=[(z,rx,ry)..] at sideways x; side -1 front, 1 back"
    a, b = lerpk(K, z); return np.array((x, side*(b+off)*(1-min(.999, abs(x)/(a+off))**2.4)**(1/2.4), z))
def paint(o, nu, rows, closed=True):
    "one material slot per mesh row, so colour borders follow edges exactly"
    n = nu if closed else nu-1
    for p in o.data.polygons: p.material_index = rows[min(p.index//n, len(rows)-1)]
def bands(edges, per=3):
    "[(v,slot),...,(1,None)] -> row positions and the slot of each row"
    v = [edges[0][0]]; r = []
    for (a, m), (b, _) in zip(edges, edges[1:]):
        for i in range(1, per+1): v.append(a+(b-a)*i/per); r.append(m)
    return v, r
def ribbed(c, name, mats, edges, fn, ribs, depth, space='torso', closed=True, solid=.05, per=8, **k):
    "ribbed knit band. fn(u,v,off)->point; edges give the coloured stripes"
    vs, rows = bands(edges); nu = ribs*per+(0 if closed else 1); nv = len(vs)
    m = grid(nu, nv, lambda u, v: fn(u, vs[round(v*(nv-1))], depth*math.cos(ribs*2*pi*u)), closed, False)
    o = c.add(name, m, mats, space, solid=solid, sub=0, **k); paint(o, nu, rows, closed); return o
def foot(a, q, k=1.): x, y = sup(a, .44*q*k, .64*q*k, 2.35); return x*(1.0-.10*y), y-.15
class ShoeKit:
    "extra panels and laces lying on the surface made by Char.shoes"
    def __init__(s, c, h=.5, k=1.):
        s.c = c; s.h = h; s.k = k
        def up(u, v):
            r = max(.02, math.cos(v*pi/2)**.60); x, y = foot(u*2*pi, r*.98, k); return (x, y+.15*v*v, .13+h*math.sin(v*pi/2))
        s.m = grid(96, 48, up); s.bs = BVHTree.FromPolygons([Vector(v) for v in s.m[0]], s.m[1])
    def panel(s, name, mat, cuts, off=.012, solid=.022, sides='LR'):
        "cuts = [(point, normal)...]; keeps the part behind every normal"
        bm = bmesh.new(); vs = [bm.verts.new(tuple(v)) for v in s.m[0]]; [bm.faces.new([vs[i] for i in f]) for f in s.m[1]]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
        for v in bm.verts: v.co += v.normal*off
        for co, no in cuts: bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
        bm.verts.index_update(); V = np.array([v.co[:] for v in bm.verts]); F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
        for n in sides: s.c.add(f'{name}.{n}', (V, F, V[:, :2]), mat, 'foot.'+n, solid=solid, sub=1)
    def top(s, x, y, off=.01):
        p, n, *_ = s.bs.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1))); n = n if n[2] > 0 else -n; return np.array(p)+np.array(n)*off
    def side(s, y, z, off=.01, sd=1):
        p, n, *_ = s.bs.ray_cast(Vector((3*sd, y, z)), Vector((-sd, 0, 0))); n = n if n[0]*sd > 0 else -n; return np.array(p)+np.array(n)*off
    def laces(s, mat, ys=(-.66, -.575, -.49), w=.13):
        for y in ys: s.c.both('Lace', tube([s.top(w*t, y+.018*abs(t), .012) for t in np.linspace(-1, 1, 7)], .024, .02, (0, -.5, 1), n=18, nu=12), mat, 'foot')

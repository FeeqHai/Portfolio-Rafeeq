"""furniture.py: the desk, lamp, ergonomic chair and desk things. Every piece is built around its own origin; place it with At(...).
The person sits at local (0, 0) and faces -Y, so drawers and screens open towards +Y."""
from kit import *
DARK, MESH, STEEL, SHADE = mt('1E2023', .5), mt('33363B', .8, alpha=.86), mt('B9BDC2', .25, .9), mt('26282B', .42, coat=.25)
TOP = 1.72                                                # height of the desk top
def rod(a, b, r, m, bev=.012):
    "like kit's rod, rounder"
    d = Vector(b)-Vector(a); q = cyl((0, 0, 0), r, d.length, m, bev=bev, n=48); q.matrix_world = At.M@Matrix.Translation((Vector(a)+Vector(b))/2)@d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); return q
def _nodes(name, col, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .35
    def math_(op, a, b_=0.):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        for s, v in zip(n.inputs, (a, b_)):
            if isinstance(v, (int, float)): s.default_value = v
            else: nt.links.new(v, s)
        return n.outputs[0]
    return m, nt, b, math_
def weave(col='4A4D52', pitch=.036, hole=.40, solid=False):
    "woven mesh: real holes you can see through (solid: the same weave as cloth, nothing shows through). Needs UVs in room units"
    k = ('weave', col, pitch, hole, solid)
    if k in MATS: return MATS[k]
    m, nt, b, M_ = _nodes('weave', col, .75); uv = nt.nodes.new('ShaderNodeUVMap'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0], sp.inputs[0])
    h = M_('ABSOLUTE', M_('MULTIPLY', M_('SINE', M_('MULTIPLY', sp.outputs[0], pi/pitch)), M_('SINE', M_('MULTIPLY', sp.outputs[1], pi/pitch))))
    if solid: bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .012; nt.links.new(M_('SUBTRACT', 1., h), bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    else: nt.links.new(M_('LESS_THAN', h, hole), b.inputs['Alpha'])
    MATS[k] = m; return m
def wood(light_='B47B4B', dark_='99643A'):
    "quiet grain that runs along the object's own x"
    k = ('wood', light_, dark_)
    if k in MATS: return MATS[k]
    m, nt, b, M_ = _nodes('wood', light_, .45); b.inputs['Coat Weight'].default_value = .12; tc = nt.nodes.new('ShaderNodeTexCoord'); out = []
    for sc, det in (((.16, 2.6, 2.6), 3.), ((.5, 17., 17.), 4.)):
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; nt.links.new(tc.outputs['Object'], mp.inputs[0]); t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1.; t.inputs['Detail'].default_value = det; t.inputs['Distortion'].default_value = .5; nt.links.new(mp.outputs[0], t.inputs[0]); out.append(t.outputs[0])
    rings = M_('ADD', M_('MULTIPLY', M_('SINE', M_('MULTIPLY', out[0], 34.)), .5), .5); v = M_('ADD', M_('MULTIPLY', rings, .45), M_('MULTIPLY', out[1], .55))
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .18; r.color_ramp.elements[0].color = lin(dark_); r.color_ramp.elements[1].position = .72; r.color_ramp.elements[1].color = lin(light_); nt.links.new(v, r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); MATS[k] = m; return m
def surface(f, nu, nv, m, wrap=False, thick=0):
    V = [tuple(f(i/(nu if wrap else nu-1), j/(nv-1))) for j in range(nv) for i in range(nu)]
    F = [(j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i) for j in range(nv-1) for i in range(nu if wrap else nu-1)]
    me = bpy.data.meshes.new('surf'); me.from_pydata(V, [], F); o = put(me, m)
    if thick: q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = thick; q.offset = 0
    return o
def lathe(P, m, n=96, thick=0):
    def f(u, v): t = v*(len(P)-1); i = min(int(t), len(P)-2); r, z = Vector(P[i]).lerp(Vector(P[i+1]), t-i); return r*math.cos(2*pi*u), r*math.sin(2*pi*u), z
    return surface(f, n, len(P)*3-2, m, True, thick)
def curve(P, n=10, closed=False):
    "a smooth line through the points, n steps between each two"
    P = [Vector(p) for p in P]; N = len(P); g = (lambda i: P[i % N]) if closed else (lambda i: P[i] if 0 <= i < N else (P[0]*2-P[1] if i < 0 else P[-1]*2-P[-2])); Q = []
    for i in range(N if closed else N-1):
        a, b, c_, d = g(i-1), g(i), g(i+1), g(i+2)
        for j in range(n): t = j/n; Q.append(.5*(2*b+(c_-a)*t+(2*a-5*b+4*c_-d)*t*t+(3*b-a-3*c_+d)*t**3))
    return Q if closed else Q+[P[-1]]
def sweep(P, m, a, b, side=(1, 0, 0), closed=False, p=2.6, n=28, grow=None):
    """a bar along the points P: half width a towards `side` (a vector, or one per point), half thickness b, soft-cornered section, rounded ends.
    grow(t) scales it along the way"""
    P = [Vector(q) for q in P]; N = len(P); R = []; S_ = [Vector(s) for s in side] if hasattr(side[0], '__len__') else [Vector(side)]*N; e = 2/p
    def ring(c_, T, s, k): s = (s-T*s.dot(T)).normalized(); B = T.cross(s); R.append([tuple(c_+s*(a*k*math.copysign(abs(math.cos(w))**e, math.cos(w)))+B*(b*k*math.copysign(abs(math.sin(w))**e, math.sin(w)))) for w in [2*pi*i/n for i in range(n)]])
    for i in range(N):
        T = ((P[(i+1) % N]-P[i-1]) if closed else P[min(i+1, N-1)]-P[max(i-1, 0)]).normalized(); k = grow(i/(N-1)) if grow else 1.
        cap = () if closed else [(math.sin(rad(90*q/5)), math.cos(rad(90*q/5))) for q in range(5)] if i in (0, N-1) else ()
        if cap and i == 0: [ring(P[0]-T*(min(a, b)*k*s_), T, S_[0], k*(.55+.45*c_)) for s_, c_ in reversed(cap)]
        elif cap: [ring(P[i]+T*(min(a, b)*k*s_), T, S_[i], k*(.55+.45*c_)) for s_, c_ in cap]
        else: ring(P[i], T, S_[i], k)
    L = len(R); V = [v for r in R for v in r]; F = [(j*n+i, j*n+(i+1) % n, ((j+1) % L)*n+(i+1) % n, ((j+1) % L)*n+i) for j in range(L if closed else L-1) for i in range(n)]
    if not closed: F += [tuple(range(n-1, -1, -1)), tuple(range((L-1)*n, L*n))]
    me = bpy.data.meshes.new('sweep'); me.from_pydata(V, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return put(me, m)
def boxes(L, m, bev=.01, taper=1.):
    "many boxes in one object: (x, y, z, w, d, h) each; taper < 1 makes the tops smaller, like key caps"
    V, F = [], []
    for x, y, z, w, d, h in L:
        n = len(V); V += [(x+sx*w/2*k, y+sy*d/2*k, z+sz*h/2) for sz, k in ((-1, 1.), (1, taper)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [tuple(n+i for i in f) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    me = bpy.data.meshes.new('boxes'); me.from_pydata(V, [], F); return put(me, m, bev)
def loop(P, r, m): o = pipe(P, r, m); o.data.splines[0].use_cyclic_u = True; return o
def slab(w, d, h, r, z, m, y=0, bev=.04, x=0):
    "a plate with round corners, h thick, its top at z"
    P = [(sx*(w/2-r)+r*math.cos(a), sy*(d/2-r)+r*math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [rad(a0+90*i/12) for i in range(13)]]
    with At(x, y, z, tilt=90): return poly(P, 0, h, m, min(bev, h*.45))
FRAME, CLOTH, RUBBER = mt('1F2124', .42), '55585E', mt('17181A', .7)
def backrest(H, y0, slope, wrap, a, b):
    "a mesh panel stretched in a frame. H = the right half of its outline from top middle to bottom middle, as (x, z). Returns y at (x, z)"
    zb = H[-1][1]; at = lambda x, z: Vector((x, y0+(z-zb)*slope-wrap*x*x, z))
    O = curve([(x, 0, z) for x, z in H]+[(-x, 0, z) for x, z in H[-2:0:-1]], 10, True); n = len(O); zc = (H[0][1]+zb)/2; K = 14
    V, U, F = [], [], []
    for j in range(1, K+1):
        for q in O: x, z = q.x*j/K, zc+(q.z-zc)*j/K; V.append(at(x, z)); U.append((x*(1+wrap*wrap*x*x*.66), z))
    V.append(at(0, zc)); U.append((0, zc)); F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i)[::-1] for j in range(K-1) for i in range(n)]+[(len(V)-1, i, (i+1) % n) for i in range(n)]
    me = bpy.data.meshes.new('mesh'); me.from_pydata(V, [], F); uv = me.uv_layers.new()
    for l, q in zip(me.loops, uv.data): q.uv = U[l.vertex_index]
    put(me, weave(CLOTH)); E = [at(q.x, q.z) for q in O]; sweep(E, FRAME, a, b, [at(q.x*1.05, zc+(q.z-zc)*1.05)-at(q.x, q.z) for q in O], True, p=3.4); return lambda x, z: at(x, z).y
def caster(x, y, turn):
    "a twin wheel under a hood, standing on the floor"
    with At(x, y, 0, turn):
        cyl((0, 0, .225), .035, .12, STEEL, bev=.005)
        for s in (-1, 1): cyl((s*.052, .04, .108), .108, .062, RUBBER, rot=(0, 90, 0), bev=.022, n=56); cyl((s*.086, .04, .108), .05, .012, FRAME, rot=(0, 90, 0), bev=.004)
        sweep([(0, .04+.128*math.cos(rad(t)), .108+.128*math.sin(rad(t))) for t in range(25, 176, 10)], FRAME, .078, .016, p=3.2)
def chair():
    # ---- star base, wheels, gas lift
    lathe([(0, .47), (.10, .47), (.13, .45), (.17, .36), (.18, .29), (.15, .26), (0, .26)], FRAME)
    for i in range(5):
        a = rad(90+72*i); d = Vector((math.cos(a), math.sin(a), 0)); sweep(curve([d*r+Vector((0, 0, z)) for r, z in ((.08, .37), (.4, .365), (.75, .325), (1.04, .27))], 6), FRAME, .105, .062, d.cross(Vector((0, 0, 1))), p=3, grow=lambda t: 1.12-.42*t); caster(d.x*1.03, d.y*1.03, 72*i+(40, 155, -20, 95, 210)[i])
    cyl((0, 0, .45), .085, .06, FRAME, bev=.012); cyl((0, 0, .50), .055, .10, STEEL, bev=.004)
    with At(0, 0, -.15): _upper()                          # the seat and all above it: heights inside _upper() are .15 more than in the room
def _upper():
    # ---- mechanism, lever, tension knob
    slab(.62, .95, .12, .12, .79, FRAME, .12); cyl((0, -.30, .70), .09, .12, RUBBER, bev=.02)
    for s, y in ((1, -.12), (-1, .06)): sweep(curve([(s*.2, y, .72), (s*.62, y, .70), (s*.86, y-.02, .665)], 6), FRAME, .022, .022, (0, 1, 0), p=2); sweep([(s*.84, y-.02, .668), (s*1.04, y-.03, .64)], FRAME, .065, .02, (0, 1, 0), p=3)
    # ---- seat: a cloth sling in a frame; sides and back sweep up, the front rolls down
    e = 2/3.3; W_, D_ = 1.0, .748                         # y from -.60 to .90
    def zs(x, y): return 1.0+.10*abs(x)**2.4+.05*max(0, y)**2-.15*float(smooth((-y-.20)/.42))
    def out(t, k=1.): cc, ss = math.cos(t), math.sin(t); return k*W_*math.copysign(abs(cc)**e, cc)*(1-.05*(ss < 0)*abs(ss)), .148+k*D_*math.copysign(abs(ss)**e, ss)
    n, K = 112, 16; V, F = [], []
    for j in range(1, K+1):
        for i in range(n): x, y = out(2*pi*i/n, .97*j/K); V.append((x, y, zs(x, y)+.012*(1-(j/K)**6)))
    V.append((0, .148, zs(0, .148)+.012)); F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i)[::-1] for j in range(K-1) for i in range(n)]+[(len(V)-1, i, (i+1) % n) for i in range(n)]
    me = bpy.data.meshes.new('seat'); me.from_pydata(V, [], F); uv = me.uv_layers.new()
    for l, q in zip(me.loops, uv.data): q.uv = V[l.vertex_index][:2]
    put(me, weave('484B50', .036, solid=True))
    R = [out(2*pi*i/n, .965) for i in range(n)]; sweep([(x, y, zs(x, y)-.055) for x, y in R], FRAME, .055, .07, [(x, y, 0) for x, y in R], True, p=2.8)
    pan = lathe([(0, .80), (.5, .81), (.80, .865), (.93, .93)], FRAME, thick=.03); [setattr(v.co, 'y', v.co.y*.735+.148) for v in pan.data.vertices]
    for v in pan.data.vertices: v.co.z += (zs(v.co.x, v.co.y)-1.0)*min(1., math.hypot(v.co.x, v.co.y)/.8)
    # ---- back: headrest, upper back with wings, lower back
    lo = backrest([(0, 1.93), (.42, 1.95), (.76, 1.90), (.92, 1.68), (.88, 1.38), (.66, 1.20), (.32, 1.15), (0, 1.14)], .92, .12, .30, .056, .034)
    up = backrest([(0, 3.15), (.46, 3.175), (.84, 3.16), (1.02, 2.99), (.98, 2.72), (.80, 2.42), (.60, 2.20), (.32, 2.11), (0, 2.09)], 1.06, .27, .30, .060, .036)
    hd = backrest([(0, 4.16), (.36, 4.17), (.63, 4.12), (.75, 3.93), (.66, 3.73), (.36, 3.67), (0, 3.66)], 1.82, .07, .16, .056, .036)
    # ---- the spine runs BEHIND the mesh and forks out to the wings; a stem carries the headrest
    X = (1, 0, 0); sweep(curve([(0, .38, .735), (0, .80, .77), (0, 1.07, .98), (0, lo(0, 1.4)+.17, 1.4), (0, lo(0, 1.9)+.17, 1.9), (0, up(0, 2.2)+.13, 2.22)], 8), FRAME, .15, .055, X, p=3.4)
    for z in (1.16, 1.92): box((0, lo(0, z)+.09, z), (.24, .16, .10), FRAME, .03)
    for s in (-1, 1): sweep(curve([(s*x, up(x, z)+o, z) for x, z, o in ((0, 2.16, .13), (.32, 2.30, .14), (.62, 2.50, .10), (.885, 2.60, .02))], 8), FRAME, .085, .045, (0, 0, 1), p=3, grow=lambda t: 1.15-.4*t)
    box((0, up(0, 2.11)+.06, 2.12), (.26, .14, .13), FRAME, .035)
    sweep(curve([(0, up(0, 3.14)+.05, 3.12), (0, up(0, 3.16)+.17, 3.30), (0, 1.80, 3.56), (0, 1.94, 3.76), (0, 1.955, 3.95)], 8), FRAME, .10, .04, X, p=3.2); box((0, 1.90, 3.84), (.22, .12, .12), FRAME, .035)
    # ---- armrests: flat pads on thick uprights that grow out of the seat frame
    for s in (-1, 1):
        sweep(curve([(s*.30, .16, .745), (s*.80, .16, .75), (s*1.10, .15, .80), (s*1.215, .12, 1.0), (s*1.235, .08, 1.25), (s*1.24, .05, 1.42)], 8), FRAME, .19, .07, (0, 1, 0), p=3.6, grow=lambda t: .85+.15*math.sin(pi*t)); sweep([(s*1.244, .075, 1.12), (s*1.244, .05, 1.41)], RUBBER, .15, .085, (0, 1, 0), p=4)
        with At(s*1.27, -.02, 0, s*2): slab(.33, .97, .05, .12, 1.475, FRAME, bev=.02); slab(.36, 1.0, .10, .15, 1.565, mt('2A2C30', .75), bev=.045)
def bar(a, b, w, t, m, side): return sweep([Vector(a).lerp(Vector(b), i/3) for i in range(4)], m, w/2, t/2, side, p=7, n=40)
def desk(w=6.6, d=2.35, y=-1.97, drawers=1):
    "drawers: -1 or 1 = which end they stand at, 0 = none"
    slab(w, d, .15, .32, TOP, wood(), y, .035); STEEL_ = mt('1C1E20', .5)
    for s in (-1, 1):
        if s == drawers: continue
        x = s*(w/2-.55); xt, xb = x+s*.18, x-s*.05                                   # a V of flat steel bar, like the photo
        for q in (-1, 1): bar((xt, y+q*(d/2-.34), 1.52), (xb, y+q*.13, .10), .22, .10, STEEL_, (0, 1, 0))
        box((xb, y, .05), (.24, .95, .10), STEEL_, .02); box((xt, y, 1.535), (.24, d-.36, .07), STEEL_, .015)
    ends = (-(w/2-.6), w/2-.6) if not drawers else sorted((-drawers*(w/2-.40), drawers*(w/2-1.6))); box((sum(ends)/2, y-d/2+.42, 1.49), (ends[1]-ends[0], .08, .16), STEEL_, .015)      # rail under the top, at the back
    if drawers:
        x = drawers*(w/2-.95); f = y+d/2-.16; C1, C2 = mt('E3DDCD', .5), mt('F4EEE0', .45); box((x, y-.02, .82), (1.45, d-.40, 1.50), C1, .03); box((x, f-.05, .82), (1.33, .04, 1.40), mt('5B564C', .8), .005)
        for sx in (-1, 1):
            for q in (-1, 1): cyl((x+sx*.58, y+q*(d/2-.42), .04), .07, .08, STEEL_, bev=.01)
        for z in (.36, .82, 1.28):
            box((x, f, z), (1.36, .09, .435), C2, .022); bar((x-.27, f+.115, z+.07), (x+.27, f+.115, z+.07), .045, .03, STEEL_, (0, 0, 1)); [rod((x+q*.22, f+.03, z+.07), (x+q*.22, f+.11, z+.07), .016, STEEL_) for q in (-1, 1)]
def lamp(on=14):
    "the dome lamp: low domed foot with a metal button, a straight leaning stem that bends only under the shade, which hangs over towards +X"
    lathe([(0, .165)]+[(.45*math.sin(rad(a)), .045+.12*math.cos(rad(a))) for a in range(10, 86, 5)]+[(.468, .05), (.47, .035), (.47, .012), (.455, 0), (0, 0)], SHADE)
    cyl((.16, -.10, .155), .058, .03, STEEL, bev=.008); ball((.16, -.10, .165), .045, STEEL, (1, 1, .5)); cyl((-.04, 0, .175), .065, .05, SHADE, bev=.015)
    A, B = Vector((-.04, 0, .15)), Vector((-.30, 0, 1.78)); sweep([A.lerp(B, i/8) for i in range(8)]+curve([B, (-.325, 0, 1.96), (-.30, 0, 2.09), (-.21, 0, 2.15)], 8), SHADE, .038, .038, (0, 1, 0), p=2)
    with At(.32, 0, 2.18, roll=-34):
        P = [(.60*math.cos(rad(a)), .46*math.sin(rad(a))) for a in range(0, 87, 4)]; lathe(P, SHADE, thick=.022); lathe([(r*.972, z*.965-.002) for r, z in P]+[(0, .443)], mt('F4F1EA', .55, emit=.35)); lathe([(.612, -.012), (.612, .012), (.585, .012), (.585, -.012), (.612, -.012)], SHADE)
        lathe([(.17, .425), (.155, .45), (.135, .62), (.125, .645), (.10, .655), (0, .655)], SHADE); cyl((0, 0, .36), .07, .16, mt('D8D5CC', .5)); ball((0, 0, .20), .13, mt('FFE9C4', emit=min(on, 7)))
# ---- screens: painted in code, so nothing has to be loaded
def screen(kind):
    k = ('screen', kind)
    if k in MATS: return MATS[k]
    import numpy as np
    H, W_ = 700, 1320 if kind == 'editor' else 1213; Y, X = np.mgrid[0:H, 0:W_].astype('f4'); X /= H; Y /= H; h_ = lambda c_: np.array([int(c_[i:i+2], 16)/255 for i in (0, 2, 4)], 'f4')
    if kind == 'editor':
        A = np.ones((H, W_, 3), 'f4')*h_('1E2A2B'); r = random.Random(12)
        def rect(x, y, w, h, c_): A[int(y):int(y+h), int(x):int(x+w)] = h_(c_)
        rect(0, 0, W_, 44, '172122'); rect(0, 44, 58, H, '172122'); rect(58, 44, 232, H, '1A2526'); rect(0, H-26, W_, 26, '3F7F6E'); rect(290, 44, W_, 40, '1A2526'); rect(290, 44, 190, 40, '1E2A2B'); rect(312, 59, 130, 9, 'C9D6CF'); rect(512, 59, 110, 9, '6E807B')
        for i in range(4): rect(18, 76+i*52, 22, 22, '6E807B' if i else 'C9D6CF')
        for i, (q, w) in enumerate(((0, 110), (1, 90), (2, 120), (2, 84), (2, 104), (1, 76), (2, 96), (2, 130), (1, 100), (0, 72), (0, 118))): rect(78+q*20, 74+i*31, w, 9, '9FB2AB' if i != 3 else 'E8C98A')
        P = ('7FC9A8', 'DCE8DE', 'E8C98A', '8DB7D8', 'DCE8DE'); ind = 0
        for i in range(17):
            y = 106+i*33; rect(312, y, 14, 9, '4E605C'); x = 356+ind*34
            if i not in (4, 11):
                for j in range(r.randint(2, 5)): w = r.choice((38, 56, 74, 96, 130)); rect(x, y, w, 11, '6E807B' if i in (0, 5) else r.choice(P)); x += w+14
            ind = max(0, min(4, ind+r.choice((-1, 0, 1, 1)))) if i < 13 else max(0, ind-1)
        rect(1180, 100, 90, 330, '1A2526'); [rect(1192, 112+i*13, r.randint(14, 62), 4, '5F726D') for i in range(24)]
    else:                                                 # soft folded ribbons, like the desktop in his photo
        A = h_('17413C')*(1-Y[..., None])+h_('2E6E62')*Y[..., None]
        for x0, y0, r0, c1, c2 in ((-.15, 1.35, 1.12, '2F7768', '5FA48F'), (-.05, 1.45, .98, '1F5A4F', '7DBBA4'), (1.95, -.35, 1.18, '24655A', '6DB09A'), (2.05, -.2, 1.12, '1B4F47', '8CC7AF'), (.62, 1.62, .95, '2B6F61', '97CDB6')):
            R = np.hypot(X-x0, Y-y0); q = np.clip((r0-R)*330, 0, 1)[..., None]; s = np.clip((r0-R)/.30, 0, 1)[..., None]; A = A*(1-q)+(h_(c2)*(1-s)**2+h_(c1)*(1-(1-s)**2))*q
        for i in range(4): x0 = int((.24+i*.325)*H); A[575:655, x0:x0+205] = A[575:655, x0:x0+205]*.45+h_('0F2422')*.55; A[595:603, x0+16:x0+90] = h_('DCE8DE'); A[620:626, x0+16:x0+150] = h_('8FB0A5')
    A = np.concatenate([A[::-1], np.ones((H, W_, 1), 'f4')], 2); I = bpy.data.images.new(kind, W_, H); I.pixels.foreach_set(A.astype('f4').ravel()); I.update()
    m, nt, b, M_ = _nodes(kind, '000000', .5); b.inputs['Specular IOR Level'].default_value = .12; t = nt.nodes.new('ShaderNodeTexImage'); t.image = I; t.extension = 'EXTEND'; nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; MATS[k] = m; return m
FACE = (90, 0, 180)                                       # a picture or word that looks towards +Y
def matt_black():
    if 'mattblack' not in MATS: m, nt, b, M_ = _nodes('mattblack', '08090A', 1.); b.inputs['Specular IOR Level'].default_value = .03; MATS['mattblack'] = m
    return MATS['mattblack']
def laptop(lid=112, screen_='CFEFE0'):
    AL, KEY = mt('C9CDCB', .34, .75), mt('24262A', .6); slab(1.7, 1.2, .075, .09, .088, AL, bev=.02); slab(1.46, .58, .006, .03, .091, mt('A9AEAD', .5, .6), -.17, .002)
    u = 1.42/15; boxes([(.71-u*(i+.5), -.40+.108*j, .097, u*.86, .092, .014) for j in range(5) for i in range(15) if j < 4 or not 4 <= i <= 9]+[(.71-u*7, -.40+.432, .097, u*5.86, .092, .014)], KEY, .004)
    slab(.56, .36, .004, .03, .0905, mt('B7BCBA', .3, .7), .36, .001); cyl((0, -.565, .085), .032, 1.3, KEY, rot=(0, 90, 0), bev=.006)
    with At(0, -.57, .085, tilt=lid-90):
        with At(0, -.03, 0, tilt=90): slab(1.7, 1.06, .045, .08, .0, AL, .54, .015)
        with At(0, .0165, 0): pic((0, 0, .545), 1.64, .98, matt_black(), FACE); pic((0, .002, .545), 1.60, .94, screen('desktop'), FACE); word('21:39', (0, .004, .80), .17, mt('F3F6F1', .5, emit=1.2), .0005, rot=FACE)
        word('&', (0, -.034, .56), .82, mt('1F5A3C', .45), .005)
def monitor(w=3.3, h=1.75):
    slab(.92, .62, .045, .2, .045, FRAME, bev=.015); sweep([(0, -.14, .03), (0, -.17, .6), (0, -.17, 1.35)], FRAME, .12, .045, p=3.4); box((0, -.10, 1.3), (.42, .16, .42), FRAME, .04)
    box((0, -.02, .75+h/2), (w, .085, h), FRAME, .035); box((0, -.075, .75+h/2), (w*.7, .08, h*.62), FRAME, .035)
    pic((0, .0235, .775+h/2), w-.07, h-.12, screen('editor'), FACE); box((0, .024, .787), (.16, .006, .012), STEEL, .002)
def keyboard():
    "a small 60% board, five rows, for someone who sits at +Y"
    slab(1.55, .56, .07, .05, .07, FRAME, bev=.02); u = 1.47/15; A, B, C_ = [], [], []
    for j, r in enumerate(([1]*13+[2], [1.5]+[1]*12+[1.5], [1.75]+[1]*11+[2.25], [2.25]+[1]*10+[2.75], [1.25]*3+[6.25]+[1.25]*4)):
        x = .735
        for i, k in enumerate(r): (C_ if (j, i) in ((0, 0), (2, 13), (2, 12)) else B if k > 1 and k < 6 else A).append((x-u*k/2, -.21+.105*j, .093-.002*j, u*k-.011, .094, .062)); x -= u*k
    for L, q in ((A, 'ECE7DA'), (B, 'B9BDB4'), (C_, '7FA98A')): boxes(L, mt(q, .6), .010, .84)
def mouse():
    "one low shell, pinched where the thumb goes (his left, +x), the wheel sunk in a slot"
    H, L_, P_ = .115, .245, 2.5; rise = lambda y: .72+.42*float(smooth((y+.24)/.30)); top = lambda y: .028+H*max(0, 1-(abs(y)/L_)**P_)**(1/P_)*rise(y)
    o = soft((0, 0, .028), (.31, 2*L_, 2*H), RUBBER, P_)
    for v in o.data.vertices:
        q = v.co; k = math.exp(-((q.y+.01)/.12)**2); q.z = q.z*rise(q.y) if q.z > 0 else max(q.z*.5, -.028)
        if q.x > 0: q.x *= 1-.30*k*float(smooth(q.z/.05))+.05*k*(q.z <= 0)
        else: q.x *= 1-.10*k*float(smooth(q.z/.05))
    line = lambda a, b: [(0, a+(b-a)*i/10, top(a+(b-a)*i/10)) for i in range(11)]; INKY = mt('08090A', .9)
    sweep(line(-.232, -.185), INKY, .003, .002, p=2, n=8); sweep(line(-.105, -.03), INKY, .003, .002, p=2, n=8); sweep(line(-.18, -.11), INKY, .024, .003, p=2.4)
    cyl((0, -.145, top(-.145)-.022), .034, .026, mt('55585C', .5, .6), rot=(0, 90, 0), bev=.008)
def mat(w=3.3, d=1.15):
    slab(w, d, .022, .10, .022, mt('24272A', .92, bump=30), bev=.008); P = [(sx*(w/2-.11)+.09*math.cos(rad(a)), sy*(d/2-.11)+.09*math.sin(rad(a)), .020) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in range(a0, a0+91, 15)]
    P = [Vector(P[i]).lerp(Vector(P[(i+1) % len(P)]), k/4) for i in range(len(P)) for k in range(4)]; sweep(P, mt('3A3E42', .9), .014, .007, (0, 0, 1), True, p=2, n=10)
def headphones():
    slab(.52, .52, .045, .08, .045, FRAME, bev=.015); sweep([(0, 0, .03), (0, 0, .6), (0, 0, 1.09)], FRAME, .05, .028, p=3.4); sweep([(-.10, 0, 1.095), (.10, 0, 1.095)], FRAME, .08, .025, (0, 1, 0), p=3)
    band = [(.345*math.cos(rad(a)), 0, .82+.34*math.sin(rad(a))) for a in range(-6, 187, 6)]; sweep(band, FRAME, .065, .022, (0, 1, 0), p=3); sweep([(x*.93, y, .82+(z-.82)*.93) for x, y, z in band[7:-7]], mt('3A3D42', .8), .06, .022, (0, 1, 0), p=2.6)
    for s in (-1, 1):
        sweep([(s*.345, 0, .80), (s*.352, 0, .68), (s*.35, 0, .56)], STEEL, .03, .012, (0, 1, 0), p=3)
        with At(s*.27, 0, .53, roll=s*90): o1 = lathe([(0, .10), (.12, .098), (.165, .08), (.18, .04), (.175, 0), (0, 0)], FRAME); o2 = lathe([(.10, .0), (.10, -.06), (.125, -.085), (.155, -.08), (.178, -.05), (.176, .0)], mt('3A3D42', .8)); o3 = cyl((0, 0, -.01), .11, .02, RUBBER, bev=.002)
        for o in (o1, o2, o3): o.matrix_world = o.matrix_world@Matrix.Diagonal((1.22, 1, 1, 1))
def plant():
    cyl((0, 0, .17), .2, .34, mt('E9E4D4', .5), r2=.25, bev=.03); r = random.Random(3)
    for i in range(26): a = i*2.4; k = .25+.35*r.random(); pipe([(0, 0, .3), (k*.5*math.cos(a), k*.5*math.sin(a), .62+.2*r.random()), (k*math.cos(a), k*math.sin(a), .62+.3*r.random())], .022, mt(('4F8F4A', '5FA356', '3E6B3A')[i % 3], .6))
def mug():
    m = mt('F2F0EA', .3, coat=.5); lathe([(0, 0), (.17, 0), (.19, .012), (.215, .05), (.228, .14), (.232, .30), (.232, .465), (.226, .478), (.214, .478), (.207, .465), (.205, .30), (.205, .10), (.17, .06), (0, .06)], m)
    sweep(curve([(.215, 0, .385), (.32, 0, .40), (.41, 0, .33), (.40, 0, .19), (.32, 0, .11), (.215, 0, .12)], 8), m, .048, .026, (0, 1, 0), p=2.4); cyl((0, 0, .41), .206, .01, mt('3A2114', .15), bev=.001, n=96)

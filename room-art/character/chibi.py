"""Rafeeq chibi v3. A procedural character: every part is stored in its own simple space and
bent onto the posed body for each frame, so sleeves and trousers curve instead of pinching.
Front is -Y, up is +Z, the character's LEFT is +X."""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
pi = math.pi
rad = math.radians
unit = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-9)
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mixc(a, b, t): t = max(0, min(1, t)); return tuple(x+(y-x)*t for x, y in zip(a, b))
def rx(d): a = rad(d); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(d): a = rad(d); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(d): a = rad(d); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def eul(p, r, y): return rz(y)@ry(r)@rx(p)     # pitch + = forward, roll + = to his left, yaw + = turn to his left
def sup(a, x, y, p=2.4):
    "point on a rounded-rectangle outline; angle 0 = front, +90deg = his left"
    c, s = math.sin(a), -math.cos(a); r = (abs(c/x)**p+abs(s/y)**p)**(-1/p); return r*c, r*s
def lerpk(K, z): return [float(np.interp(z, [q[0] for q in K], [q[i] for q in K])) for i in range(1, len(K[0]))]
def cat(P, n):
    "smooth curve through points"
    P = [np.array(p, float) for p in P]; P = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out = []
    for k in range(n):
        t = k/(n-1)*(len(P)-3); i = min(int(t), len(P)-4); t -= i; a, b, c, d = P[i:i+4]
        out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out)
def smooth(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)

# ------------------------------------------------------------------ meshes: every helper returns (V, F, UV)
def grid(nu, nv, f, closed=True, caps=True):
    "f(u,v)->xyz. closed wraps in u. caps closes both ends"
    V = []; UV = []
    for j in range(nv):
        for i in range(nu):
            u = i/nu if closed else i/(nu-1); v = j/(nv-1); V.append(tuple(f(u, v))); UV.append((u, v))
    F = [(j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i) for j in range(nv-1) for i in range(nu if closed else nu-1)]
    if closed and caps: F += [tuple(range(nu))[::-1], tuple((nv-1)*nu+i for i in range(nu))]
    return np.array(V, float), F, np.array(UV)
def tube(P, w, th, normal, n=30, nu=14, prof=None, caps=True):
    "tube along points P. w = half width, th = half thickness along `normal` (callable on a point, or a vector)"
    L = cat(P, n); T = np.gradient(L, axis=0); nf = normal if callable(normal) else (lambda p: np.array(normal, float))
    def f(u, v):
        i = round(v*(n-1)); t = unit(T[i]); N = nf(L[i]); N = unit(N-t*np.dot(N, t)); B = np.cross(t, N); a = 2*pi*u; k = prof(v) if prof else 1
        return L[i]+B*w*k*math.cos(a)+N*th*k*math.sin(a)
    return grid(nu, n, f, True, caps)
def ell(c, r, rot=None, nu=28, nv=18):
    M = np.eye(3) if rot is None else np.array(rot); c = np.array(c, float)
    def f(u, v):
        a = u*2*pi; b = -pi/2+.03+(pi-.06)*v
        return c+M@np.array([r[0]*math.cos(a)*math.cos(b), r[1]*math.sin(a)*math.cos(b), r[2]*math.sin(b)])
    return grid(nu, nv, f)
def join(*parts):
    V = []; F = []; U = []; k = 0
    for v, f, u in parts: V.append(v); U.append(u); F += [tuple(i+k for i in q) for q in f]; k += len(v)
    return np.concatenate(V), F, np.concatenate(U)
def mapv(m, fn): return np.array([fn(p) for p in m[0]]), m[1], m[2]
def blob(parts, voxel=.022, it=10):
    "melt overlapping closed shapes into one soft form (hands, puffs)"
    V, F, _ = join(*parts); me = bpy.data.meshes.new('b'); me.from_pydata([tuple(v) for v in V], [], F)
    o = bpy.data.objects.new('b', me); bpy.context.scene.collection.objects.link(o)
    q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = voxel; q = o.modifiers.new('s', 'SMOOTH'); q.iterations = it; q.factor = .5
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh()
    V = np.array([v.co[:] for v in m.vertices]); F = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear()
    bpy.data.objects.remove(o); return V, F, V[:, :2].copy()

# ------------------------------------------------------------------ head shape: a rounded square, not a ball
HC = np.array([0, 0, 4.43]); HR = np.array([1.43, 1.25, 1.36]); HP = 4.3; HQ = 2.8
def head_r(d):
    d = np.asarray(d, float); wide = 1+.025*math.exp(-((d[2]+.38)/.34)**2)       # cheeks a little wider than the crown
    a = np.abs(d)/(HR*np.array([wide, 1, 1])); lo, hi = .5, 3.
    for _ in range(26):
        r = (lo+hi)/2
        if (r*a[0])**HP+(r*a[1])**HQ+(r*a[2])**HP > 1: hi = r
        else: lo = r
    return r
def H(az, el, off=0):
    "point on the head. az 0 = face, + = his left; el = up"
    a, e = rad(az), rad(el); d = np.array([math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)]); return HC+d*(head_r(d)+off)
hn = lambda p: (p-HC)/HR**2

LA = 1.36      # shoulder to wrist
LL = .80       # hip to ankle
SHO = np.array([.40, 0., 2.60]); HIP = np.array([.39, 0., 1.20]); ANK = np.array([0, .02, .40])
FACE_DEFAULT = dict(eyes='dash', eye_open=1., look=(0, 0), brow=(0, 0, 0), mouth='omega', mouth_open=1., blush=.25, puff=0., mouth_dy=0., extras=())
POCK = .74       # how much a cuff narrows inside a pocket
ARM = dict(w=(1.24, -.14, 1.46), sp='chest', pole=(.5, .5, .1), hand='relax', rot=(0, 0, 0), shrug=0., clear=1.)
FOOT = dict(p=(.46, 0., 0.), pitch=0., yaw=9., roll=0.)
REST = dict(body=(0, 0, 0), pelvis=(0, 0, 0), chest=(0, 0, 0), squash=1., breath=0., head=(0, 0, 0), headsq=1., armL=ARM, armR=ARM, footL=FOOT, footR=FOOT, turn=0., root=(0, 0, 0), face=FACE_DEFAULT)

class Char:
    def __init__(s, outfit=None):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.S = bpy.context.scene; s.parts = []; s.mats = {}; s.facebits = []; s.lag = {}; s.seam = .03; s.melt = (.22, .52, .30, .42); s.tick = 0.      # melt: how far down the sleeve it flows into the body
        s.leg_r = .40; s.sleeve_r = .33; s.TORSO = [(1.1, .80, .60), (1.6, .86, .64), (2.1, .84, .62), (2.5, .72, .54), (2.9, .45, .42)]
        s.face_state = None; s._materials(); s._head(); s._hands(); s.outfit = outfit
        if outfit: outfit(s)
        s._stage(); s.pose({})
    # ---------- materials
    def mat(s, name, col, rough=.6, sss=0, vc=False, emit=0, coat=0, sheen=0, bump=None, spec=.35, metal=0):
        """bump: None | 'cotton' | 'knit' | 'rib' | 'denim' | 'leather' | 'strand' (uses the UVs of the helper that made the mesh)"""
        if name in s.mats: return s.mats[name]
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; K = nt.links.new
        b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); I = b.inputs
        I['Base Color'].default_value = lin(col); I['Roughness'].default_value = rough; I['Subsurface Weight'].default_value = sss; I['Subsurface Scale'].default_value = .12
        I['Subsurface Radius'].default_value = (1, .45, .3); I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .15; I['Specular IOR Level'].default_value = spec; I['Metallic'].default_value = metal
        I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = .5
        if emit: I['Emission Color'].default_value = lin(col); I['Emission Strength'].default_value = emit
        if vc: a = N('ShaderNodeVertexColor'); a.layer_name = 'Col'; K(a.outputs[0], I['Base Color'])
        if bump:
            uv = N('ShaderNodeUVMap'); mp = N('ShaderNodeMapping'); K(uv.outputs[0], mp.inputs[0]); bp = N('ShaderNodeBump')
            sc, st, dist = dict(cotton=((90, 60, 1), .25, .012), knit=((46, 34, 1), .5, .02), rib=((1, 1, 1), .8, .03), denim=((120, 90, 1), .4, .012), leather=((26, 20, 1), .25, .012), strand=((7, 1.2, 1), .55, .05))[bump]
            mp.inputs['Scale'].default_value = sc; bp.inputs['Strength'].default_value = st; bp.inputs['Distance'].default_value = dist
            if bump == 'rib': t = N('ShaderNodeTexWave'); t.inputs['Scale'].default_value = 13
            elif bump == 'knit': t = N('ShaderNodeTexVoronoi'); t.inputs['Scale'].default_value = 1
            else: t = N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1; t.inputs['Detail'].default_value = 2
            K(mp.outputs[0], t.inputs[0]); K(t.outputs[0], bp.inputs['Height']); K(bp.outputs[0], I['Normal'])
        m.diffuse_color = lin(col); s.mats[name] = m; return m
    def _materials(s):
        s.SKIN = s.mat('Skin', 'BF8660', .5, .12, vc=True, spec=.4); s.HAIR = s.mat('Hair', '1C191A', .42, bump='strand', spec=.5, sheen=.1)
        s.FRAME = s.mat('Glasses', '121014', .2, coat=.6); s.LINE = s.mat('Face lines', '1A0E0C', .5); s.MOUTH = s.mat('Mouth', '4A1A16', .6)
        s.TEETH = s.mat('Teeth', 'FBF8F2', .35); s.TONGUE = s.mat('Tongue', 'D8606A', .4); s.EYE = s.mat('Eye brown', '3A1D11', .3, coat=.5); s.WHITE = s.mat('White', 'FFFFFF', .3, emit=.5)
        s.BLUSH = s.mat('Blush', 'C9604A', .7); s.VEIN = s.mat('Vein', 'E03A32', .4); s.TEAR = s.mat('Tear', '9FD8F5', .1, coat=1); s.POPIN = s.mat('Mouth red', '8C2B36', .6); s.POPDEEP = s.mat('Mouth deep', '5E1722', .7); s.STEAM = s.mat('Steam', 'FFFFFF', .9, sss=.3, emit=.15)
        s.skin = lin('BF8660'); s.blush = lin('A85C40')
    # ---------- adding parts
    def add(s, name, mesh, mat, space='torso', sub=1, solid=0, col=None, sway=0., remesh=0, clear=0., segs=None, bevel=0, flat=False):
        """mesh = (V,F,UV) in the coordinates of `space`:
        torso         rest-pose world coordinates (z 1.1 hips .. 2.95 neck)
        head          rest-pose world coordinates
        arm.L/arm.R   (out, front, s): straight arm, s = 0 shoulder .. LA wrist. Same numbers for both sides
        hand.L/R      (out, front, s): s = 0 at the wrist
        leg.L/leg.R   (out, front, s): s = 0 hip .. LL ankle
        foot.L/foot.R (out, y, z): z = 0 ground, toes toward -y
        sway: how much it trails behind movement (hems, cords). solid: cloth thickness, grows both ways.
        clear: for outer garments; keeps this many units of air over the legs. segs: [(count, space),...] for one mesh over several spaces."""
        V, F, UV = mesh; me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        uvl = me.uv_layers.new(name='UVMap'); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); uvl.data.foreach_set('uv', UV[idx].astype(np.float32).ravel())
        for q in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(q)
        me.shade_smooth() if not flat else me.shade_flat()
        if col or mat is s.SKIN:
            a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
            for i, v in enumerate(V): a.data[i].color = col(v) if col else s.skin
        o = bpy.data.objects.new(name, me); s.S.collection.objects.link(o)
        if remesh:
            q = o.modifiers.new('Merge', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = remesh; q.use_smooth_shade = True; q = o.modifiers.new('Relax', 'SMOOTH'); q.iterations = 8
        if solid: q = o.modifiers.new('Thickness', 'SOLIDIFY'); q.thickness = solid; q.offset = 0; q.use_even_offset = False
        if bevel: q = o.modifiers.new('Bevel', 'BEVEL'); q.width = bevel; q.segments = 3
        if sub and not remesh: q = o.modifiers.new('Smooth', 'SUBSURF'); q.levels = q.render_levels = sub
        sg = []; k = 0
        for n, sp in (segs or [(len(V), space)]): sg.append((slice(k, k+n), sp)); k += n
        if not segs and space.endswith('.R'): me.flip_normals()
        s.parts.append(dict(o=o, V=np.array(V, float), segs=sg, sway=sway, clear=clear, name=name, space=space, solid=solid)); return o
    def both(s, name, mesh, mat, space, **k):
        "the same part on both sides; space without the side, e.g. 'arm'"
        for n in 'LR': s.add(f'{name}.{n}', mesh, mat, f'{space}.{n}', **k)
    # ---------- head
    def _head(s):
        s.headmesh = grid(96, 72, lambda u, v: H(u*360, -89.5+179*v)); V, F, U = s.headmesh; s.headV = V.copy()
        def fc(v):
            t = sum(math.exp(-((v[0]-x)**2/.07+(v[2]-3.72)**2/.035)) for x in (-.86, .86))*(v[1] < 0); return mixc(s.skin, lin('D06A58'), t*.32)
        s.head = s.add('Head', s.headmesh, s.SKIN, 'head', col=fc)
        s.bvh = BVHTree.FromPolygons([Vector(v) for v in V], F)
        pk = lin('8E4F38')
        for sd, n in ((-1, 'R'), (1, 'L')):
            ex = H(90*sd, -28)[0]; c = np.array([ex-.02*sd, .10, 3.82]); q = rz(sd*26)
            def ear(u, v):
                a = u*2*pi; i = round(v*8); rr = [.02, .12, .2, .255, .31, .345, .33, .25, .02][i]; y = [-.02, -.03, -.06, -.12, -.13, -.06, .04, .1, .12][i]
                return c+q@np.array([rr*math.cos(a)*.95, y, rr*1.12*math.sin(a)])
            def ec(v): l = q.T@(v-c); return mixc(pk, s.skin, (math.hypot(l[0], l[2])-.1)/.18) if l[1] < 0 else s.skin
            s.add('Ear.'+n, grid(28, 9, ear), s.SKIN, 'head', sub=2, col=ec)
        # glasses, square like before
        gz = 4.06
        for sd, n in ((-1, 'R'), (1, 'L')):
            c = np.array([.60*sd, -1.395, gz]); q = rz(sd*8)
            def rim(u, v):
                a = 2*pi*u; b = 2*pi*v; ca, sa = math.cos(a), math.sin(a); r = (abs(ca/.46)**4.5+abs(sa/.355)**4.5)**(-1/4.5)
                p = np.array([r*ca, 0, r*sa*(1 if sa > 0 else .97)]); w = .050 if p[2] > .2 else .038; return c+q@(p+unit(p)*w*math.cos(b)+np.array([0, 1, 0])*.042*math.sin(b))
            N1, N2 = 80, 10; Vv = np.array([rim(i/N1, j/N2) for i in range(N1) for j in range(N2)])
            Ff = [(i*N2+j, i*N2+(j+1) % N2, ((i+1) % N1)*N2+(j+1) % N2, ((i+1) % N1)*N2+j) for i in range(N1) for j in range(N2)]
            s.add('Glasses rim.'+n, (Vv, Ff, Vv[:, :2]), s.FRAME, 'head')
            e = c+q@np.array([.47*sd, .02, .17]); sx = abs(H(90*sd, -12)[0])+.03
            s.add('Glasses arm.'+n, tube([e, e+[.15*sd, .10, 0], ((sx-.02)*sd, -.72, gz+.13), (sx*sd, -.3, gz+.09), ((sx-.03)*sd, .10, gz-.02)], .036, .036, lambda p: np.array([p[0], 0, .01]), n=34), s.FRAME, 'head')
        s.add('Glasses bridge', tube([(-.17, -1.445, gz+.09), (-.07, -1.475, gz+.14), (.07, -1.475, gz+.14), (.17, -1.445, gz+.09)], .036, .036, (0, -1, 0)), s.FRAME, 'head')
        s._hair()
    def _hair(s):
        low = lambda az, el: el-21*math.exp(-(((az+162) % 360-180)/50)**2)*float(smooth((el-15)/20)*smooth((82-el)/20))
        rnd = random.Random(7); s.hairn = 0
        def curl(pts, W=.25, amp=.08, fr=1.7, th=.62):
            s.hairn += 1; ph = rnd.uniform(0, 6.28); base = cat([H(p[0], low(p[0], p[1]), p[2]) for p in pts], 44); T = np.gradient(base, axis=0); L = []
            for i, p in enumerate(base):
                v = i/43; N = unit(hn(p)); B = unit(np.cross(unit(T[i]), N)); g = (1-.45*getattr(Char, 'SHARP', 0.))*amp*min(1, v*2.2)*(.7+.6*v)
                L.append(p+B*g*math.sin(ph+fr*6.283*v)+N*g*.6*math.cos(ph+fr*6.283*v))
            P = np.array(L); TT = np.gradient(P, axis=0)
            sh = getattr(Char, 'SHARP', 0.)                    # 0 = soft round curls, 1 = pointed locks with a ridge along the top
            def f(u, v):
                i = round(v*43); t = unit(TT[i]); N = unit(hn(P[i])); N = unit(N-t*np.dot(N, t)); B = np.cross(t, N); a = 2*pi*u; K = [0, .03, .08, .16, .36, .65, .85, .95, 1]
                w = float(np.interp(v, K, [.03, .28, .55, .8, 1, .95, .68, .38, .06]))*(1-sh)+float(np.interp(v, K, [.03, .35, .62, .86, 1.04, .80, .40, .145, .004]))*sh; w *= W; ca, sa = math.cos(a), math.sin(a)
                if sh: e = 2/(2-.90*sh); q = (abs(ca)**(2/e)+abs(sa)**(2/e))**(-e/2); ca, sa = ca*q, sa*q*(1.30 if sa > 0 else .75)
                return P[i]+B*w*ca+N*th*w*sa+N*sh*.07*float(smooth((v-.72)/.28))
            o = s.add(f'Hair curl {s.hairn:02d}', grid(16, 44, f), s.HAIR, 'head', sway=1.)
            if sh:                                             # keep the ridge crisp through the smoothing
                me = o.data if hasattr(o, 'data') else o['o'].data; cr = me.attributes.new('crease_edge', 'FLOAT', 'EDGE')
                for i_, e_ in enumerate(me.edges):
                    a_, b_ = e_.vertices
                    if a_ % 16 == b_ % 16 == 4 and max(a_, b_) < 16*45: cr.data[i_].value = .9*sh
        def capf(az): a = ((az+180) % 360-180)-8; return low(az, float(np.interp(abs(a), [0, 20, 45, 70, 92, 120, 180], [43, 37, 20, 0, -8, -46, -54])))
        V, F, U = grid(72, 30, lambda u, v: H(u*360+180, capf(u*360+180)+(89.5-capf(u*360+180))*v, .03+.1*min(1, v*4)+.30*float(smooth((capf(u*360+180)+(89.5-capf(u*360+180))*v-46)/20))), caps=False); F.append(tuple(29*72+i for i in range(72)))
        s.add('Hair cap', (V, F, U), s.HAIR, 'head', solid=.08)
        for pts, w in [([(12, 54, .08), (0, 46, .32), (-14, 35, .36), (-29, 25, .32), (-41, 17, .28), (-50, 13, .32)], .25), ([(12, 60, .1), (-8, 53, .4), (-30, 38, .46), (-50, 23, .42), (-62, 9, .4), (-68, -2, .46)], .29),
                       ([(10, 70, .12), (-20, 62, .46), (-52, 45, .52), (-74, 27, .5), (-86, 12, .5), (-90, 2, .6)], .31), ([(14, 54, .08), (24, 46, .32), (35, 35, .36), (46, 24, .34), (55, 14, .32), (60, 8, .38)], .25),
                       ([(15, 62, .1), (31, 54, .4), (48, 40, .46), (63, 25, .44), (74, 12, .46), (77, 2, .5)], .29), ([(17, 72, .12), (48, 62, .46), (72, 45, .52), (88, 28, .5), (97, 15, .52), (98, 6, .56)], .31),
                       ([(11, 58, .12), (4, 50, .42), (-6, 42, .5), (-17, 34, .5), (-24, 26, .44), (-22, 20, .36)], .2), ([(15, 58, .12), (22, 51, .42), (32, 43, .5), (41, 35, .5), (45, 27, .44), (42, 21, .38)], .2),
                       ([(6, 64, .2), (-14, 58, .54), (-34, 46, .6), (-52, 33, .56), (-64, 22, .6)], .22), ([(20, 66, .2), (38, 58, .54), (56, 45, .6), (70, 32, .56), (80, 22, .6)], .22)]: curl(pts, w, .12, 1.6)
        if getattr(Char, 'SHARP', 0.):                         # pointed fringe: locks fall from the parting and end in a tip on the forehead
            for pts, w in [([(10, 60, .3), (0, 46, .60), (-9, 30, .60), (-21, 13, .34)], .17), ([(8, 62, .3), (-14, 48, .68), (-29, 30, .66), (-41, 9, .36)], .19), ([(6, 64, .3), (-30, 49, .72), (-49, 28, .68), (-60, 2, .42)], .19),
                           ([(16, 60, .3), (24, 46, .60), (32, 30, .60), (41, 14, .34)], .17), ([(18, 62, .3), (38, 48, .68), (50, 29, .66), (60, 7, .38)], .19), ([(13, 58, .3), (10, 45, .60), (9, 31, .58), (3, 16, .32)], .14),
                           ([(-60, 70, .4), (-76, 58, .56), (-88, 44, .64), (-96, 34, .80)], .2), ([(80, 70, .4), (92, 58, .56), (102, 45, .62), (108, 36, .74)], .2), ([(150, 84, .4), (60, 86, .56), (34, 76, .68), (30, 68, .80)], .18)]: curl(pts, w, .05, 1.1)
        curl([(14, 50, .06), (14, 60, .16), (14, 72, .2), (14, 82, .2)], .2, .03)
        for sd in (-1, 1):
            for az, e0, e1, w in [(58, 34, 2, .23), (70, 40, -4, .25), (82, 42, -7, .26), (94, 40, -9, .27), (106, 38, -20, .27), (64, 24, -8, .19), (88, 20, -5, .23)]:
                j = rnd.uniform(-4, 4); curl([(sd*az, e0, .08), (sd*(az+j), e0*.6+e1*.4, .26), (sd*(az-j), e0*.25+e1*.75, .28), (sd*(az+4), e1, .32), (sd*(az+9), e1-3, .42)], w)
        for i in range(9):
            az = 100+20*i+rnd.uniform(-4, 4); d = rnd.choice((-9, 9)); curl([(az-10, 82, .1), (az, 62, .36), (az+d, 42, .44), (az, 24, .42), (az+d, 12, .54)], .32, .1)
        for i in range(9):
            az = 108+18*i+rnd.uniform(-4, 4); d = rnd.choice((-7, 7)); curl([(az, 42, .12), (az+d, 18, .3), (az, -2, .34), (az+d, -16, .4), (az, -22, .5)], .29, .09)
        for i in range(8):
            az = 112+19.4*i+rnd.uniform(-3, 3); d = rnd.choice((-6, 6)); curl([(az, 8, .08), (az+d, -14, .22), (az, -28, .24), (az+d, -37, .3)], .25, .07)
        for pts, w in [([(150, 84, .30), (14, 87, .44), (-22, 76, .52), (-44, 62, .54), (-62, 50, .46)], .25), ([(120, 82, .30), (44, 82, .46), (40, 70, .54), (52, 57, .54), (66, 46, .46)], .25), ([(170, 86, .30), (10, 84, .46), (-2, 73, .54), (-16, 62, .54), (-34, 54, .46)], .22),
                       ([(140, 80, .30), (24, 86, .44), (24, 74, .54), (30, 63, .54), (42, 54, .46)], .21)]: curl(pts, w, .07, 1.2)
        for az, el in [(-85, 62), (60, 68), (100, 60), (-10, 76), (35, 78)]: curl([(az-24, el+9, .10), (az-6, el+4, .46), (az+12, el-4, .54), (az+24, el-16, .48)], .22, .09, 1.3)
    # ---------- hands: soft mittens melted from ellipsoids. (out, front, s)
    def _hands(s):
        th = ell((-.05, .19, .16), (.085, .09, .15), rx(-28)); wr = ell((0, 0, .0), (.17, .17, .16))
        H_ = dict(relax=[wr, ell((0, 0, .22), (.20, .235, .235)), th, ell((-.03, .02, .36), (.15, .2, .13))],
                  fist=[wr, ell((0, 0, .21), (.225, .235, .215)), ell((-.13, .14, .25), (.09, .13, .085)), ]+[ell((-.06, -.15+.1*i, .345), (.12, .062, .085)) for i in range(4)],
                  open=[wr, ell((0, 0, .2), (.14, .225, .21)), ell((0, .235, .2), (.075, .08, .17), rx(-48))]+[ell((0, -.165+.11*i, .43+(.03 if i in (1, 2) else 0)), (.07, .062, .15), rx(-(i-1.5)*-9)) for i in range(4)],
                  pocket=[ell((0, 0, -.25), (.08, .08, .08))],
                  point=[wr, ell((0, 0, .21), (.215, .23, .215)), ell((-.12, .14, .23), (.09, .12, .085)), ell((0, .14, .46), (.075, .075, .2))]+[ell((-.06, -.15+.1*i, .34), (.11, .062, .085)) for i in range(3)])
        for k, p in H_.items():
            m = blob(p)
            for n in 'LR': s.add(f'Hand {k}.{n}', m, s.SKIN, 'hand.'+n)
    # ---------- shared clothes
    def torso_r(s, z): return lerpk(s.TORSO, z)
    def shirt(s, mat, r=((1.25, .72, .52), (1.9, .74, .54), (2.4, .66, .49), (2.75, .48, .41), (2.93, .37, .35))):
        s.add('Shirt', grid(64, 24, lambda u, v: (*sup(2*pi*u, *lerpk(r, 1.27+1.65*v)), 1.27+1.65*v)), mat, 'torso', sub=1)
        s.add('Shirt neck rib', tube([(*sup(2*pi*i/40, .375, .36, 2), 2.93) for i in range(42)], .045, .035, lambda p: np.array([p[0], p[1], .6]), n=84, nu=10), mat, 'torso')
    def neck(s): s.add('Neck', tube([(0, 0, 2.55), (0, 0, 2.95), (0, 0, 3.12)], .33, .31, (0, -1, 0), n=8, nu=28), s.SKIN, 'torso', col=lambda v: mixc(s.skin, s.blush, .35))
    def pants(s, mat, r=((0, .40, .47), (.35, .405, .46), (.6, .39, .43), (.80, .35, .40)), hip=(.735, .56), top=1.55, end=.69, folds=.012):
        """one melted trouser mesh. r: (s, half width, half depth) along the leg. Returns leg(a,s,off) -> (out,front,s) for stripes and cuffs"""
        s.leg_r = max(q[1] for q in r); s._legprof = r
        def leg(a, q, off=0):
            w, d = lerpk(r, q); f = folds*math.sin(26*q+2*math.sin(a))*smooth((q-.25)/.3); x, y = sup(a, w+off+f, d+off+f); return np.array([x, -y, q])
        pel = grid(48, 12, lambda u, v: (*sup(2*pi*u, hip[0]*(.94+.06*math.sin(pi*v)), hip[1]), .98+(top-.98)*v)); L = grid(40, 24, lambda u, v: leg(2*pi*u, -.02+(end+.02)*v))
        Rm = (L[0], [f[::-1] for f in L[1]], L[2]); k = len(L[0])
        s.add('Pants', join(pel, L, Rm), mat, segs=[(len(pel[0]), 'torso'), (k, 'leg.L'), (k, 'leg.R')], remesh=.028); return leg
    def sleeves(s, mat, r=((-.10, .15), (.0, .215), (.16, .242), (.5, .265), (.9, .305), (1.18, .315), (1.30, .27)), end=1.30, folds=.012, name='Sleeve'):
        "returns f(a,s,off)->(out,front,s) on the sleeve surface; a=90deg is the outer side"
        s.sleeve_r = max(q[1] for q in r); s._slprof = r
        def sl(a, q, off=0):
            w = lerpk(r, q)[0]+off+folds*math.sin(17*q+2.2*math.sin(a+.6))*smooth((q-.35)/.3)*smooth((end-q)/.12); return np.array([w*math.sin(a), w*math.cos(a), q])
        s.both(name, grid(36, 40, lambda u, v: sl(2*pi*u, -.10+(end+.10)*v)), mat, 'arm'); return sl
    def cuffs(s, mat, r=.262, a=1.25, b=1.45, ribs=30, space='arm', name='Cuff', ky=1., depth=.007):
        def f(u, v): q = r*float(np.interp(v, [0, .12, .8, 1], [.97, 1.04, 1.0, .93]))+depth*math.cos(ribs*2*pi*u); return (q*math.sin(2*pi*u), ky*q*math.cos(2*pi*u), a+(b-a)*v)
        s.both(name, grid(ribs*8, 8, f, caps=False), mat, space, solid=.045, sub=0)
    def shoes(s, upper, sole, toe=None, lace=None, line=None, h=.50, k=1.0):
        """chunky sneakers. toe: colour of the cap, line: stripe round the sole"""
        def foot(a, q): x, y = sup(a, .44*q*k, .64*q*k, 2.35); return x*(1.0+.10*(-y)), y-.15
        def up(u, v): z = .13+h*math.sin(v*pi/2); r = max(.02, math.cos(v*pi/2)**.60); x, y = foot(u*2*pi, r*.98); return (x, y+.15*v*v, z)
        m = grid(72, 40, up); s.both('Shoe', m, upper, 'foot')
        if toe:                                            # rubber toe cap: the same surface, a hair bigger, cut clean
            bm = bmesh.new(); vs = [bm.verts.new(tuple((np.array(v)-[0, -.15, .1])*1.03+[0, -.15, .1])) for v in m[0]]; [bm.faces.new([vs[i] for i in f]) for f in m[1]]
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, -.43, .3), plane_no=(0, -.86, -.5), clear_inner=True); bm.verts.index_update(); V = np.array([v.co[:] for v in bm.verts]); F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
            s.both('Toe cap', (V, F, V[:, :2]), toe, 'foot', solid=.03)
        bs = BVHTree.FromPolygons([Vector(v) for v in m[0]], m[1]); drop = lambda x, y, o_: np.array(bs.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)))[0])+[0, -o_*.4, o_]
        if lace:
            for y0 in (-.555, -.485):
                s.both('Lace', tube([drop(.15*t, y0+.02*abs(t), .008) for t in np.linspace(-1, 1, 7)], .026, .018, (0, -.4, 1), n=16, nu=10), lace, 'foot')
            c = drop(0, -.53, .035)
            for g in (-1, 1): s.both('Lace bow', tube([c+np.array(q) for q in ((0, 0, 0), (.07*g, -.03, .035), (.13*g, -.05, .01), (.08*g, -.06, -.02), (0, -.01, 0))], .017, .014, (0, -1, .5), n=24, nu=8), lace, 'foot')
        sr = [.90, .98, 1.035, 1.045, 1.03, .95]; sz = [0, .008, .045, .12, .17, .19]
        def so(u, v): i = round(v*5); x, y = foot(u*2*pi, sr[i]); return (x, y, sz[i])
        s.both('Sole', grid(64, 6, so), sole, 'foot')
        if line: s.both('Sole line', tube([(*foot(2*pi*i/60, 1.052), .105) for i in range(62)], .016, .010, lambda p: np.array([p[0], p[1]+.15, 0]), n=124, nu=8), line, 'foot')
    # ---------- pose maths
    def _spine(s, P):
        z = np.linspace(1.1, 3.05, 40); h = (z-1.1)/1.95; sq = P['squash']; pel = np.array(P['pelvis'], float); ch = np.array(P['chest'], float); A = [eul(*(pel+ch*smooth(q*1.15))) for q in h]; T = eul(0, 0, P['turn'])
        A = np.array([T@a for a in A]); pos = np.zeros((40, 3)); pos[0] = np.array(P['root'], float)+T@(np.array(P['body'], float))+[0, 0, 1.1+(0)]
        for i in range(1, 40): pos[i] = pos[i-1]+(A[i-1]+A[i])[:, 2]/2*(z[i]-z[i-1])*sq
        s.sp = (z, pos, A, sq, P['breath'], T)
    def tmap(s, V):
        z, pos, A, sq, br, _ = s.sp; V = np.atleast_2d(V); q = np.clip(V[:, 2], z[0], z[-1]); i = np.clip(((q-z[0])/(z[1]-z[0])).astype(int), 0, 38); f = ((q-z[i])/(z[1]-z[0]))[:, None]
        p = pos[i]*(1-f)+pos[i+1]*f; M = A[i]*(1-f[..., None])+A[i+1]*f[..., None]; k = sq**-.5*(1+br*np.exp(-((V[:, 2]-2.15)/.5)**2)); d = np.stack([V[:, 0]*k, V[:, 1]*k*(1+.5*br), (V[:, 2]-q)*sq], 1)
        return p+np.einsum('nij,nj->ni', M, d)
    def tinv_xy(s, W):
        "world -> chest coordinates (approx., rigid at mid chest)"
        z, pos, A, *_ = s.sp; M = A[24]; o = pos[24]; r = (W-o)@M; r[:, 2] += z[24]; return r
    def chest_pt(s, p): z, pos, A, *_ = s.sp; return pos[24]+A[24]@(np.array(p, float)-[0, 0, z[24]])
    def _headframe(s, P):
        z, pos, A, *_ = s.sp; p, r, y = P['head']; q = P['headsq']; lift = .34*(abs(math.sin(rad(r)))+.8*abs(math.sin(rad(p))))
        s.hR = A[39]@eul(p, r, y)@np.diag([q**-.5, q**-.5, q]); s.hO = s.tmap([[0, 0, 3.0]])[0]+A[39][:, 2]*lift
    def hmap(s, V): return s.hO+(np.atleast_2d(V)-[0, 0, 3.0])@s.hR.T
    def _limb(s, S, W, pole, L, n=33):
        d = W-S; D = np.linalg.norm(d); dh = d/(D+1e-9); D = min(max(D, .32*L), 1.12*L); W = S+dh*D; h = math.sqrt(max(0, (L/2)**2-(D/2)**2)); pl = pole-dh*np.dot(pole, dh); pl = unit(pl); E = S+dh*D/2+pl*h
        c1 = S+(E-S)*.92; c2 = W+(E-W)*.92; t = np.linspace(0, 1, 121)[:, None]; C = (1-t)**3*S+3*t*(1-t)**2*c1+3*t*t*(1-t)*c2+t**3*W; return s._even(C, n)
    def _even(s, C, n): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; q = np.linspace(0, l[-1], n); return np.stack([np.interp(q, l, C[:, i]) for i in range(3)], 1)
    def _frames(s, C, t0, f0):
        T = unit(np.gradient(C, axis=0)); a = t0; b = T[0]; v = np.cross(a, b); c = float(np.dot(a, b)); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3)+K+K@K/(1+c+1e-6); f = R@f0; Fr = []
        for i in range(len(C)): f = unit(f-T[i]*np.dot(f, T[i])); Fr.append(f)
        return T, np.array(Fr)
    def _armcurve(s, P, n, sd):
        a = {**ARM, **P['arm'+n]}; m = np.array([sd, 1, 1]); z, pos, A, *_ = s.sp;
        x_, y_, z_ = a['w']; hang = float(smooth((1.98-z_)/.36)*smooth((x_-.88)/.2)*(1-smooth((x_-1.34)/.2))*smooth((.85+y_)/.4)) if a['sp'] == 'chest' and a['hand'] != 'pocket' else 0.
        a['w'] = (x_-.06*hang, y_, z_-.15*hang)               # a relaxed arm hangs: the lower sleeve and the hand point straight down
        S = s.tmap([SHO*m+[0, 0, a['shrug']]])[0]; w = np.array(a['w'], float)*m; sp = a['sp']
        W = s.chest_pt(w) if sp == 'chest' else s.hmap([w])[0] if sp == 'head' else np.array(P['root'], float)+s.sp[5]@w
        C = s._limb(S, W, A[30]@(np.array(a['pole'], float)*m), LA)
        if hang > 0:
            q = np.linspace(0, 1, 121)[:, None]; dn = -A[24][:, 2]; p1 = S+A[30]@np.array([.52*sd, 0, -.10]); p2 = W-dn*.66+A[24]@np.array([.05*sd, 0, 0]); C = C*(1-hang)+s._even((1-q)**3*S+3*q*(1-q)**2*p1+3*q*q*(1-q)*p2+q**3*W, len(C))*hang
        if a['clear']:                                     # keep the sleeve outside the body
            for _ in range(3):
                q = s.tinv_xy(C); u = np.linspace(0, 1, len(C)); rr = np.array([lerpk(s.TORSO, min(max(zz, 1.1), 2.9)) for zz in q[:, 2]]); pad = a['clear']*(s.sleeve_r*np.interp(u, [0, .8, 1], [.95, .92, .97])); on = smooth((u-.10)/.42)*(q[:, 2] > .55)
                g = ((np.abs(q[:, 0])/(rr[:, 0]+pad))**2.4+(np.abs(q[:, 1])/(rr[:, 1]+pad))**2.4)**(1/2.4)+1e-6; k = np.where(g < 1, 1/g, 1); k = 1+(k-1)*on; dq = np.zeros_like(q); dq[:, :2] = q[:, :2]*(k[:, None]-1)
                C = C+dq@A[24].T; C[1:-1] = .25*C[:-2]+.5*C[1:-1]+.25*C[2:]
            if W[2] > 2.6:                                 # raised arms go round the head and hair, not through
                for _ in range(3):
                    q = [0, 0, 3.]+(C-s.hO)@np.linalg.inv(s.hR).T; e = q-HC; u = np.linspace(0, 1, len(C)); hair = .26*smooth((q[:, 2]-3.7)/.6)*(q[:, 1] > -1.05); R_ = HR+(.27*np.interp(u, [0, .85, 1], [1, 1, .85])+hair)[:, None]
                    g = ((np.abs(e/R_)**3.2).sum(1))**(1/3.2)+1e-6; k = np.where(g < 1, 1/g-1, 0)*smooth((u-.12)/.3); dv = e*k[:, None]*np.array([1, 1, .35]); C = C+dv@s.hR.T; C[1:-1] = .25*C[:-2]+.5*C[1:-1]+.25*C[2:]
            C = s._even(C, len(C))
        t0 = A[30]@unit(np.array([.42*sd, 0, -.9])); T, Fr = s._frames(C, t0, A[30]@np.array([0, -1., 0])); O = np.cross(Fr, T)*sd
        s.L[f'arm.{n}'] = (C, T, Fr, O, LA)
        r = a['rot']; B = np.stack([O[-1], Fr[-1], T[-1]], 1); s.L[f'hand.{n}'] = (C[-1], B@rz(r[0])@rx(r[1])@ry(r[2])); s.handk[n] = a['hand']
    def _legcurve(s, P, n, sd):
        f = {**FOOT, **P['foot'+n]}; m = np.array([sd, 1, 1]); T = s.sp[5]; R = T@rz(f['yaw']*sd)@ry(f['roll']*sd)@rx(-f['pitch']); piv = np.array([0, .42 if f['pitch'] > 0 else -.52, 0])
        o = np.array(P['root'], float)+T@(np.array(f['p'], float)*m)+T@rz(f['yaw']*sd)@piv-R@piv; s.L['foot.'+n] = (o, R*m[None, :]); A = o+R@ANK
        S = s.tmap([HIP*m])[0]; C = s._limb(S, A, T@np.array([.25*sd, -1, 0]), LL, 17); T_, Fr = s._frames(C, s.sp[2][0]@np.array([0, 0, -1.]), s.sp[2][0]@np.array([0, -1., 0])); s.L['leg.'+n] = (C, T_, Fr, np.cross(Fr, T_)*sd, LL)
    def _lmap(s, sp, V):
        if sp[:4] in ('hand', 'foot'): o, B = s.L[sp]; return o+V@B.T
        C, T, Fr, O, L = s.L[sp]; n = len(C); t = V[:, 2]/L; q = np.clip(t, 0, 1)*(n-1); i = np.clip(q.astype(int), 0, n-2); f = (q-i)[:, None]; g = lambda A: A[i]*(1-f)+A[i+1]*f
        ex = np.where(t < 0, t, np.where(t > 1, t-1, 0))*L; return g(C)+g(O)*V[:, :1]+g(Fr)*V[:, 1:2]+g(T)*ex[:, None]
    def _local(s, W):
        "world -> rest torso coordinates, following the bent spine"
        z, pos, A, sq, *_ = s.sp; h = np.einsum('nki,ki->nk', W[:, None]-pos[None], A[:, :, 2]); i = np.clip((h > 0).sum(1)-1, 0, 38); n = np.arange(len(W)); h0, h1 = h[n, i], h[n, i+1]; f = np.clip(h0/(h0-h1+1e-9), 0, 1); o = pos[i]*(1-f[:, None])+pos[i+1]*f[:, None]; M = A[i]
        q = np.einsum('nji,nj->ni', M, W-o); return np.stack([q[:, 0], q[:, 1], z[i]*(1-f)+z[i+1]*f+q[:, 2]], 1), M
    def _fillet(s, p, out, k=.46):
        """melts sleeve and body into one surface. Both are measured as distances; every point keeps its own height (cloth thickness, trims)
        above the soft union of the two, and dives under it where the other garment part covers it"""
        sp = p['space']; nm = p['name']
        if not hasattr(s, '_slprof') or p['segs'][0][1] != sp: return
        if sp == 'torso':
            if nm.startswith(('Shirt', 'Neck', 'Belt', 'Buckle', 'Zip pull', 'Pants', 'Tee', 'Collar', 'Hood ', 'Track collar', 'Eyelet')) or nm == 'Hood': return
            sel = np.where(p['V'][:, 2] > 1.55)[0]; sides = 'LR'
        elif sp[:4] == 'arm.': sel = np.where(p['V'][:, 2] < 1.0)[0]; sides = sp[-1]
        else: return
        if not len(sel): return
        if not hasattr(s, 'shell'): s.shell = next((q['solid']/2 for q in s.parts if q['name'] in ('Jacket', 'Hoodie')), 0.)
        z_ = np.array([r[0] for r in s.TORSO]); ks = s.sp[3]**-.5; rx_ = (np.array([r[1] for r in s.TORSO])+s.shell)*ks; ry_ = (np.array([r[2] for r in s.TORSO])+s.shell)*ks; o_ = np.argsort(z_); z_, rx_, ry_ = z_[o_], rx_[o_], ry_[o_]
        def body(q):
            z = np.clip(q[:, 2], z_[0], z_[-1]); a, b = np.interp(z, z_, rx_), np.interp(z, z_, ry_); g = ((np.abs(q[:, 0])/a)**2.4+(np.abs(q[:, 1])/b)**2.4)**(1/2.4)+1e-6
            return (g-1)*np.maximum(np.hypot(q[:, 0], q[:, 1])/g, .3)
        q0, M = s._local(out[sel])
        for n in sides:
            C = s._local(s.L['arm.'+n][0])[0]; u = np.linspace(0, LA, len(C)); A_, D_ = C[:-1], np.diff(C, axis=0); LL_ = (D_**2).sum(1)+1e-9; pr = np.array(s._slprof)
            def arm(q):
                t = np.clip(((q[:, None]-A_)*D_).sum(2)/LL_, 0, 1); d = np.linalg.norm(q[:, None]-A_-t[..., None]*D_, axis=2); w = u[:-1]+t*(u[1]-u[0]); d = d-np.interp(w, pr[:, 0], pr[:, 1]); j = d.argmin(1); i = np.arange(len(q)); return d[i, j], w[i, j]
            def F(q):
                a, w = arm(q); b = body(q); kk = np.maximum(k*(1-smooth((w-s.melt[0])/s.melt[1])), 1e-3); h = np.maximum(kk-np.abs(a-b), 0)/kk; return np.minimum(a, b)-h*h*kk/4
            a, w = arm(q0); b = body(q0); on = 1-smooth((w-s.melt[2])/s.melt[3])
            if sp == 'torso': lv, other = b, a
            else: lv, other = a, b
            near = (np.abs(lv) < .30) & (on > 0) & (other < k*1.05)
            if not near.any(): continue
            tgt = lv-np.clip(-other-s.seam, 0, .35); q = q0[near].copy(); T_ = tgt[near]
            for _ in range(5):
                f = F(q); e = 1e-3; G = np.stack([(F(q+e*v)-f)/e for v in np.eye(3)], 1); n2 = (G**2).sum(1); st = np.clip(T_-f, -.08, .08)/np.maximum(n2, .35); q = q+G*st[:, None]
            d = (q-q0[near])*(on[near]*(1-smooth((p['V'][sel[near], 2]-2.60)/.20) if sp == 'torso' else smooth((3.05-q0[near][:, 2])/.12)))[:, None]; q0[near] += d; out[sel[near]] += np.einsum('nij,nj->ni', M[near], d)
    def _press(s, p, out):
        "crossed sleeves flatten against each other instead of passing through"
        if not hasattr(s, '_slprof'): return
        n = p['space'][-1]; ot = 'R' if n == 'L' else 'L'; pr = np.array(s._slprof); u = np.linspace(0, LA, len(s.L['arm.L'][0]))
        def dist(q, C):
            A_, D_ = C[:-1], np.diff(C, axis=0); t = np.clip(((q[:, None]-A_)*D_).sum(2)/((D_**2).sum(1)+1e-9), 0, 1); v = q[:, None]-A_-t[..., None]*D_; d = np.linalg.norm(v, axis=2); g = d-np.interp(u[:-1]+t*(u[1]-u[0]), pr[:, 0], pr[:, 1]); j = g.argmin(1); i = np.arange(len(q)); return g[i, j], v[i, j]/(d[i, j][:, None]+1e-6)
        A, B = s.L['arm.'+n][0], s.L['arm.'+ot][0]; b, _ = dist(out, B); near = b < .02
        if not near.any(): return
        q = out[near].copy(); lv, _ = dist(q, A)
        for _ in range(8):
            a, na = dist(q, A); b, nb = dist(q, B); over = np.clip(a-b+.012, 0, .3); d = nb-na; q = q+d/np.maximum(np.linalg.norm(d, axis=1, keepdims=True), .6)*(over*.35)[:, None]
        out[near] = q
    def _pouch(s, V, o0, out, lift=0.):
        "hands in the front pocket: the panel bulges out and lies over the cuffs, so the sleeves really go inside it"
        if not hasattr(s, '_pg') or s._pg[0] is not s.P:
            gx = np.linspace(-.8, .8, 81); gz = np.linspace(1.2, 2.1, 46); X, Z = np.meshgrid(gx, gz, indexing='ij'); ry_ = np.array([s.torso_r(z)[1] for z in gz]); rxx = np.array([s.torso_r(z)[0] for z in gz])
            Y = -ry_[None]*(np.maximum(0, 1-(np.abs(X)/rxx[None])**2.4))**(1/2.4)-.05; D = np.zeros_like(X)
            for n in 'LR':
                if s.handk[n] != 'pocket': continue
                C = s._even(s.L['arm.'+n][0], 120); q = s._local(C)[0]; u = np.linspace(0, 1, 120); q = q[u > .5]; R = .29*np.interp(u[u > .5], [.5, .8, 1], [1.1, 1., POCK])
                h2 = R[None, None]**2-(X[..., None]-q[:, 0])**2-(Z[..., None]-q[:, 2])**2; f = np.where(h2 > 0, q[:, 1]-np.sqrt(np.maximum(h2, 0)), 9.).min(-1); D = np.maximum(D, np.clip(Y-f+.03, 0, .6))
            E = D.copy()
            for _ in range(3): E = np.maximum(E, np.maximum.reduce([np.roll(E, 1, 0), np.roll(E, -1, 0), np.roll(E, 1, 1), np.roll(E, -1, 1)]))      # grow, then blur: the cloth stays clear of the cuff and has no edges
            g = np.exp(-(np.arange(-6, 7)/3.)**2/2); g /= g.sum()
            for ax in (0, 1): E = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 6, mode='edge'), g, 'valid'), ax, E)
            s._pg = (s.P, gx, gz, E)
        _, gx, gz, E = s._pg; a = np.clip((V[:, 0]-gx[0])/(gx[1]-gx[0]), 0, 79.99); b = np.clip((V[:, 2]-gz[0])/(gz[1]-gz[0]), 0, 44.99); i, j = a.astype(int), b.astype(int); a, b = a-i, b-j
        d = E[i, j]*(1-a)*(1-b)+E[i+1, j]*a*(1-b)+E[i, j+1]*(1-a)*b+E[i+1, j+1]*a*b; d = (d+lift*smooth(d/.08))*smooth((V[:, 2]-1.33)/.15)      # sewn down at the bottom
        fw = -s.sp[2][24][:, 1]; up = np.maximum(0, (out-o0)@fw); k = np.where(V[:, 0] > 0, 1., 0.) if s.handk['R'] != 'pocket' else np.where(V[:, 0] < 0, 1., 0.) if s.handk['L'] != 'pocket' else np.ones(len(V)); k = np.maximum(k, smooth((.12-np.abs(V[:, 0]))/.12))[:, None]; out[:] = out*(1-k)+(o0+fw*np.maximum(d, up)[:, None])*k
    def _hemstop(s, p, out):
        "trouser hems rest on the ankle: they never slide forward over the laces"
        lim = -(float(np.interp(.72, [r[0] for r in s._legprof], [r[2] for r in s._legprof]))+.035); k = 0
        for n_, sp in p['segs']:
            sl = n_
            if sp[:4] == 'leg.':
                o, B = s.L['foot.'+sp[-1]]; v = p['V'][sl][:, 2]; q = (out[sl]-o)@B; L_ = lim-1.1*np.maximum(0, q[:, 2]-.62); over = L_-q[:, 1]; dy = np.where(over > 0, over, 0)*smooth((v-.25)/.25); out[sl] = out[sl]+dy[:, None]*B[:, 1]
    def pose(s, P):
        P = {**REST, **P}; s.P = P; s.L = {}; s.handk = {}; s._spine(P); s._headframe(P)
        for n, sd in (('L', 1), ('R', -1)): s._armcurve(P, n, sd); s._legcurve(P, n, sd)
        hl = np.array(s.lag.get('hair', (0, 0, 0)), float); ht = np.array(s.lag.get('crown', (0, 0, 0)), float); hem = np.array(s.lag.get('hem', (0, 0, 0)), float); chl = np.array(s.lag.get('chest', (0, 0, 0)), float)
        puff = {**FACE_DEFAULT, **P['face']}['puff']
        for p in s.parts:
            V = p['V']; out = np.empty_like(V); o = p['o']; nm = p['name']
            if nm.startswith('Hand '): hid = nm[5:-2] != s.handk[nm[-1]]; o.hide_render = o.hide_viewport = hid
            for sl, sp in p['segs']:
                v = V[sl]
                if sp == 'head':
                    if nm == 'Head' and puff: g = sum(np.exp(-((v[:, 0]-x)**2/.16+(v[:, 2]-3.72)**2/.09)) for x in (-1.02, 1.02))*(v[:, 1] < .2); v = v+unit(v-HC)*(g*puff*.22)[:, None]
                    w = s.hmap(v)
                    if p['sway']: kz = np.clip((5.3-v[:, 2])/2.0, 0, 1)**1.6; kt = np.clip((v[:, 2]-5.05)/.8, 0, 1)**1.5; w = w+p['sway']*(kz[:, None]*hl+kt[:, None]*ht)
                elif sp == 'torso':
                    w = s.tmap(v)
                    if p['sway']: k = np.clip((2.3-v[:, 2])/1.1, 0, 1)**1.5; w = w+p['sway']*(k[:, None]*hem+((1-k)*(1-smooth((v[:, 2]-2.25)/.45)))[:, None]*chl)      # the neck edge stays with the collar
                elif sp[:4] == 'arm.' and s.handk[sp[-1]] == 'pocket': w = s._lmap(sp, v*np.stack([1-(1-POCK)*smooth((v[:, 2]/LA-.72)/.22)]*2+[np.ones(len(v))], 1))      # the cuff is squeezed inside the pocket
                else: w = s._lmap(sp, v)
                out[sl] = w
            pq = nm.startswith('Pocket') and not nm.startswith('Pocket opening') and 'pocket' in s.handk.values(); o0 = out.copy() if pq else None
            s._fillet(p, out)
            if pq: s._pouch(V, o0, out, .016 if 'stitch' in nm else 0.)
            if p['space'][:4] == 'arm.': s._press(p, out)
            if any(sp[:4] == 'leg.' for _, sp in p['segs']): s._hemstop(p, out)
            if p['clear']:                                 # outer garment rides over the thighs
                for n in 'LR':
                    C = s.L['leg.'+n][0]; u = np.linspace(0, LL, len(C)); R_ = np.array([sum(lerpk(s._legprof, q))/2 for q in u])+p['clear']; d = out[:, None]-C[None]; D = np.linalg.norm(d, axis=2); j = np.argmin(D-R_[None], 1); a = np.arange(len(out)); dd = D[a, j]; need = R_[j]-dd; dr = d[a, j]/(dd[:, None]+1e-6)
                    dr = dr-s.sp[2][0][:, 2]*(dr@s.sp[2][0][:, 2])[:, None]; dr = unit(dr); sidev = s.sp[2][0][:, 0]*(1 if n == 'L' else -1); ds = d[a, j]@sidev; fw = s.sp[2][0][:, 1]; df = d[a, j]@fw; sg = np.where(df > 0, 1, -1)
                    lat = np.sqrt(np.maximum(0, ds**2+df**2+R_[j]**2-dd**2-ds**2)); inn = np.clip(lat-np.abs(df), 0, .5)*(need > 0)          # inner half of the thigh: slide straight forward or back
                    out = out+np.where((ds < 0)[:, None], fw*(sg*inn)[:, None], dr*np.clip(need, 0, .5)[:, None])
            o.data.vertices.foreach_set('co', out.astype(np.float32).ravel()); o.data.update()
        fs = {**FACE_DEFAULT, **P['face']}
        if fs != s.face_state: s._face(fs); s.face_state = fs
        for o, V in s.facebits: o.data.vertices.foreach_set('co', s.hmap(V).astype(np.float32).ravel()); o.data.update()
        bpy.context.view_layer.update()
    # ---------- replacement faces, drawn on the head surface in (x, z)
    def on(s, x, z, off=.012):
        h = s.bvh.ray_cast(Vector((x, -6, z)), Vector((0, 1, 0))); p, n = np.array(h[0]), np.array(h[1]); n = n if n[1] < 0 else -n; g = s.fpuff
        if g: k = sum(math.exp(-((x-c)**2/.16+(z-3.72)**2/.09)) for c in (-1.02, 1.02)); p = p+unit(p-HC)*k*g*.22
        return p+n*off
    def _fadd(s, name, mesh, mat, sub=1):
        V, F, U = mesh; me = bpy.data.meshes.new('F '+name); me.from_pydata([tuple(v) for v in V], [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        me.materials.append(mat); me.shade_smooth(); o = bpy.data.objects.new('F '+name, me); s.S.collection.objects.link(o)
        if sub: q = o.modifiers.new('Smooth', 'SUBSURF'); q.levels = q.render_levels = sub
        s.facebits.append((o, np.array(V)))
    def stroke(s, name, pts, w, mat, off=.016, taper=.35, th=.75, n=36):
        "ink line through (x,z) points"
        L = cat([(x, 0, z) for x, z in pts], 22); L = [s.on(p[0], p[2], off) for p in L]; s._fadd(name, tube(L, w, w*th, (0, -1, 0), n=n, nu=12, prof=lambda v: taper+(1-taper)*min(1, math.sin(pi*min(max(v, .001), .999))*2.2)**.6), mat)
    def _sticker(s, pts, c, w):
        "a flat red mark sitting on the fringe"
        if not hasattr(s, 'hbvh'): V, F, _ = join(*[(q['V'], [tuple(f.vertices) for f in q['o'].data.polygons], q['V'][:, :2]) for q in s.parts if q['name'].startswith('Hair')]); s.hbvh = BVHTree.FromPolygons([Vector(v) for v in V], F)
        hit = lambda x, z: s.hbvh.ray_cast(Vector((x, -6, z)), Vector((0, 1, 0)))[0]
        G = [(x, z, hit(c[0]+x, c[1]+z)) for x in np.linspace(-.19, .19, 7) for z in np.linspace(-.19, .19, 7)]; G = [(x, z, h[1]) for x, z, h in G if h is not None]
        X = np.array([(1, x, z) for x, z, _ in G]); y = np.array([h for *_, h in G]); k, *_ = np.linalg.lstsq(X, y, rcond=None); k[1:] = np.clip(k[1:], -.45, .45); k[0] += np.percentile(y-X@k, 25)-.03
        P = [np.array([x, k@[1, x-c[0], z-c[1]], z]) for x, z in pts]; s._fadd('Vein', tube(P, w, w*.8, (0, -1, 0), n=30, nu=12, prof=lambda v: .55+.45*min(1, math.sin(pi*min(max(v, .001), .999))*2.2)**.6), s.VEIN)
    def _brow(s, X, z, a, b):
        "one long brow: full and round near the nose, a soft arch, thin at the outer end. a, b lift the inner and outer end"
        q = lambda t: a+(b-a)*(t+.25)/.63
        L = cat([(X(t), 0, z+h+q(t)) for t, h in ((-.25, -.012), (-.10, .020), (.06, .034), (.22, .018), (.38, -.030))], 26); L = [s.on(p[0], p[2], .028) for p in L]
        s._fadd('Brow', tube(L, .060, .038, (0, -1, 0), n=44, nu=12, prof=lambda v: float(np.interp(v, [0, .04, .12, .35, .7, .92, 1], [.30, .66, .92, 1, .80, .45, .18]))), getattr(s, 'BROW', s.HAIR))
    def fill(s, name, poly, mat, off=.012, rings=6, dome=.02):
        "filled shape from an outline [(x,z)...]"
        O = np.array(poly, float); c = O.mean(0); n = len(O); V = []
        for j in range(rings+1):
            k = 1-j/rings*.985
            for q in O: x, z = c+(q-c)*k; V.append(s.on(x, z, off+dome*(1-k**2)))
        F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(rings) for i in range(n)]+[tuple(rings*n+i for i in range(n))]; V = np.array(V); s._fadd(name, (V, F, V[:, :2]), mat, 1)
    def _face(s, f):
        for o, _ in s.facebits: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        s.facebits = []; s.fpuff = f['puff']; ez = 4.03; lx, lz = f['look']; op = f['eye_open']; E = f['eyes']; bin_, bout, by = f['brow']
        circ = lambda x, z, a, b, n=36, p=2.: [(x+a*np.sign(math.cos(t))*abs(math.cos(t))**(2/p), z+b*np.sign(math.sin(t))*abs(math.sin(t))**(2/p)) for t in np.linspace(0, 2*pi, n, endpoint=False)]
        for sd, n in ((-1, 'R'), (1, 'L')):
            k = E if isinstance(E, str) else E[0 if sd < 0 else 1]; c = .60*sd+lx*.10; z = ez+lz*.07; X = lambda t: c+sd*t        # t + = outward
            if k == 'blank':                                # white meme eyes, low on the face under the pushed-up glasses
                ez_ = z-.20+.25*(f['mouth'] == 'pop'); a_ = .165; b_ = .125-.03*(f['mouth'] == 'pop'); tl = .055*sd*(f['mouth'] == 'pop'); el = lambda g: [(c+(a_+g)*math.cos(t), ez_+(b_+g)*math.sin(t)-tl*math.cos(t)) for t in np.linspace(0, 2*pi, 40, endpoint=False)]
                s.fill('Eye ring', el(.030), s.LINE, .012, dome=.004); s.fill('Eye', el(0), s.WHITE, .022, dome=.004); continue
            if k == 'dash': s.stroke('Eye', [(X(-.19), z), (X(-.06), z+.004), (X(.06), z+.004), (X(.19), z)], .056, s.LINE, taper=.8)
            elif k == 'angry': s.stroke('Eye', [(X(-.18), z-.055), (X(0), z+.01), (X(.18), z+.075)], .055, s.LINE, taper=.6)
            elif k == 'sad': s.stroke('Eye', [(X(-.17), z+.045), (X(0), z+.01), (X(.18), z-.05)], .052, s.LINE, taper=.6)
            elif k == 'happy': s.stroke('Eye', [(X(-.19), z-.065), (X(-.11), z+.045), (X(0), z+.085), (X(.11), z+.045), (X(.19), z-.065)], .046, s.LINE, taper=.45)
            elif k == 'closed': s.stroke('Eye', [(X(-.18), z+.04), (X(-.09), z-.03), (X(0), z-.05), (X(.09), z-.03), (X(.18), z+.04)], .042, s.LINE, taper=.45)
            elif k == 'squeeze':
                s.stroke('Eye', [(X(.16), z+.12), (X(.02), z+.05), (X(-.12), z)], .044, s.LINE, taper=.5); s.stroke('Eye', [(X(.16), z-.12), (X(.02), z-.05), (X(-.12), z)], .044, s.LINE, taper=.5)
            else:                                          # open eyes; 'half' has a heavy lid, 'glare' a slanted one
                a, b = .125, .185*max(.12, op); lid = {'half': .15, 'glare': .35}.get(k, 9); sl = {'glare': .5}.get(k, 0.); P = []
                for x_, z_ in circ(0, 0, a, b, 44, 2.3): P.append((x_, min(z_, lid*b+sl*x_*sd*.9)))
                s.fill('Eye', [(c+x_, z+z_) for x_, z_ in P], s.EYE, .014, dome=.028)
                hz = z+b*(.42 if lid > 1 else -.02); s.fill('Eye shine', circ(c-.035, hz, .036, .042*max(.3, op), 20), s.WHITE, .05, 3, .006)
                if lid < 1: top = [(X(t), z+lid*b+sl*t*.9+.012) for t in (-.17, -.08, 0, .08, .17)]; s.stroke('Lid', top, .036, s.LINE, .03, taper=.6)
            # brows: (inner, outer, lift)
            bz = 4.51+by
            if k != 'blank': s._brow(X, bz, bin_, bout)
        M = f['mouth']; mo = f['mouth_open']; mz = 3.56+f['mouth_dy']; mx = lx*.06; q = lambda pts, w=.024: s.stroke('Mouth', [(mx+x, mz+z) for x, z in pts], w, s.MOUTH, taper=.5)
        if M == 'pop':
            C_ = (mx-.02, 3.655); el = lambda a, b, x=0, z=0, n=64: [(C_[0]+x+a*math.cos(t), C_[1]+z+b*math.sin(t)) for t in np.linspace(0, 2*pi, n, endpoint=False)]
            s.fill('Mouth ring', el(.705, .55), s.LINE, .012, dome=.004); s.fill('Mouth', el(.645, .49), s.POPIN, .020, dome=.004); s.fill('Mouth deep', el(.50, .33, 0, .10), s.POPDEEP, .028, dome=.004); s.fill('Tongue', el(.37, .15, .02, -.315), s.TONGUE, .036, dome=.004)
        elif M == 'omega3': s.stroke('Mouth', [(mx+x*1.45, 3.60+z*1.6) for x, z in ((-.17, .03), (-.13, -.012), (-.075, -.03), (-.02, -.008), (0, .012), (.02, -.008), (.075, -.03), (.13, -.012), (.17, .03))], .026, s.LINE, taper=.7)
        elif M == 'omega': q([(-.17, .03), (-.13, -.012), (-.075, -.03), (-.02, -.008), (0, .012), (.02, -.008), (.075, -.03), (.13, -.012), (.17, .03)], .021)
        elif M == 'smile': q([(-.2, .045), (-.1, -.02), (0, -.04), (.1, -.02), (.2, .045)])
        elif M == 'flat': q([(-.12, 0), (0, .004), (.12, 0)])
        elif M == 'side': q([(-.14, -.01), (0, 0), (.1, .02), (.16, .055)])
        elif M == 'frown': q([(-.17, -.055), (-.09, .012), (0, .032), (.09, .012), (.17, -.055)])
        elif M == 'pout': q([(-.10, -.035), (-.05, .02), (0, .032), (.05, .02), (.10, -.035)], .028); s.stroke('Mouth crease', [(mx-.06, mz-.105), (mx, mz-.095), (mx+.06, mz-.105)], .013, s.BLUSH, .008)
        elif M == 'wobble': q([(-.18, -.03), (-.12, .02), (-.06, -.02), (0, .022), (.06, -.02), (.12, .02), (.18, -.03)])
        elif M == 'grit':
            W_, h_ = .23, .095*mo; P = circ(mx, mz, W_, h_, 44, 4); s.fill('Mouth back', circ(mx, mz, W_+.024, h_+.024, 44, 4), s.MOUTH, .010, dome=.006); s.fill('Teeth', P, s.TEETH, .022, dome=.006)
            s.stroke('Teeth line', [(mx-W_*.95, mz), (mx, mz), (mx+W_*.95, mz)], .0085, s.MOUTH, .032, .8); [s.stroke('Teeth line', [(mx+x, mz-h_*.9), (mx+x, mz), (mx+x, mz+h_*.9)], .0075, s.MOUTH, .032, .8) for x in (-.115, 0, .115)]
        elif M in ('open', 'grin', 'o', 'shout'):
            w_, u_, d_ = dict(open=(.21, .05, .22), grin=(.27, .045, .19), o=(.085, .10, .10), shout=(.23, .13, .20))[M]; d_ *= mo; u_ *= (mo if M in ('o', 'shout') else 1); P = []
            for t in np.linspace(0, 2*pi, 52, endpoint=False):
                cx, sz_ = math.cos(t), math.sin(t); x_ = w_*np.sign(cx)*abs(cx)**(.72 if M != 'o' else 1); z_ = (u_*(1 if M in ('o', 'shout') else (cx*cx)) if sz_ > 0 else d_*sz_*-1*-1)*(abs(sz_)**.8 if sz_ > 0 and M in ('o', 'shout') else 1)
                if M in ('open', 'grin') and sz_ > 0: z_ = u_*cx*cx
                elif sz_ <= 0: z_ = -d_*abs(sz_)**.85+(u_*cx*cx if M in ('open', 'grin') else 0)
                P.append((mx+x_, mz+z_))
            s.fill('Mouth', P, s.MOUTH, .012, dome=.004); c0 = np.array(P).mean(0)
            if M != 'o':
                yb = mz-d_; top = [(x, z) for x, z in P if z < mz-d_*.55]
                if len(top) > 4: tg = [(mx+(x-mx)*.80, max(z, yb)+.030) for x, z in top]; s.fill('Tongue', tg, s.TONGUE, .022, 4, .008)
                xs = np.linspace(-w_*.86, w_*.86, 17); ut = lambda x: (u_*(x/w_)**2 if M in ('open', 'grin') else u_*(1-(abs(x)/w_)**2.8)**.5*.98); hh = min(.055, d_*.4)
                s.fill('Teeth', [(mx+x, mz+ut(x)-.012) for x in xs]+[(mx+x, mz+ut(x)-.012-hh*(1-(abs(x)/w_)**4)) for x in xs[::-1]], s.TEETH, .024, 3, .004)
        if f['blush'] > .3:
            for sd in (-1, 1):
                for i in range(3): x = sd*(.84+.09*i); s.stroke('Blush', [(x-.02, 3.50+s.tick), (x+.02, 3.60+s.tick)], .013*min(1.4, f['blush']+.4), s.BLUSH, .006)
        for e in f['extras']:
            e = (e,) if isinstance(e, str) else e; k = e[1] if len(e) > 1 else 1.
            if e[0] == 'vein':
                for a in range(4):
                    a0 = a*pi/2+.35; R_ = rz(math.degrees(a0)); c = np.array([-.66, 5.06]); k *= 1.1; g = [c+(R_[:2, :2]@np.array(q))*k for q in ((.035, .15), (.04, .06), (.06, .04), (.15, .035))]; s._sticker(g, c, .034*k)
            if e[0] == 'tear':
                for sd in ((-1, 1) if len(e) < 3 else (e[2],)): c = s.on(sd*.80, 3.90-.0*k, .03); s._fadd('Tear', mapv(ell((0, 0, 0), (.055*k, .035*k, .055*k)), lambda p: c+np.array([p[0]*(1-.8*max(0, p[2])/(.055*k+1e-6)*.6), p[1], p[2]*(1.9 if p[2] > 0 else 1)])), s.TEAR)
            if e[0] == 'sweat': c = s.on(1.0, 4.82, .05)+np.array([0, 0, -.10*(e[2] if len(e) > 2 else 0)]); s._fadd('Sweat', mapv(ell((0, 0, 0), (.075*k, .045*k, .075*k)), lambda p: c+np.array([p[0]*(1-.5*max(0, p[2])/(.075*k)), p[1], p[2]*(2. if p[2] > 0 else 1)])), s.TEAR)
            if e[0] == 'steam':                            # ('steam', size, progress 0..1): puffs out of both ears
                g = e[2] if len(e) > 2 else .5
                for sd in (-1, 1):
                    c = np.array([sd*(1.95+.55*g), .05, 3.95+.30*g]); r = .20*k*(.55+.6*g)*(1 if g < .7 else max(.05, (1-g)/.3)); s._fadd('Steam', blob([ell(c, (r, r, r)), ell(c+[sd*r*.9, 0, r*.35], (r*.8,)*3), ell(c+[-sd*r*.75, 0, -r*.2], (r*.62,)*3), ell(c+[sd*r*.2, 0, r*.8], (r*.66,)*3)], .022, 12), s.STEAM)
            if e[0] == 'note' : pass
    # ---------- stage
    def _stage(s, yaw=17, tgt=(0, 0, 3.08), dist=30, lens=130):
        S = s.S; cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); S.collection.objects.link(cam); S.camera = cam; s.cam = cam; s.camera(yaw, tgt, dist, lens)
        me = bpy.data.meshes.new('Floor'); me.from_pydata([(-14, -14, 0), (14, -14, 0), (14, 14, 0), (-14, 14, 0)], [], [(0, 1, 2, 3)]); fl = bpy.data.objects.new('Floor', me); S.collection.objects.link(fl); fl.is_shadow_catcher = True; s.floor = fl
        def area(n, loc, pw, size, col):
            l = bpy.data.lights.new(n, 'AREA'); l.energy = pw; l.size = size; l.color = col; o = bpy.data.objects.new(n, l); S.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector((0, 0, 3.2))-o.location).to_track_quat('-Z', 'Y').to_euler()
        area('Key', (-4.5, -7.5, 9.5), 1380, 7, (1, .95, .89)); area('Fill', (7, -7, 3.5), 230, 7, (.86, .92, 1)); area('Rim', (5.5, 6.5, 7.5), 800, 3, (.80, .90, 1)); area('Rim left', (-6, 5, 4.5), 200, 3, (1, .86, .80))
        area('Floor light', (-.5, -.9, 13), 700, 6, (1, 1, 1)); area('Floor fill', (0, -1, 12), 1300, 8, (1, 1, 1)); bpy.data.objects['Floor fill'].data.use_shadow = False; fo = bpy.data.collections.new('Only floor'); fo.objects.link(fl); 
        for q in ('Floor light', 'Floor fill'): bpy.data.objects[q].light_linking.receiver_collection = fo
        ex = bpy.data.collections.new('No floor'); ex.objects.link(fl); ex.collection_objects[0].light_linking.link_state = 'EXCLUDE'
        for q in ('Key', 'Fill', 'Rim', 'Rim left'): bpy.data.objects[q].light_linking.receiver_collection = ex
        w = bpy.data.worlds.new('World'); S.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = lin('F6DCD8'); b.inputs[1].default_value = .42
        S.render.engine = 'CYCLES'; S.cycles.use_denoising = True; S.view_settings.view_transform = 'Standard'; S.render.film_transparent = True; S.render.use_persistent_data = False; S.cycles.max_bounces = 5; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False
    def camera(s, yaw=17, tgt=(0, 0, 3.08), dist=30, lens=130, up=.10):
        "yaw: 0 = straight on, + sees his left side, 90 = side, 180 = back"
        a = rad(yaw); d = Vector((math.sin(a), -math.cos(a), up)).normalized(); t = Vector(tgt); s.cam.location = t+d*dist; s.cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.cam.data.lens = lens
    def render(s, path, res=(360, 420), samples=16, bg='F8C1BF'):
        "bg=None keeps transparency"
        S = s.S; S.render.resolution_x, S.render.resolution_y = res; S.cycles.samples = samples; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)
        if bg:
            from PIL import Image
            i = Image.open(path).convert('RGBA'); b = Image.new('RGBA', i.size, '#'+bg); b.alpha_composite(i); b.convert('RGB').save(path)

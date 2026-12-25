"""desk.py: the chibi at a desk with an "&" laptop, for the portfolio home page (2D toon look, see-through frames).
   c = desk(outfit); c.pose(P); dshot(c, path)"""
from toon import *
TOP = 1.72
TOON = not os.environ.get('REAL3D'); Char.SHARP = float(os.environ.get('SHARP', 0 if TOON else 1))
LAP = np.array([0, -1.24, TOP]); LW, LD, LH = .84, .60, 1.02          # desk height, laptop place, half width, half depth, lid height
PCOL = {'Desk': ('E9DFCF', 'B9A9A4'), 'Lap': ('DDE3DC', 'A9B3B4'), 'Lid': ('DDE3DC', 'C3CCC8'), 'Keys': ('4A4954', '34333D'), 'Screen': ('BFE8C6', 'BFE8C6'), 'Amp': ('2F6B47', '2F6B47')}
def slab(hx, hy, z0, z1, r=.12, n=9):
    "a flat box with round corners, seen from above"
    P = [(sx*(hx-r)+r*math.cos(a), sy*(hy-r)+r*math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in (rad(a0+90*i/(n-1)) for i in range(n))]; m = len(P)
    V = [(x, y, z0) for x, y in P]+[(x, y, z1) for x, y in P]; return V, [tuple(range(m-1, -1, -1)), tuple(range(m, 2*m))]+[(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)]
REAL = {'Desk': ('D9C3A0', .55, 0), 'Lap': ('C9CFCB', .35, .55), 'Lid': ('C9CFCB', .35, .55), 'Keys': ('2A2A30', .6, 0), 'Screen': ('BFE8C6', .4, 0), 'Amp': ('0C3A20', .45, 0)}
def pmat(k):
    if not TOON:
        m = bpy.data.materials.new('P '+k); m.use_nodes = True; I = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs; h, r, mt = REAL[k]; I['Base Color'].default_value = lin(h); I['Roughness'].default_value = r; I['Metallic'].default_value = mt
        if k == 'Screen': I['Emission Color'].default_value = lin(h); I['Emission Strength'].default_value = .8
        return m
    m = bpy.data.materials.new('P '+k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; K = nt.links.new; g = N('ShaderNodeNewGeometry'); d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = LIGHT; K(g.outputs['Normal'], d.inputs[0])
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; r = N('ShaderNodeMath'); r.operation = 'GREATER_THAN'; r.inputs[1].default_value = .45; K(d.outputs['Value'], r.inputs[0]); K(r.outputs[0], x.inputs[0]); x.inputs[6].default_value = lin(PCOL[k][1]); x.inputs[7].default_value = lin(PCOL[k][0])
    e = N('ShaderNodeEmission'); K(x.outputs[2], e.inputs[0]); K(e.outputs[0], N('ShaderNodeOutputMaterial').inputs[0]); return m
def prop(c, name, mesh, k, ink=.030, M=None):
    V, F = mesh[:2]; me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(pmat(k)); TOON and me.materials.append(bpy.data.materials['Ink']); o = bpy.data.objects.new(name, me); c.S.collection.objects.link(o)
    if not TOON: q = o.modifiers.new('Bevel', 'BEVEL'); q.width = .035 if name == 'Desk' else .016; q.segments = 3; q.limit_method = 'ANGLE'; me.shade_smooth()
    elif ink: q = o.modifiers.new('Ink', 'SOLIDIFY'); q.thickness = ink; q.offset = 1; q.use_flip_normals = True; q.use_rim = False; q.material_offset = 1; q.use_even_offset = True
    if M is not None: o.matrix_world = M
    return o
def desk(outfit='grey_hoodie', open_=112, yaw=0, wide=2.75):
    c = Char(importlib.import_module(outfit).build); c.props = {}; c.armink = []; toon(c) if TOON else setattr(c.floor, 'hide_render', True)
    for p in c.parts:
        if p['name'].startswith(('Pants', 'Shoe', 'Toe', 'Lace', 'Sole', 'Sock')) or any(sp[:3] in ('leg', 'foo') for _, sp in p['segs']): p['o'].hide_render = True
    from mathutils import Matrix
    base = Matrix.Translation(Vector(LAP+[0, 0, .035]))@Matrix.Rotation(rad(yaw), 4, 'Z'); P = c.props
    P['desk'] = prop(c, 'Desk', slab(wide, 1.30, TOP-.17, TOP, .16), 'Desk', M=Matrix.Translation((0, -1.25, 0)))
    P['base'] = prop(c, 'Lap base', slab(LW, LD, .012, .09, .10), 'Lap', M=base); P['keys'] = prop(c, 'Lap keys', slab(LW-.12, .27, .088, .097, .04), 'Keys', 0, M=base@Matrix.Translation((0, -.17, 0)))
    P['pad'] = prop(c, 'Lap pad', slab(.24, .13, .088, .096, .03), 'Lid', 0, M=base@Matrix.Translation((0, .36, 0)))
    lid = base; c.lapbase = base                       # lid: y runs from the hinge to its top edge, z = the outside
    P['lid'] = prop(c, 'Lap lid', [np.array(slab(LW, LH/2, -.035, .035, .10)[0])+[0, LH/2, 0], slab(LW, LH/2, -.035, .035, .10)[1]], 'Lid', M=lid)
    P['screen'] = prop(c, 'Lap screen', [np.array(slab(LW-.07, LH/2-.07, -.045, -.036, .05)[0])+[0, LH/2, 0], slab(LW-.07, LH/2-.07, -.045, -.036, .05)[1]], 'Screen', 0, M=lid)
    cu = bpy.data.curves.new('Amp', 'FONT'); cu.body = '&'; cu.size = .92; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .004; f = os.environ.get('AMPFONT', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'); cu.font = bpy.data.fonts.load(f); cu.materials.append(pmat('Amp'))
    o = bpy.data.objects.new('Amp', cu); c.S.collection.objects.link(o); o.matrix_world = lid@Matrix.Translation((0, LH/2, .043)); P['amp'] = o
    h = bpy.data.materials.new('Hold'); h.use_nodes = True; q = h.node_tree; q.nodes.clear(); q.links.new(q.nodes.new('ShaderNodeHoldout').outputs[0], q.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    V, F = slab(wide+.6, 1.28, -6, TOP-.215, .1); me = bpy.data.meshes.new('Hold'); me.from_pydata([tuple(np.array(v)+[0, -1.25, 0]) for v in V], [], F); me.materials.append(h); o = bpy.data.objects.new('Hold', me); c.S.collection.objects.link(o)
    setlid(c, open_); return c
def setlid(c, a):
    "open the lid to a degrees; it stands on the far edge and leans away from him"
    from mathutils import Matrix
    M = c.lapbase@Matrix.Translation((0, -LD+.03, .075))@Matrix.Rotation(rad(180-a), 4, 'X')
    c.props['lid'].matrix_world = c.props['screen'].matrix_world = M; c.props['amp'].matrix_world = M@Matrix.Translation((0, LH/2, .043))
CAM = dict(yaw=18, tgt=(.02, -.4, 3.40), lens=144, up=.13)
def dshot(c, path, res=(720, 720), samples=24, bg=None, cam=CAM):
    setlid(c, c.P.get('lid', 112)); c.camera(**cam); TOON and aim(c)
    for o in c.armink: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    c.armink = []; c.render(path, res, samples, bg)

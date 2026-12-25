"""kit.py: small modelling helpers shared by the room and the street. Units: the chibi is about 6 tall and faces -Y."""
import sys, os, math, importlib, random
SRC = os.environ.get('CHIBI', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'character')); HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [SRC, SRC+'/outfits', SRC+'/clips']
from common import *; Char.SHARP = 1.
import bmesh
from mathutils import Matrix, Euler
MATS = {}
class At:
    "with At(x, y, z, turn): everything made inside is placed relative to that point"
    M = Matrix.Identity(4)
    def __init__(s, x=0, y=0, z=0, turn=0, tilt=0, roll=0, k=1): s.m = Matrix.Translation((x, y, z))@Euler((rad(tilt), rad(roll), rad(turn)), 'XYZ').to_matrix().to_4x4()@Matrix.Scale(k, 4)
    def __enter__(s): s.o = At.M; At.M = At.M@s.m
    def __exit__(s, *a): At.M = s.o
def mt(col, rough=.6, metal=0, emit=0, coat=0, bump=0, alpha=1, trans=0):
    k = (col, rough, metal, emit, coat, bump, alpha, trans)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new('k'+col); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); I = b.inputs
    I['Base Color'].default_value = lin(col); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Specular IOR Level'].default_value = .35; I['Alpha'].default_value = alpha; I['Transmission Weight'].default_value = trans
    if emit: I['Emission Color'].default_value = lin(col); I['Emission Strength'].default_value = emit
    if bump:
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bump; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25; bp.inputs['Distance'].default_value = .03; g = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'], t.inputs[0]); nt.links.new(t.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], I['Normal'])
    MATS[k] = m; return m
def img(path, emit=0, rough=.5):
    k = ('img', path, emit)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new('img'); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.extension = 'EXTEND'; b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Base Color'].default_value = (0, 0, 0, 1); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    else: nt.links.new(t.outputs[0], b.inputs['Base Color'])
    MATS[k] = m; return m
def put(me, m, bev=0, smooth_=True, M=None):
    o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); o.matrix_world = At.M@(M or Matrix.Identity(4))
    if smooth_: me.shade_smooth()
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 3; q.limit_method = 'ANGLE'; q.angle_limit = rad(35); q.harden_normals = True
    return o
def box(c, s, m, bev=.05, rot=(0, 0, 0)):
    "centre, full size"
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=s, verts=bm.verts); me = bpy.data.meshes.new('box'); bm.to_mesh(me); bm.free()
    return put(me, m, min(bev, min(s)*.45), True, Matrix.Translation(c)@Euler([rad(a) for a in rot]).to_matrix().to_4x4())
def cyl(c, r, h, m, r2=None, bev=.03, rot=(0, 0, 0), n=40):
    "centre, radius, height along z before rot"
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h); me = bpy.data.meshes.new('cyl'); bm.to_mesh(me); bm.free()
    return put(me, m, min(bev, h*.45), True, Matrix.Translation(c)@Euler([rad(a) for a in rot]).to_matrix().to_4x4())
def ball(c, r, m, s=(1, 1, 1), rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=r); me = bpy.data.meshes.new('ball'); bm.to_mesh(me); bm.free()
    return put(me, m, 0, True, Matrix.Translation(c)@Euler([rad(a) for a in rot]).to_matrix().to_4x4()@Matrix.Diagonal((*s, 1)))
def soft(c, s, m, p=3.2, rot=(0, 0, 0)):
    "a cushion: superellipsoid"
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=14, use_grid_fill=True)
    for v in bm.verts: q = v.co; k = (abs(q.x)**p+abs(q.y)**p+abs(q.z)**p)**(-1/p); v.co = Vector((q.x*k*s[0]/2, q.y*k*s[1]/2, q.z*k*s[2]/2))
    me = bpy.data.meshes.new('soft'); bm.to_mesh(me); bm.free(); return put(me, m, 0, True, Matrix.Translation(c)@Euler([rad(a) for a in rot]).to_matrix().to_4x4())
def pipe(P, r, m, res=10):
    "a smooth tube through points"
    cu = bpy.data.curves.new('pipe', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.use_fill_caps = True; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(P)-1); cu.resolution_u = res
    for b, p in zip(sp.bezier_points, P): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    cu.materials.append(m); o = bpy.data.objects.new('pipe', cu); bpy.context.scene.collection.objects.link(o); o.matrix_world = At.M; return o
def rod(a, b, r, m): d = Vector(b)-Vector(a); q = cyl((0, 0, 0), r, d.length, m, bev=.01, n=20); q.matrix_world = At.M@Matrix.Translation((Vector(a)+Vector(b))/2)@d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); return q
def word(t, c, size, m, depth=.05, align='CENTER', rot=(90, 0, 0), font='archivo.ttf', track=1., bev=.0):
    "text that faces -Y by default"
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = depth; cu.bevel_depth = bev; cu.space_character = track; cu.font = bpy.data.fonts.load(font if font[0] == '/' else HERE+'/'+font, check_existing=True); cu.materials.append(m)
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); o.matrix_world = At.M@Matrix.Translation(c)@Euler([rad(a) for a in rot]).to_matrix().to_4x4(); return o
def pic(c, w, h, m, rot=(90, 0, 0)):
    me = bpy.data.meshes.new('pic'); me.from_pydata([(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for l, q in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = q
    return put(me, m, 0, False, Matrix.Translation(c)@Euler([rad(a) for a in rot]).to_matrix().to_4x4())
def poly(P, y, th, m, bev=.03):
    "a flat shape in the x-z plane, th thick towards -y"
    n = len(P); V = [(x, y, z) for x, z in P]+[(x, y-th, z) for x, z in P]; F = [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    me = bpy.data.meshes.new('poly'); me.from_pydata(V, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return put(me, m, bev, True)
def light(kind, loc, tgt, pw, size=2, col='FFFFFF', size_y=None, spread=None):
    l = bpy.data.lights.new('L', kind); l.energy = pw; l.color = lin(col)[:3]
    if kind == 'AREA':
        l.size = size
        if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
        if spread: l.spread = rad(spread)
    elif kind == 'SUN': l.angle = rad(size)
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = At.M@Vector(loc)
    if tgt is not None: o.rotation_euler = (At.M@Vector(tgt)-o.location).to_track_quat('-Z', 'Y').to_euler()
    return o
def person(outfit, pose, x=0, y=0, turn=0, legs=True):
    "build and pose the chibi, drop the studio, then move him into the set"
    c = Char(importlib.import_module(outfit).build); c.pose(pose)
    keep = {p['o'] for p in c.parts}|{o for o, _ in c.facebits}; h = bpy.data.objects.new('Rafeeq', None); c.S.collection.objects.link(h)
    for o in list(bpy.data.objects):
        if o in keep: o.parent = h
        elif o is not h: bpy.data.objects.remove(o)
    h.location = (x, y, 0); h.rotation_euler = (0, 0, rad(turn)); c.handle = h; return c
def world(col, k): S = bpy.context.scene; w = S.world or bpy.data.worlds.new('W'); S.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = lin(col); b.inputs[1].default_value = k
def shoot(path, loc, tgt, lens, res=(1600, 900), pct=50, samples=16, marks=None, shift=(0, 0)):
    import json; from bpy_extras.object_utils import world_to_camera_view as wv
    S = bpy.context.scene; cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); S.collection.objects.link(cam); S.camera = cam; cd.lens = lens; cd.shift_x, cd.shift_y = shift; cam.location = loc; cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cd.clip_end = 500
    R = S.render; R.engine = 'CYCLES'; C = S.cycles; C.samples = samples; C.use_denoising = True; C.use_adaptive_sampling = True; C.max_bounces = 6; C.caustics_reflective = C.caustics_refractive = False; C.sample_clamp_indirect = 4; R.film_transparent = False
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Base Contrast'; S.view_settings.exposure = .3; R.resolution_x, R.resolution_y = res; R.resolution_percentage = pct; R.image_settings.file_format = 'PNG'; R.image_settings.color_mode = 'RGB'; R.filepath = os.path.abspath(path)
    bpy.context.view_layer.update()
    if marks: json.dump({k: [round(v, 4) for v in (lambda q: (q.x, 1-q.y))(wv(S, cam, Vector(p)))] for k, p in marks.items()}, open(path[:-4]+'.json', 'w'))
    bpy.ops.render.render(write_still=True)

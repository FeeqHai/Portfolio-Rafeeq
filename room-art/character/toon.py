"""toon.py: the 2D look Rafeeq picked (rafeeq-2d-sweater): flat colour, one hard shadow edge, blobs of shine in the hair, ink hull outline.
   c = Char(outfit); toon(c); c.pose(P); shot(c, path)"""
import sys, os, importlib; _R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_R, _R+'/outfits', _R+'/clips']
from common import *
from PIL import Image, ImageDraw
LIGHT = unit(np.array([-.10, -.62, .78])); HALF = unit(np.array([.24, -.50, .83])); INK = '15101A'
FLAT = ('Mouth red', 'Mouth deep', 'Brow', 'Face lines', 'Mouth', 'Teeth', 'Tongue', 'Eye brown', 'White', 'Blush', 'Vein', 'Tear', 'Glasses', 'Hoodie thread', 'Drawcord', 'Cord tip')
NOLINE = ('Hoodie stitch', 'Pocket stitch', 'Hood stitch', 'Pocket opening', 'Drawstring', 'Eyelet', 'Lace', 'Panel', 'Toe bumper', 'Heel patch', 'Glasses', 'Hood lining', 'Zip', 'Neck rib', 'Thigh')
COL = {'Hair': ('433A47', '2A2439'), 'Hoodie grey': ('9B9CA3', '74738E'), 'Hoodie rib': ('8E8F97', '6A6985'), 'Hood lining': ('5E5E6B', '4A495C'), 'Joggers black': ('34333D', '1F1D2B'), 'Joggers rib': ('2C2B35', '1A1826'), 'Tee white': ('F1EDE6', 'BDB5CC'), 'Sneaker white': ('F6F4F0', 'B9B4D0'), 'Sneaker sole': ('E6E2DC', 'A8A2C2'), 'Sneaker grey': ('C9C6CC', '9C97B4')}
def tone(h): r = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; return '%02X%02X%02X' % tuple(int(255*min(1, v*k)) for v, k in zip(r, (.72, .68, .82)))
def toon(c, line=.030):
    S = c.S; c.headvec = []; c.pitvec = []
    def pits(nt, g):
        "1 close to the two armpits, where sleeve and body melt together and the outline and shadow break into scraps"
        N = nt.nodes.new; K = nt.links.new; last = None
        for n in 'LR':
            d = N('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; K(g.outputs['Position'], d.inputs[0]); c.pitvec.append((d, n)); r = N('ShaderNodeMapRange'); r.clamp = True; K(d.outputs['Value'], r.inputs[0])
            for i, q in ((1, .22), (2, .34), (3, 1), (4, 0)): r.inputs[i].default_value = q
            if last: m = N('ShaderNodeMath'); m.operation = 'MAXIMUM'; K(last, m.inputs[0]); K(r.outputs[0], m.inputs[1]); last = m.outputs[0]
            else: last = r.outputs[0]
        return last
    def setup(name, m):
        nt = m.node_tree; N = nt.nodes.new; K = nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].is_linked else None; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); em = N('ShaderNodeEmission')
        def rgb(h): q = N('ShaderNodeRGB'); q.outputs[0].default_value = lin(h); return q.outputs[0]
        raw = '%02X%02X%02X' % tuple(int(round(255*(12.92*v if v < .0031308 else 1.055*v**(1/2.4)-.055))) for v in m.diffuse_color[:3]); lit, dark = COL.get(name, (raw, tone(raw)))
        if name in FLAT: K(rgb(raw), em.inputs[0])
        else:
            g = N('ShaderNodeNewGeometry')
            def step(v, t, w):
                d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; K(g.outputs['Normal'], d.inputs[0]); d.inputs[1].default_value = v; r = N('ShaderNodeMapRange'); r.clamp = True; 
                if name in ('Skin', 'Hair'): K(d.outputs['Value'], r.inputs[0])
                else: a_ = N('ShaderNodeMath'); a_.operation = 'ADD'; K(d.outputs['Value'], a_.inputs[0]); K(pits(nt, g), a_.inputs[1]); K(a_.outputs[0], r.inputs[0])
                for i, q in ((1, t-w), (2, t+w), (3, 0), (4, 1)): r.inputs[i].default_value = q
                if name in ('Skin', 'Hair'): c.headvec.append((d, np.array(v)))
                return r.outputs[0]
            def mix(f, a, b_, bl='MIX'):
                x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = bl
                if isinstance(f, float): x.inputs[0].default_value = f
                else: K(f, x.inputs[0])
                K(a, x.inputs[6]); K(b_, x.inputs[7]); return x.outputs[2]
            A = src or rgb(lit); D = mix(1., src, rgb('C8A3A6'), 'MULTIPLY') if src else rgb(dark); thr = -.06 if name == 'Skin' else .22 if name == 'Hair' else .12; q = mix(step(LIGHT, thr, .010), D, A)
            if name == 'Hair': q = mix(step(HALF, .955, .005), q, rgb('756B82'))
            K(q, em.inputs[0])
        K(em.outputs[0], out.inputs[0])
    c.inkflat = bpy.data.materials.new('Ink flat'); c.inkflat.use_nodes = True; q = c.inkflat.node_tree; q.nodes.clear(); e = q.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = lin(INK); q.links.new(e.outputs[0], q.nodes.new('ShaderNodeOutputMaterial').inputs[0]); c.armink = []; c.tick = .10
    c.BROW = c.mat('Brow', '231C2A'); c.face_state = None      # face pieces are cached: rebuild them with the new brow colour
    for k, m in list(c.mats.items()): setup(k, m)
    ink = bpy.data.materials.new('Ink'); ink.use_nodes = True; nt = ink.node_tree; nt.nodes.clear(); N = nt.nodes.new; K = nt.links.new; g = N('ShaderNodeNewGeometry'); e = N('ShaderNodeEmission'); e.inputs[0].default_value = lin(INK); t = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); o_ = N('ShaderNodeOutputMaterial'); m_ = N('ShaderNodeMath'); m_.operation = 'MAXIMUM'; K(g.outputs['Backfacing'], m_.inputs[0]); K(pits(nt, g), m_.inputs[1]); K(m_.outputs[0], mx.inputs[0]); K(e.outputs[0], mx.inputs[1]); K(t.outputs[0], mx.inputs[2]); K(mx.outputs[0], o_.inputs[0])
    for p in c.parts:
        nm = p['name']
        if nm.startswith(NOLINE): continue
        o = p['o']; k = len(o.data.materials); o.data.materials.append(ink); nm == 'Hood' and o.modifiers.new('Weld', 'WELD'); q = o.modifiers.new('Ink', 'SOLIDIFY'); q.thickness = line*(.85 if nm.startswith('Hair') else 1); q.offset = 1; q.use_flip_normals = True; q.use_rim = False; q.material_offset = k; q.use_quality_normals = True
    for o in list(S.objects):
        if o.type == 'LIGHT' or o is c.floor: o.hide_render = True
    S.cycles.use_denoising = False; S.cycles.transparent_max_bounces = 48; S.cycles.max_bounces = 1; S.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
def infront(c, n):
    "is this the arm nearer the camera"
    return (c.L['arm.'+n][0][0]-c.L['arm.'+'RL'['LR'.index(n)]][0][0])@np.array(c.cam.matrix_world.to_3x3())[:, 2] > 0
def armlines(c, a=.40, b=1.24, w=.019):
    """hanging arms lie flush against the body, so the hull gives no line there. This inks the inner edge of each sleeve as the camera sees it,
    from the cuff up to a thin end at the armpit"""
    for o in c.armink: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    c.armink = []; M = np.array(c.cam.matrix_world.to_3x3()); right, back = M[:, 0], M[:, 2]
    def co(p): me = p['o'].data; V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); return V.reshape(-1, 3)
    B = next((co(p) for p in c.parts if p['name'] in ('Hoodie', 'Jacket')), None)
    for n in 'LR':
        p = next((p for p in c.parts if p['name'] == 'Sleeve.'+n), None)
        if p is None or c.handk[n] == 'pocket': continue
        V = co(p).reshape(-1, 36, 3); s = p['V'][::36, 2]; J = np.where((s >= a) & (s <= b))[0]; sg = np.sign((c.tmap(np.array([[0, 0, 2.2]]))[0]-V[J].mean((0, 1)))@right)
        L = np.array([V[j][(V[j]@right*sg).argmax()] for j in J])
        if B is not None and not infront(c, n):                    # this arm is on the far side: the line is the edge of the body over it
            E = []
            for q in L: k = B[np.abs(B[:, 2]-q[2]) < .05]; E += [k[(k@right*-sg).argmax()]] if len(k) else []
            if len(E) < 6: continue
            L = np.array(E); sg = -sg
        for _ in range(2): q = np.pad(L, ((2, 2), (0, 0)), 'edge'); L = (q[:-4]+2*q[1:-3]+3*q[2:-2]+2*q[3:-1]+q[4:])/9
        L = L+right*sg*w*.6+back*(.10 if infront(c, n) else .30)
        Vt, F, _ = tube(L, w, w, tuple(back), n=60, nu=10, prof=lambda v: min(1, .12+1.5*v)); me = bpy.data.meshes.new('Arm ink'); me.from_pydata([tuple(v) for v in Vt], [], F); me.materials.append(c.inkflat); o = bpy.data.objects.new('Arm ink', me); c.S.collection.objects.link(o); c.armink.append(o)
def aim(c, k=.65):
    "the light follows the head most of the way, so the shadow on the face keeps its shape"
    R = c.hR/np.linalg.norm(c.hR, axis=0); M = np.eye(3)*(1-k)+R*k
    for d, v in c.headvec: d.inputs[1].default_value = unit(M@v)
    for d, n in c.pitvec:
        C = c.L['arm.'+n][0]; q = C[int(.40*(len(C)-1))]; o = np.array([-np.sign(q[0]), -.75, 0]); d.inputs[1].default_value = q+o*.24+(99 if c.handk[n] == 'pocket' and infront(c, n) else 0)      # with a hand in the pocket the arm needs its own line
def shot(c, path, res=(720, 840), samples=24, bg='F8C1BF', shadow='E79C9B'):
    aim(c); armlines(c); c.render(path, res, samples, None); i = Image.open(path).convert('RGBA'); w, h = res; f = max(res)*c.cam.data.lens/36/30; o = [c.L['foot.'+n][0] for n in 'LR']; a = (o[0]+o[1])/2
    from bpy_extras.object_utils import world_to_camera_view as wc
    q = wc(c.S, c.cam, Vector((a[0], a[1]-.1, 0))); x, y = q.x*w, (1-q.y)*h+.02*h; k = 4; s = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(s).ellipse([(x-1.15*f)*k, (y-.19*f)*k, (x+1.15*f)*k, (y+.19*f)*k], fill=255); s = s.resize((w, h), Image.LANCZOS)
    b = Image.new('RGBA', (w, h), '#'+shadow); b.putalpha(s); b.alpha_composite(i); b.save(path)
    if bg: z = Image.new('RGBA', (w, h), '#'+bg); z.alpha_composite(b); z.convert('RGB').save(path)
import os; RES = (1080, 1260) if os.environ.get('BIG') else (720, 840)
if __name__ == '__main__':
    out, outfit, cl, *F = sys.argv[1:]; c = Char(importlib.import_module(outfit).build); toon(c); clip = importlib.import_module(cl)
    for f in F: c.pose(clip.pose(float(f)) if cl != 'idle' else IDLE); shot(c, f'{out}_{f}.png', RES)

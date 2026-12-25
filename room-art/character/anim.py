"""Run a clip:  ../venv/bin/python anim.py <clip> <outfit> <outdir> [--draft|--mid|--final] [--frames 0,10,24] [--audit] [--yaw 17]
A clip file (clips/<name>.py) has:  N = loop length in frames at 18 fps;  EXPOSE = [0,2,4,...] start frame of each held pose (first is 0);  def pose(f): return dict (f may be fractional; f=N must equal f=0)."""
import sys, os, json, importlib, time, subprocess
_R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_R, _R+'/outfits', _R+'/clips']
from chibi import *
FPS = 18
def ease(t, k='io'):
    t = min(1, max(0, t))
    if k == 'io': return t*t*(3-2*t)
    if k == 'out': return 1-(1-t)**3
    if k == 'in': return t**3
    if k == 'snap': return float(np.interp(t, [0, .2, .45, .62, .8, 1], [0, .15, .85, 1.12, .97, 1]))       # overshoots, settles
    if k == 'lin': return t
def blend(a, b, t):
    "mix two pose dicts. Numbers and tuples mix, words (hand, sp, eyes...) switch at the middle. `face` switches whole"
    out = {}
    for k in {**a, **b}:
        d = REST.get(k); x = a.get(k, d); y = b.get(k, d)
        if k == 'face': out[k] = y if t >= .5 else x
        elif isinstance(d, dict):
            x, y = {**d, **x}, {**d, **y}; out[k] = {q: _m(x[q], y[q], t) for q in y}
        else: out[k] = _m(x, y, t)
    return out
def _m(x, y, t):
    if isinstance(x, str) or isinstance(y, str): return y if t >= .5 else x
    if isinstance(x, (tuple, list)): return tuple(_m(p, q, t) for p, q in zip(x, y))
    return x+(y-x)*t
def keys(K, f):
    "K = [(frame, pose, ease into this key)], sorted; last frame = N with the same pose as frame 0"
    for (f0, p0, _), (f1, p1, e) in zip(K, K[1:]):
        if f0 <= f <= f1: return blend(p0, p1, ease((f-f0)/(f1-f0), e))
    return K[-1][1]
class Lag:
    "springs that make hair, hems and cords trail behind the body, looped until they repeat"
    P = dict(hair=(np.array([0, .75, 3.7]), 'h', 95, 9.5, .62), crown=(np.array([0, 0, 6.1]), 'h', 150, 11, .40), hem=(np.array([0, -.3, 1.3]), 't', 130, 12, .50), chest=(np.array([0, -.6, 2.3]), 't', 170, 14, .35))
    def __init__(s, c, clip):
        sub = 4; dt = 1/FPS/sub; n = clip.N*sub; tr = {k: [] for k in s.P}
        for i in range(n):
            P = {**REST, **clip.pose(i/sub)}; c._spine(P); c._headframe(P)
            for k, (p, m, *_) in s.P.items(): tr[k].append((c.hmap if m == 'h' else c.tmap)(p[None])[0])
        s.sub = sub; s.v = {}
        for k, (_, _, w, d, g) in s.P.items():
            T = np.array(tr[k]); x = T[0].copy(); v = np.zeros(3); rec = np.zeros((n, 3))
            for i in range(n*4): t = T[i % n]; v += (w*(t-x)-d*v)*dt; x = x+v*dt; rec[i % n] = x-t
            L = rec*g; m = np.linalg.norm(L, axis=1, keepdims=True); s.v[k] = L*np.minimum(1, .20/(m+1e-9))
    def at(s, f): i = int(round(f*s.sub)) % len(s.v['hair']); return {k: v[i] for k, v in s.v.items()}
def sheet(paths, out, cols=6, w=240, labels=None):
    from PIL import Image, ImageDraw
    I = [Image.open(p).convert('RGB') for p in paths]; h = int(w*I[0].height/I[0].width); R = -(-len(I)//cols); W = Image.new('RGB', (w*min(cols, len(I)), h*R)); d = ImageDraw.Draw(W)
    for i, im in enumerate(I): W.paste(im.resize((w, h), Image.LANCZOS), (i % cols*w, i//cols*h)); d.text((i % cols*w+6, i//cols*h+5), str(labels[i] if labels else i), fill=(60, 20, 30))
    W.save(out)
def movie(paths, holds, out, bg='F8C1BF', loops=3, dither=True):
    "gif + mp4 from the unique frames and how many 18 fps frames each is held"
    from PIL import Image
    I = [Image.open(p).convert('RGB') for p in paths]
    pal = Image.new('RGB', (I[0].width, I[0].height*min(6, len(I))))
    for j, i in enumerate(np.linspace(0, len(I)-1, min(6, len(I))).astype(int)): pal.paste(I[i], (0, j*I[0].height))
    pal = pal.quantize(255, method=Image.Quantize.MEDIANCUT); Q = [i.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE) for i in I]; t = 0; D = []
    for h in holds: a = round(t*100/FPS); t += h; D.append((round(t*100/FPS)-a)*10)
    Q[0].save(out+'.gif', save_all=True, append_images=Q[1:], duration=D, loop=0, disposal=1)
    with open(out+'.txt', 'w') as fh:
        for _ in range(loops):
            for p, h in zip(paths, holds): fh.write(f"file '{os.path.abspath(p)}'\nduration {h/FPS:.6f}\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', out+'.txt', '-vf', 'fps=18,tpad=stop_mode=clone:stop_duration=1', '-t', f'{loops*sum(holds)/FPS:.6f}', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out+'.mp4'], check=True); os.remove(out+'.txt')
if __name__ == '__main__':
    A = sys.argv; cn, on, od = A[1:4]; clip = importlib.import_module(cn); c = Char(importlib.import_module(on).build); os.makedirs(od, exist_ok=True); yaw = float(A[A.index('--yaw')+1]) if '--yaw' in A else getattr(clip, 'YAW', 17); c.camera(yaw)
    lag = Lag(c, clip); E = list(clip.EXPOSE); assert E[0] == 0 and E[-1] < clip.N and E == sorted(set(E)); hold = [b-a for a, b in zip(E, E[1:]+[clip.N])]
    want = [int(x) for x in A[A.index('--frames')+1].split(',')] if '--frames' in A else E
    res, smp = ((720, 840), 40) if '--final' in A else ((480, 560), 16) if '--mid' in A else ((288, 336), 8); P = []; issues = {}
    for f in want:
        c.lag = lag.at(f); c.pose(clip.pose(f))
        if '--audit' in A:
            import audit; r = audit.check(c)
            if r: issues[f] = r
        if '--norender' in A: continue
        p = f'{od}/f{f:03d}.png'; c.render(p, res, smp, bg=None if '--alpha' in A else 'F8C1BF'); P.append(p)
    if '--audit' in A: import audit; issues.update(audit.motion(c, clip)); print('AUDIT', json.dumps(issues, indent=0) if issues else 'clean')
    if P: sheet(P, f'{od}/sheet.png', labels=want)
    if P and '--frames' not in A and '--alpha' not in A: movie(P, hold, f'{od}/{cn}-{on}')
    print('DONE', cn, on, len(P), 'poses')

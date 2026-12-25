"""toonclip.py <clip> <outfit> <out folder> <part> <parts>: a whole clip in the toon look, with hair and hem lag. Finished frames are skipped"""
from toon import *
cl, outfit, out, i, n = sys.argv[1:4]+[int(v) for v in sys.argv[4:6]]; clip = importlib.import_module(cl); os.makedirs(out, exist_ok=True)
c = Char(importlib.import_module(outfit).build); toon(c); lag = Lag(c, clip); c.camera(getattr(clip, 'YAW', 17))
for f in clip.EXPOSE[i::n]:
    p = f'{out}/p{f:03d}.png'
    if os.path.exists(p): continue
    c.lag = lag.at(f); c.pose(clip.pose(f)); shot(c, p+'.tmp.png', (1080, 1260)); os.rename(p+'.tmp.png', p); print(f, flush=True)

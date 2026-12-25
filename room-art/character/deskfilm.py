"""deskfilm.py <out folder> <size> <samples> <part> <parts> [names]: the desk drawings, see-through. Finished ones are skipped"""
from desk import *; import deskclip as K
out, R, S, i, n = sys.argv[1], *[int(v) for v in sys.argv[2:6]]; os.makedirs(out, exist_ok=True); N = sys.argv[6].split(',') if len(sys.argv) > 6 else list(K.D); c = desk()
for k in N[i::n]:
    p = f'{out}/{k}.png'
    if os.path.exists(p): continue
    c.pose(K.D[k]); dshot(c, p+'.tmp.png', (R, R), S); os.rename(p+'.tmp.png', p)

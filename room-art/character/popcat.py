"""popcat in the toon look: mouth shut / mouth wide open. popcat.py <out> <outfit> [res]"""
from toon import *
out, outfit = sys.argv[1:3]; R = int(sys.argv[3]) if len(sys.argv) > 3 else 540; c = Char(importlib.import_module(outfit).build); toon(c)
G = [(p, p['V']) for p in c.parts if p['name'].startswith('Glasses')]
F = lambda m: dict(eyes='blank', mouth=m, blush=.6)
SHUT = but(IDLE, head=(2, 3, -6), headsq=.985, face=F('omega3')); OPEN = but(IDLE, head=(-5, 5, -9), headsq=1.035, chest=(-2, -7, 3), face=F('pop'))
for n, P in (('shut', SHUT), ('open', OPEN)):
    if len(sys.argv) > 4 and n not in sys.argv[4]: continue
    for p, V in G: p['V'] = V+[0, .08, .45 if n == 'shut' else .55]
    c.pose(P); c.camera(14, tgt=(.03, 0, 4.22), lens=206); aim(c); armlines(c); c.render(f'{out}_{n}.png', (R, R), 24, None); i = Image.open(f'{out}_{n}.png').convert('RGBA'); b = Image.new('RGBA', i.size, '#F8C1BF'); b.alpha_composite(i); b.convert('RGB').save(f'{out}_{n}_p.png')

from desk import *
R = 540; c = Char(importlib.import_module('grey_hoodie').build); c.floor.hide_render = True
G = [(p, p['V']) for p in c.parts if p['name'].startswith('Glasses')]; F = lambda m: dict(eyes='blank', mouth=m, blush=.6)
SHUT = but(IDLE, head=(2, 3, -6), headsq=.985, face=F('omega3')); OPEN = but(IDLE, head=(-5, 5, -9), headsq=1.035, chest=(-2, -7, 3), face=F('pop'))
for n, P in (('shut', SHUT), ('open', OPEN)):
    for p, V in G: p['V'] = V+[0, .08, .45 if n == 'shut' else .55]
    c.pose(P); c.camera(14, tgt=(.03, 0, 4.15), lens=196); c.render(f'{sys.argv[1]}_{n}.png', (R, R), 40, None)

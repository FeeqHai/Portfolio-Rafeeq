"""Angry, 72 f. Annoyed -> simmer (shoulders creep up, one fist then the other) -> tremble -> stomp -> shout with steam -> "hmph" -> idle.
Every body part has its own track, so nothing starts or stops together. The right foot lands wider, then steps home during the huff."""
from common import *
N = 72
EXPOSE = [0, 3, 5, 7, 10, 12, 14, 17, 19, 21, 22, 23, 24, 25, 26, 27, 28, 30, 32, 34, 36, 37, 38, 39, 40, 42, 44, 46, 48, 50, 52, 54, 56, 58, 60, 62, 64, 66, 69]
def step(K, f): return [v for k, v in K if k <= f+1e-6][-1]
I = IDLE; _B = {k: I[k] for k in ('body', 'pelvis', 'chest')}
def B(body, pelvis, chest, squash=1., breath=0.): return dict(body=body, pelvis=pelvis, chest=chest, squash=squash, breath=breath)
IB = B(*_B.values())
BODY = [(0, IB, 'io'), (3, IB, 'io'), (7, B((.05, 0, 0), (-1, 4, 0), (-2, -5, 3), 1.01), 'io'), (10, B((.04, 0, -.02), (1, 3, 0), (2, -4, 3)), 'io'), (14, B((.035, .01, -.04), (2, 2, 0), (4, -3, 4)), 'out'), (19, B((.03, .02, -.07), (3, 2, 0), (7, -2, 4), .98), 'out'),
        (28, B((.02, .02, -.08), (3, 1, 0), (9, -1, 4), .97), 'lin'), (32, B((.17, .02, -.05), (0, 6, 0), (-1, -5, 5), 1.01, .03), 'io'), (36, B((.23, .02, .0), (-4, 9, 0), (-5, -7, 9), 1.05, .05), 'out'), (37, B((.17, 0, -.03), (-1, 6, 0), (4, -4, 7), 1.03), 'lin'),
        (38, B((.06, -.02, -.10), (3, 1, 0), (10, 0, 5), .98), 'lin'), (39, B((-.02, -.03, -.19), (5, -3, 0), (13, 3, 4), .89), 'lin'), (40, B((-.03, -.03, -.17), (4, -4, 0), (10, 4, 5), .92), 'lin'), (42, B((-.02, .02, -.05), (-4, -4, 0), (-6, 5, 7), 1.05), 'io'), (44, B((-.02, .02, -.08), (-3, -4, 0), (-3, 5, 6), 1.0), 'io'),
        (47, B((-.02, .02, -.09), (-2, -4, 0), (1, 4, 5), .97), 'io'), (49, B((-.03, .03, -.05), (-4, -5, 0), (-7, 6, 7), 1.04), 'out'), (54, B((-.02, .03, -.07), (-4, -4, 0), (-8, 5, 6), 1.01), 'io'), (57, B((.04, .02, -.04), (-1, 1, 0), (-4, -2, 2), 1.03, .03), 'io'), (60, B((.14, .01, -.07), (2, 6, 0), (4, -6, 0), .96), 'io'),
        (64, B((.15, .01, -.05), (1, 6, 0), (2, -8, 1), .99), 'io'), (69, B((.06, 0, -.015), (0, 4, 0), (1, -7, 3)), 'io'), (72, IB, 'io')]
HEAD = [(0, I['head'], 'io'), (4, I['head'], 'io'), (8, (-1, 1, 6), 'io'), (12, (3, -2, 8), 'io'), (16, (5, -2, 8), 'out'), (21, (4, 0, 8), 'out'), (29, (5, 0, 8), 'lin'), (33, (4, -7, 6), 'io'), (37, (-3, -9, 4), 'out'), (38, (-2, -6, 6), 'lin'), (39, (1, -2, 8), 'lin'), (40, (4, 0, 9), 'lin'),
        (43, (-7, -5, 9), 'io'), (46, (-4, -4, 9), 'io'), (48, (2, -2, 9), 'io'), (51, (-6, -6, 8), 'out'), (55, (-4, -6, 7), 'io'), (59, (-5, 3, -16), 'io'), (61, (-7, 5, -21), 'out'), (65, (-5, 5, -19), 'io'), (71, (1, 5, -5), 'io'), (72, I['head'], 'io')]
def A(w, shrug=0., pole=ARM['pole'], rot=(0, 0, 0)): return dict(w=w, shrug=shrug, pole=pole, rot=rot)
IL, IR = A(I['armL']['w']), A(I['armR']['w']); OUT = (1, .45, 0)
ARML = [(0, IL, 'io'), (5, IL, 'io'), (9, A((1.10, -.22, 1.30), .04), 'out'), (14, A((1.06, -.28, 1.33), .05), 'io'), (17, A((1.18, -.40, 1.52), .12, OUT), 'out'), (21, A((1.20, -.46, 1.62), .17, OUT), 'out'), (29, A((1.20, -.50, 1.67), .19, OUT), 'lin'), (36, A((1.42, -.52, 2.12), .15, OUT), 'io'), (37, A((1.44, -.34, 1.95), .10, OUT), 'lin'),
        (39, A((1.36, .02, 1.28), .02, OUT), 'in'), (40, A((1.36, .06, 1.26), .0, OUT), 'lin'), (43, A((1.56, -.10, 1.78), .10, OUT), 'io'), (47, A((1.42, -.06, 1.52), .06, OUT), 'io'), (50, A((1.58, -.16, 1.98), .12, OUT), 'out'), (55, A((1.56, -.14, 1.90), .11, OUT), 'lin'), (61, A((1.16, -.18, 1.34), .02), 'io'), (64, A((1.13, -.22, 1.29), .0), 'io'), (70, IL, 'io'), (72, IL, 'io')]
ARMR = [(0, IR, 'io'), (4, IR, 'io'), (8, A((1.15, -.10, 1.26), .03), 'out'), (11, A((1.10, -.18, 1.30), .04), 'io'), (14, A((1.14, -.28, 1.42), .09, OUT), 'out'), (19, A((1.20, -.34, 1.50), .15, OUT), 'out'), (28, A((1.22, -.38, 1.54), .17, OUT), 'lin'), (35, A((1.48, -.24, 1.86), .15, OUT), 'io'), (37, A((1.48, -.18, 1.74), .11, OUT), 'lin'),
        (38, A((1.34, -.06, 1.36), .05, OUT), 'lin'), (39, A((1.28, -.02, 1.24), .0, OUT), 'lin'), (42, A((1.50, .04, 1.56), .08, OUT), 'io'), (46, A((1.38, .0, 1.42), .05, OUT), 'io'), (49, A((1.54, .0, 1.66), .11, OUT), 'out'), (54, A((1.52, .0, 1.62), .09, OUT), 'lin'), (59, A((1.27, -.06, 1.27), .02), 'io'), (63, A((1.24, -.06, 1.26), .0), 'io'), (68, IR, 'io'), (72, IR, 'io')]
FI = {**FOOT, **I['footR']}; FW = {**FOOT, 'p': (.62, -.22, 0), 'yaw': 18}; F_ = lambda p, pitch=0, yaw=14, roll=0.: dict(p=p, pitch=pitch, yaw=yaw, roll=roll)
FEETR = [(0, FI, 'io'), (32, FI, 'io'), (34, F_((.52, -.16, .30), 0), 'io'), (36, F_((.56, -.30, .52), 12, 16), 'out'), (37, F_((.60, -.28, .30), 8, 17), 'lin'), (38, FW, 'lin'), (60, FW, 'io'), (62, F_((.56, -.14, .10), -6, 16), 'io'), (64, FI, 'io'), (72, FI, 'io')]
HANDL = [(0, 'relax'), (17, 'fist'), (64, 'relax')]; HANDR = [(0, 'relax'), (12, 'fist'), (60, 'relax')]
BR = lambda i, o, l: (i, o, l)
FACE = [(0, I['face']), (3, dict(eyes='half', look=(.3, 0), brow=(-.02, .0, -.01), mouth='flat')), (7, dict(eyes='half', look=(.6, 0), brow=(-.05, .05, .02), mouth='flat')), (12, dict(eyes='glare', look=(.5, .1), brow=(-.09, .08, .04), mouth='frown')), (19, dict(eyes='glare', look=(.5, .2), brow=(-.10, .10, .04), mouth='grit', mouth_open=.7, blush=.5)),
        (24, dict(eyes='glare', look=(.5, .2), brow=(-.11, .11, .04), mouth='grit', mouth_open=1., blush=.7, extras=(('vein', .8),))), (32, dict(eyes='squeeze', look=(.3, 0), brow=(-.10, .10, .05), mouth='pout', puff=.8, blush=.8, extras=(('vein', 1.),))), (38, dict(eyes='squeeze', look=(.3, 0), brow=(-.11, .10, .04), mouth='grit', mouth_open=1.1, blush=.8, extras=(('vein', 1.1),))),
        (42, dict(eyes='angry', look=(.4, 0), brow=(-.11, .11, .05), mouth='shout', mouth_open=1.1, blush=.9, extras=(('vein', 1.25),))), (46, dict(eyes='angry', look=(.4, 0), brow=(-.11, .11, .04), mouth='grit', mouth_open=1.1, blush=.9, extras=(('vein', 1.1),))), (49, dict(eyes='squeeze', look=(.4, 0), brow=(-.11, .11, .06), mouth='shout', mouth_open=1.2, blush=.9, extras=(('vein', 1.25),))),
        (56, dict(eyes='closed', brow=(-.09, .06, .04), mouth='pout', puff=.5, blush=.6)), (62, dict(eyes='half', look=(.8, 0), brow=(-.06, .04, .03), mouth='pout', blush=.4)), (66, dict(eyes='dash', brow=(-.03, .01, 0), mouth='flat')), (69, I['face'])]
PUFFS = [(42, 1.15, 8), (50, 1.15, 8)]          # ear steam: start, size, life. Fast out, then slow
SHAKE = np.array([0, .35, -.3, .55, -.65, .45, -.9, 1., -.75, .3, 0]); SHAKE2 = np.array([0, -.2, .5, -.45, .3, -.8, .6, -.5, 1., -.4, 0])
def pose(f):
    P = dict(keys(BODY, f)); hd = [(k, dict(head=v), e) for k, v, e in HEAD]; P.update(keys(hd, f))
    for n, K, H in (('L', ARML, HANDL), ('R', ARMR, HANDR)): P['arm'+n] = {**keys([(k, dict(armL=v), e) for k, v, e in K], f)['armL'], 'hand': step(H, f)}
    P['footL'] = I['footL']; P['footR'] = keys([(k, dict(footR=v), e) for k, v, e in FEETR], f)['footR']
    if 20 < f < 30:                                          # tremble: torso, head and fists disagree; feet stay locked
        a, b = (float(np.interp(f-20, range(11), s)) for s in (SHAKE, SHAKE2)); p, r, y = P['chest']; P['chest'] = (p, r+1.5*a, y+.6*b); p, r, y = P['head']; P['head'] = (p+.5*a, r-1.1*b, y)
        for n, k in (('L', b), ('R', -a)): w = P['arm'+n]['w']; P['arm'+n]['w'] = (w[0]+.018*k, w[1], w[2]+.030*k)
    fc = dict(step(FACE, f)); ex = tuple(fc.get('extras', ()))
    for t0, k, life in PUFFS:
        g = (f-t0+.6)/life
        if .05 < g < .62: ex += (('steam', k, round(1-(1-g)**1.7, 3)),)
    P['face'] = {**fc, 'extras': ex}; return P

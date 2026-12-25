"""Happy, 60 f. Notices (eyes first) -> crouch -> hop with uneven arms and tucked knees -> landing squash -> rebound -> delighted wiggle -> idle.
Airborne frames 16..22 are a true parabola (`hop`); the crouch and the landing are keyed around it."""
from common import *
N = 60
EXPOSE = [0, 3, 5, 7, 9, 11, 13, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 26, 28, 30, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50, 53, 55, 57]
T0, T1, Z0, HOP = 16, 22, .10, .30                           # take-off, landing, hip height at both, rise above it
def step(K, f): return [v for k, v in K if k <= f+1e-6][-1]
I = IDLE
def B(body, pelvis, chest, squash=1., breath=0.): return dict(body=body, pelvis=pelvis, chest=chest, squash=squash, breath=breath)
IB = B(I['body'], I['pelvis'], I['chest'])
BODY = [(0, IB, 'io'), (4, IB, 'io'), (7, B((.03, .01, .02), (-2, 2, 0), (-4, -3, 5), 1.03, .03), 'out'), (9, B((.02, .02, -.02), (0, 1, 0), (-1, -2, 5), 1.0), 'io'), (12, B((.0, .08, -.25), (7, -1, 0), (10, 1, 5), .92), 'io'), (14, B((.0, .08, -.27), (7, -1, 0), (11, 2, 5), .91), 'lin'), (15, B((0, .02, -.06), (3, 0, 0), (5, 1, 5), 1.0), 'lin'),
        (16, B((0, -.02, Z0), (-3, 0, 0), (-5, 0, 6), 1.05), 'lin'), (19, B((0, -.02, Z0), (-2, 4, 0), (1, -13, 9), .905), 'io'), (22, B((0, 0, Z0), (2, 1, 0), (2, -2, 5), 1.03), 'io'), (23, B((0, .04, -.10), (4, 0, 0), (7, 0, 4), .95), 'lin'), (24, B((0, .08, -.27), (6, -1, 0), (9, 1, 5), .88), 'lin'), (25, B((0, .08, -.26), (6, -1, 0), (8, 1, 5), .89), 'lin'),
        (28, B((-.02, 0, .01), (-3, -3, 0), (-4, 3, 6), 1.045), 'io'), (30, B((-.05, .01, -.04), (0, -5, 0), (1, 7, 7), .985), 'io')]
for f, s in ((34, 1.), (38, -1.), (42, .85), (46, -.6)): BODY += [(f-2, B((.0, .01, -.015), (0, 0, 0), (-1, 0, 5), 1.015), 'in'), (f, B((.10*s, .01, -.045), (0, 7*s, 3*s), (1, -13*s, 5+3*s), .985), 'out')]
BODY += [(52, B((.03, 0, -.02), (0, 2, 0), (1, -4, 4)), 'io'), (56, IB, 'io'), (60, IB, 'io')]
HEAD = [(0, I['head'], 'io'), (4, I['head'], 'io'), (7, (-4, 0, 9), 'out'), (10, (-1, -2, 8), 'io'), (13, (-8, -2, 8), 'io'), (15, (0, -1, 6), 'lin'), (16, (4, -1, 6), 'lin'), (20, (4, -4, 4), 'io'), (22, (-3, -4, 6), 'io'), (23, (-3, -2, 6), 'lin'), (24, (-4, 0, 7), 'lin'), (25, (-2, 1, 7), 'lin'), (28, (-1, 1, 6), 'io'), (31, (-3, -5, 6), 'io'),
        (36, (-1, 9, 5), 'io'), (40, (-2, -9, 7), 'io'), (44, (-1, 8, 5), 'io'), (48, (-2, -4, 5), 'io'), (54, (0, 3, 0), 'io'), (58, I['head'], 'io'), (60, I['head'], 'io')]
def A(w, shrug=0., pole=ARM['pole'], rot=(0, 0, 0)): return dict(w=w, shrug=shrug, pole=pole, rot=rot)
IL, IR = A(I['armL']['w']), A(I['armR']['w']); BK = (.5, 1, 0); UP = (1, 0, -1); TK = (1, .3, -.6)
ARML = [(0, IL, 'io'), (5, IL, 'io'), (8, A((1.12, -.34, 1.45), .06), 'out'), (12, A((1.12, .34, 1.45), .02, BK), 'io'), (14, A((1.12, .48, 1.55), .03, BK), 'out'), (15, A((1.38, .0, 1.62), .03, UP), 'lin'), (16, A((1.42, -.88, 2.45), .03, UP), 'lin'), (18, A((1.60, -.50, 3.10), .04, UP), 'out'), (20, A((1.60, -.50, 3.22), .04, UP), 'out'), (22, A((1.62, -.48, 3.12), .03, UP), 'io'), (23, A((1.62, -.52, 2.86), .03, UP), 'lin'),
        (24, A((1.56, -.52, 2.20), .02, UP), 'lin'), (26, A((1.44, -.40, 1.55), .0, UP), 'out'), (30, A((1.00, -.95, 2.12), .06, TK), 'io'), (33, A((.80, -1.02, 2.30), .08, TK), 'out'), (48, A((.82, -1.02, 2.24), .07, TK), 'lin'), (53, A((1.12, -.55, 1.52), .01), 'io'), (57, A((1.11, -.20, 1.28), .0), 'io'), (60, IL, 'io')]
ARMR = [(0, IR, 'io'), (4, IR, 'io'), (7, A((1.14, -.22, 1.36), .05), 'out'), (11, A((1.14, .30, 1.38), .02, BK), 'io'), (14, A((1.12, .42, 1.46), .03, BK), 'out'), (15, A((1.30, .12, 1.50), .03, UP), 'lin'), (16, A((1.38, -.80, 2.08), .04, UP), 'lin'), (19, A((1.62, -.46, 2.80), .04, UP), 'out'), (21, A((1.62, -.44, 2.88), .04, UP), 'out'), (23, A((1.62, -.48, 2.60), .02, UP), 'io'), (24, A((1.56, -.46, 2.02), .01, UP), 'lin'),
        (25, A((1.50, -.36, 1.62), .0, UP), 'lin'), (27, A((1.40, -.46, 1.50), .0, UP), 'out'), (32, A((.98, -.95, 1.92), .05, TK), 'io'), (35, A((.80, -1.02, 2.10), .07, TK), 'out'), (46, A((.82, -1.02, 2.05), .06, TK), 'lin'), (51, A((1.16, -.50, 1.46), .01), 'io'), (55, A((1.17, -.08, 1.23), .0), 'io'), (60, IR, 'io')]
FL, FR = ({**FOOT, **I['foot'+n]} for n in 'LR')
def foot(F, f, tuck, back, amp, late):
    "take-off rolls onto the toes, the foot trails up under him, lands flat"
    x, y, _ = F['p']; o = dict(F)
    if 14 < f <= T0: o['pitch'] = -30*(f-14)/2
    elif T0 < f < T1: t = (f-T0)/(T1-T0); u = min(1, max(0, t-late)/(1-late)) if late else t; z = 4*HOP*t*(1-t)+tuck*math.sin(pi*u)**1.2*(1 if t > 0 else 0); o['p'] = (x+.03*math.sin(pi*t), y+back*math.sin(pi*t), z); o['pitch'] = float(np.interp(t, [0, .35, .7, 1], [-30, -30, -14, 0]))
    elif amp and 32 < f < 48: o['pitch'] = -13*max(0, amp*float(np.interp(f, [32, 34, 36, 38, 40, 42, 44, 46, 48], [0, 1, 0, -1, 0, .85, 0, -.6, 0])))
    if o['pitch'] < 0: x, y, z = o['p']; o['p'] = (x, y, z+.25*math.sin(rad(-o['pitch'])))      # the toe tip must not dip through the floor
    return o
HANDL = [(0, 'relax'), (15, 'open'), (28, 'fist'), (52, 'relax')]; HANDR = [(0, 'relax'), (16, 'open'), (30, 'fist'), (50, 'relax')]
HAP = dict(eyes='happy', look=(.3, 0), blush=.8)
FACE = [(0, I['face']), (3, dict(eyes='open', look=(.7, .3), brow=(.05, .04, .06), mouth='omega')), (7, dict(eyes='open', eye_open=1.15, look=(.6, .3), brow=(.07, .05, .10), mouth='o', blush=.5)), (11, dict(HAP, brow=(0, 0, .04), mouth='smile')), (15, dict(HAP, brow=(.04, .02, .10), mouth='open', mouth_open=1.1)),
        (23, dict(eyes='squeeze', look=(.3, 0), brow=(0, 0, .04), mouth='grin', blush=.8)), (28, dict(eyes='open', eye_open=1.1, look=(.4, .2), brow=(.05, .04, .10), mouth='open', blush=.8)), (34, dict(HAP, brow=(.03, .01, .08), mouth='open')), (42, dict(HAP, brow=(.02, .01, .06), mouth='grin')), (50, dict(HAP, brow=(0, 0, .03), mouth='smile', blush=.5)), (55, I['face'])]
def pose(f):
    P = dict(keys(BODY, f)); P.update(keys([(k, dict(head=v), e) for k, v, e in HEAD], f))
    if T0 <= f <= T1: t = (f-T0)/(T1-T0); x, y, _ = P['body']; P['body'] = (x, y, Z0+4*HOP*t*(1-t))
    for n, K, H in (('L', ARML, HANDL), ('R', ARMR, HANDR)): P['arm'+n] = {**keys([(k, dict(armL=v), e) for k, v, e in K], f)['armL'], 'hand': step(H, f)}
    if 32 < f < 48:                                          # fists pump against each other during the wiggle
        for n, b in (('L', 0), ('R', 1)): w = P['arm'+n]['w']; P['arm'+n]['w'] = (w[0], w[1], w[2]+(1-2*b)*.10*float(np.interp(f-b, [32, 34, 36, 38, 40, 42, 44, 46, 48], [0, .6, -.3, -1, .3, .9, 0, -.6, 0])))
    P['footL'] = foot(FL, f, .36, .10, -1, 0); P['footR'] = foot(FR, f, .24, .0, 1, .12); P['face'] = step(FACE, f); return P

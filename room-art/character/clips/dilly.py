"""Dilly-dallying: hands behind his back, a lazy heel-toe rock while he whistles, a look around,
a bored toe scuff he then inspects, and arms that flop loose on the way back to idle.
Every body part has its own track of (frame, value, ease into it), so parts start and stop on different frames."""
from common import *
N = 90
EXPOSE = [0, 4, 6, 8, 10, 12, 14, 15, 16, 18, 21, 23, 24, 25, 27, 30, 31, 32, 34, 37, 39, 41, 45, 47, 49, 51, 53, 54, 55, 57, 59, 63, 65, 66, 68, 71, 73, 75, 76, 78, 80, 82, 85, 87]
def track(K, f):
    for (f0, a, _), (f1, b, e) in zip(K, K[1:]):
        if f0 <= f <= f1: return _mix(a, b, ease((f-f0)/(f1-f0), e))
    return K[-1][1]
def _mix(a, b, t): return tuple(x+(y-x)*t for x, y in zip(a, b)) if isinstance(a, tuple) else a+(b-a)*t
I = IDLE
# ---- hips: lead everything
BODY = [(0, I['body'], 'io'), (4, (.05, 0, -.01), 'io'), (8, (.02, -.03, -.06), 'io'), (12, (.01, -.05, -.05), 'io'), (16, (0, .24, .08), 'io'), (18, (0, .28, .10), 'out'), (21, (.01, .23, .06), 'io'), (23, (.01, .04, -.05), 'io'), (24, (.01, -.12, .02), 'io'),
        (25, (.01, -.22, .07), 'io'), (27, (.02, -.26, .10), 'out'), (30, (.02, -.22, .08), 'io'), (32, (.02, -.03, -.08), 'in'), (35, (.05, .01, -.02), 'io'), (41, (.07, .01, -.03), 'io'),
        (47, (-.20, .02, -.07), 'io'), (50, (-.25, .02, -.07), 'out'), (60, (-.23, .02, -.11), 'io'), (72, (-.21, .02, -.12), 'io'), (78, (.03, 0, -.05), 'io'), (82, (.065, 0, -.005), 'out'), (87, I['body'], 'io'), (N, I['body'], 'io')]
PELV = [(0, I['pelvis'], 'io'), (4, I['pelvis'], 'io'), (10, (2, 1, 0), 'io'), (16, (-3, 0, 0), 'io'), (21, (-4, 1, 0), 'io'), (25, (5, -1, 0), 'io'), (30, (4, -1, 0), 'io'), (32, (2, 0, 0), 'io'), (39, (0, -4, 2), 'io'),
        (47, (0, 5, -3), 'io'), (50, (0, 7, -4), 'out'), (72, (1, 6, -3), 'io'), (79, (0, 2, 0), 'io'), (86, I['pelvis'], 'io'), (N, I['pelvis'], 'io')]
# ---- chest: one or two frames behind
CHST = [(0, I['chest'], 'io'), (5, I['chest'], 'io'), (10, (-4, -2, 0), 'io'), (13, (-3, 0, 0), 'io'), (17, (15, 1, -2), 'io'), (22, (13, 0, -2), 'io'), (26, (-5, 0, 2), 'io'), (31, (-3, 1, 2), 'io'), (34, (1, 2, 0), 'io'), (38, (1, 4, 3), 'io'),
        (42, (1, 6, 9), 'io'), (46, (2, 4, 7), 'io'), (51, (4, -11, -2), 'io'), (57, (5, -12, 3), 'io'), (63, (4, -12, 4), 'io'), (72, (7, -12, 4), 'io'), (76, (5, -8, 2), 'io'), (81, (-1, -5, 3), 'io'), (88, I['chest'], 'io'), (N, I['chest'], 'io')]
SQ = [(0, 1., 'io'), (6, 1., 'io'), (12, .97, 'io'), (17, 1.0, 'io'), (22, .97, 'io'), (26, 1.015, 'io'), (30, 1.01, 'io'), (32, .93, 'in'), (35, 1.01, 'io'), (38, 1., 'io'), (57, 1., 'io'), (63, 1.03, 'io'), (69, .955, 'io'), (75, .97, 'io'), (82, 1.01, 'io'), (87, 1., 'io'), (N, 1., 'io')]
# ---- head: eyes go first (FACE below), then this
HEAD = [(0, I['head'], 'io'), (6, I['head'], 'io'), (12, (-5, 9, 8), 'io'), (14, (-4, 10, 9), 'io'), (18, (-10, 8, 6), 'io'), (23, (-7, 6, 5), 'io'), (27, (4, -5, -3), 'io'), (31, (2, -6, -5), 'io'), (33, (7, -7, -5), 'io'), (37, (1, -4, -2), 'io'), (40, (5, 0, 9), 'io'),
        (43, (-2, 7, 21), 'out'), (49, (-3, 9, 23), 'io'), (53, (6, 8, 10), 'io'), (57, (9, 11, 11), 'io'), (63, (8, 13, 14), 'io'), (68, (11, 13, 12), 'io'), (72, (10, 12, 12), 'io'), (77, (7, 5, 2), 'io'), (82, (-3, 2, -5), 'io'), (88, I['head'], 'io'), (N, I['head'], 'io')]
# ---- arms: out and round the hips, clasp behind; later flop loose, swing past and settle
aL, aR = I['armL']['w'], I['armR']['w']
ARML = [(0, aL, 'io'), (5, aL, 'io'), (8, (1.24, .22, 1.42), 'in'), (12, (.42, .98, 1.97), 'out'), (18, (.40, .98, 2.03), 'io'), (26, (.40, .98, 1.94), 'io'), (33, (.40, .98, 1.99), 'io'), (54, (.40, .98, 1.97), 'io'), (73, (.42, .98, 1.97), 'io'),
        (76, (1.24, .30, 1.42), 'in'), (79, (1.14, -.62, 1.46), 'out'), (83, (1.12, -.02, 1.27), 'io'), (87, (1.10, -.26, 1.31), 'io'), (N, aL, 'io')]
ARMR = [(0, aR, 'io'), (3, aR, 'io'), (7, (1.26, .22, 1.42), 'in'), (10, (.42, .98, 1.79), 'out'), (18, (.42, .98, 1.85), 'io'), (26, (.42, .98, 1.76), 'io'), (33, (.42, .98, 1.81), 'io'), (54, (.42, .98, 1.79), 'io'), (75, (.42, .98, 1.79), 'io'),
        (78, (1.28, .25, 1.40), 'in'), (81, (1.20, -.42, 1.38), 'out'), (85, (1.17, .06, 1.23), 'io'), (89, aR, 'io'), (N, aR, 'io')]
SHR = [(0, 0., 'io'), (6, 0., 'io'), (12, .02, 'io'), (17, .05, 'io'), (23, .0, 'io'), (57, 0., 'io'), (63, .06, 'io'), (69, -.02, 'io'), (76, 0., 'io'), (N, 0., 'io')]
# ---- feet: (x, y, z, pitch, yaw). Left toe comes up first, right heel comes down last
fL, fR = (.46, .02, 0., 0., 8.), (.50, -.06, 0., 0., 14.)
def p_(b, pitch, **k): return b[:3]+(float(pitch),)+b[4:]
FL = [(0, fL, 'io'), (12, fL, 'io'), (16, p_(fL, 24), 'io'), (18, p_(fL, 28), 'out'), (21, p_(fL, 25), 'io'), (23, fL, 'in'), (26, p_(fL, -21), 'out'), (28, p_(fL, -23), 'io'), (30, p_(fL, -20), 'io'), (32, fL, 'in'),
      (49, fL, 'io'), (51, (.50, .06, .01, -20., 6.), 'io'), (53, (.52, .08, .01, -22., 4.), 'io'), (55, (.64, -.33, .05, 2., 24.), 'in'), (57, (.68, -.40, .08, 16., 30.), 'out'), (59, (.63, -.27, 0., 0., 27.), 'in'),
      (62, (.63, -.27, 0., 0., 27.), 'io'), (64, (.63, -.27, 0., 17., 27.), 'io'), (65, (.63, -.27, 0., 0., 27.), 'in'), (66, (.63, -.27, 0., 0., 27.), 'io'), (68, (.63, -.27, 0., 12., 27.), 'io'), (69, (.63, -.27, 0., 0., 27.), 'in'), (72, (.63, -.27, 0., 0., 27.), 'io'),
      (75, (.58, -.14, .07, -8., 16.), 'io'), (78, fL, 'io'), (N, fL, 'io')]
FR = [(0, fR, 'io'), (13, fR, 'io'), (17, p_(fR, 21), 'io'), (19, p_(fR, 24), 'out'), (21, p_(fR, 21), 'io'), (24, fR, 'in'), (27, p_(fR, -22), 'out'), (30, p_(fR, -20), 'io'), (32, fR, 'in'), (N, fR, 'io')]
# ---- faces: whole shapes, each held until the next one. All start on an exposed frame
FACE = [(0, dict(eyes='dash', mouth='omega')), (4, dict(eyes='half', look=(.7, .5), mouth='side')), (12, dict(eyes='half', look=(.7, .7), mouth='o', mouth_open=.8, brow=(.03, .02, .04))),
        (18, dict(eyes='closed', mouth='o', mouth_open=.8, brow=(.04, .02, .07))), (23, dict(eyes='closed', mouth='o', mouth_open=1.05, brow=(.05, .02, .09))), (27, dict(eyes='open', look=(-.5, .8), mouth='o', mouth_open=.8, brow=(.04, .02, .09))),
        (32, dict(eyes='closed', mouth='flat')), (37, dict(eyes='half', look=(1., .1), mouth='side')), (41, dict(eyes='half', look=(1., .2), mouth='side', brow=(0, .02, .03))), (49, dict(eyes='closed', mouth='flat')),
        (51, dict(eyes='half', look=(.8, -.9), mouth='flat')), (59, dict(eyes='half', look=(.8, -1.), mouth='pout', puff=.75, brow=(.03, -.01, .02))), (66, dict(eyes='half', look=(.8, -1.), mouth='o', mouth_open=.5, brow=(.05, -.02, .0))),
        (73, dict(eyes='closed', mouth='flat')), (76, dict(eyes='half', look=(-.4, .1), mouth='side')), (82, dict(eyes='dash', mouth='omega'))]
def lift(p):
    "a tilted shoe rolls on its rounded rim: raise it so the lowest point of the sole just touches the floor"
    a = rad(p); piv = .42 if p > 0 else -.52; y, z = np.array([(-.726, 0), (-.777, .008), (-.812, .045), (-.819, .12), (.426, 0), (.477, .008), (.512, .045), (.519, .12)]).T
    return -float(min(0, (-(y-piv)*math.sin(a)+z*math.cos(a)).min()))
def pose(f):
    f = f % N; T = lambda K: track(K, f); foot = lambda v: dict(p=(v[0], v[1], v[2]+lift(v[3])), pitch=v[3], yaw=v[4]); back = lambda w: smooth((w[1]+.1)/.8)
    l, r, sh = T(ARML), T(ARMR), T(SHR); arm = lambda w: dict(w=w, shrug=sh, pole=_mix((.5, .6, -.3), (1.3, .1, -.1), float(back(w))))
    face = next(d for a, d in reversed(FACE) if a <= f)
    return dict(body=T(BODY), pelvis=T(PELV), chest=T(CHST), squash=T(SQ), head=T(HEAD), armL=arm(l), armR=arm(r), footL=foot(T(FL)), footR=foot(T(FR)), face=dict(face))

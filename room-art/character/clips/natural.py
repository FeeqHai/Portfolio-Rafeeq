"""Natural idle: one breath, one slow change of weight, one glance, one blink, one small smile. The calm default for the website."""
from common import *
N = 72
BODY = [(0, dict(body=(.05, 0, -.01), pelvis=(0, 4, 0)), 'io'), (4, dict(body=(.053, 0, -.015), pelvis=(0, 4.4, 0)), 'io'),
        (22, dict(body=(-.05, .01, -.005), pelvis=(0, -3.5, -2)), 'io'), (25, dict(body=(-.06, .01, -.02), pelvis=(0, -4.5, -2)), 'io'), (47, dict(body=(-.055, .0, -.012), pelvis=(0, -4, -1)), 'io'),
        (62, dict(body=(.058, 0, -.02), pelvis=(0, 4.8, 0)), 'io'), (72, dict(body=(.05, 0, -.01), pelvis=(0, 4, 0)), 'io')]
CHEST = [(0, dict(chest=(1, -7, 3)), 'io'), (6, dict(chest=(0, -7.5, 3)), 'io'), (25, dict(chest=(-.5, 4, 1)), 'io'), (30, dict(chest=(-1, 5.5, 4)), 'io'), (44, dict(chest=(-1.5, 5, 3)), 'io'), (50, dict(chest=(1.5, 3, 0)), 'io'), (65, dict(chest=(1.5, -8, 3)), 'io'), (72, dict(chest=(1, -7, 3)), 'io')]
BREATH = [(0, dict(breath=0., squash=1.), 'io'), (1, dict(breath=0., squash=1.), 'io'), (36, dict(breath=.022, squash=1.014), 'out'), (43, dict(breath=.022, squash=1.014), 'io'), (58, dict(breath=-.002, squash=.997), 'io'), (72, dict(breath=0., squash=1.), 'io')]
HEAD = [(0, dict(head=(1, 5, -4)), 'io'), (5, dict(head=(1.5, 5.5, -4)), 'io'), (18, dict(head=(1.5, 3, -5)), 'io'), (22, dict(head=(4, 1, -11)), 'in'), (27, dict(head=(-1, -2, -22)), 'out'), (39, dict(head=(-2, -3, -23)), 'io'),
        (43, dict(head=(4, -5, -8)), 'in'), (48, dict(head=(1, -9, 11)), 'out'), (51, dict(head=(1, -8, 10)), 'io'), (60, dict(head=(0, -7, 10)), 'io'), (72, dict(head=(1, 5, -4)), 'io')]
aL, aR = IDLE['armL']['w'], IDLE['armR']['w']
ARML = [(0, dict(armL=dict(w=aL)), 'io'), (10, dict(armL=dict(w=aL)), 'io'), (28, dict(armL=dict(w=(1.30, -0.05, 1.44), shrug=.02, rot=(0, 6, 0))), 'io'), (45, dict(armL=dict(w=(1.32, -0.03, 1.47), shrug=.035, rot=(0, 3, 0))), 'io'), (66, dict(armL=dict(w=(1.22, -0.22, 1.48), rot=(0, 3, 0))), 'io'), (72, dict(armL=dict(w=aL)), 'io')]
ARMR = [(0, dict(armR=dict(w=aR)), 'io'), (8, dict(armR=dict(w=aR)), 'io'), (26, dict(armR=dict(w=(1.22, -0.29, 1.48), shrug=.02, rot=(0, 8, 0))), 'io'), (43, dict(armR=dict(w=(1.23, -0.33, 1.51), shrug=.035, rot=(0, 10, 0))), 'io'), (64, dict(armR=dict(w=(1.30, -0.02, 1.41), rot=(0, 2, 0))), 'io'), (72, dict(armR=dict(w=aR)), 'io')]
D = IDLE['face']
FACE = [(0, D), (19, dict(eyes='open', look=(-1.5, .3), brow=(.01, .01, .05), mouth='omega')), (40, dict(eyes='closed', mouth='omega')),
        (43, dict(eyes='open', look=(.7, 0), brow=(.01, .01, .05), mouth='omega')), (48, dict(eyes='open', look=(.6, 0), brow=(0, .01, .06), mouth='smile', blush=.6)), (56, dict(eyes='happy', brow=(0, 0, .04), mouth='smile', blush=.6)), (63, dict(eyes='dash', mouth='smile')), (68, D)]
EXPOSE = [0, 3, 6, 9, 12, 14, 17, 19, 21, 22, 23, 24, 26, 28, 31, 34, 37, 40, 42, 43, 44, 46, 48, 50, 53, 56, 58, 60, 63, 65, 68, 70]
def pose(f):
    P = dict(footL=IDLE['footL'], footR=IDLE['footR'])
    for K in (BODY, CHEST, BREATH, HEAD, ARML, ARMR): P.update(keys(K, f))
    P['face'] = [q for t, q in FACE if t <= f][-1] if f < N else D; return P

"""Sulk: a sad-cross little performance. Slump, puffed pout, folds his arms, turns away, scuffs a toe, sneaks a look, gets caught, huffs, gets over it.
Each body part has its own list of keys, so nothing starts or stops together. Faces are whole shapes that swap."""
from common import *
N = 95; M_ = 78                       # keys are written on a 78 frame clock; WARP holds the two "hmph" moments longer
WARP = [(0, 0), (42, 42), (53, 45), (72, 64), (81, 66), (84, 69), (88, 71), (N, M_)]
# --- body: hips lead every move
BODY = [(0, dict(body=(.05, 0, -.01), pelvis=(0, 4, 0), squash=1.), 'io'),
        (5, dict(body=(.045, 0, -.01), pelvis=(0, 4, 0), squash=1.), 'io'),
        (10, dict(body=(.02, .01, .02), pelvis=(-1, 2, 0), squash=1.03), 'io'),        # breath in
        (14, dict(body=(-.03, .05, -.11), pelvis=(3, -3, -1), squash=.92), 'in'),      # drop
        (17, dict(body=(-.03, .04, -.07), pelvis=(2, -3, -1), squash=.95), 'io'),
        (32, dict(body=(-.035, .05, -.085), pelvis=(3, -4, -1), squash=.94), 'io'),
        (38, dict(body=(-.09, .04, -.05), pelvis=(1, -5, -5), squash=.965), 'io'),     # weight on his right foot
        (44, dict(body=(-.095, .045, -.065), pelvis=(1, -4.5, -6), squash=.96), 'io'), (47.5, dict(body=(-.12, .05, -.045), pelvis=(1, -7.5, -3), squash=.97), 'out'), (54, dict(body=(-.10, .05, -.07), pelvis=(2, -5, -6), squash=.955), 'io'),
        (63, dict(body=(-.085, .03, -.04), pelvis=(0, -4, -6), squash=.985), 'io'),    # cheeks fill
        (67, dict(body=(-.06, .05, -.10), pelvis=(3, -3, -5), squash=.93), 'in'),      # huff
        (75, dict(body=(.055, 0, -.02), pelvis=(0, 4.5, 0), squash=.995), 'io'), (M_, dict(body=(.05, 0, -.01), pelvis=(0, 4, 0), squash=1.), 'io')]
CHEST = [(0, dict(chest=(1, -7, 3), breath=0.), 'io'), (5, dict(chest=(2, -7, 2), breath=0.), 'io'),
         (11, dict(chest=(-4, -3, 0), breath=.035), 'io'), (15, dict(chest=(9, 4, 0), breath=-.01), 'in'), (18, dict(chest=(6, 4, 0), breath=0.), 'io'),
         (33, dict(chest=(8, 5, 0), breath=.01), 'io'), (40, dict(chest=(4, 6, -7), breath=0.), 'snap'), (55, dict(chest=(5, 7, -8), breath=.015), 'io'),
         (60, dict(chest=(4, 6, -6), breath=.01), 'io'), (64, dict(chest=(0, 5, -8), breath=.035), 'io'), (68, dict(chest=(9, 4, -6), breath=-.015), 'in'), (M_, dict(chest=(1, -7, 3), breath=0.), 'io')]
HEAD = [(0, dict(head=(1, 5, -4)), 'io'), (6, dict(head=(3, 6, 0)), 'io'), (12, dict(head=(-3, 3, 3)), 'io'),
        (16, dict(head=(7, -5, 6)), 'in'), (19, dict(head=(2, -6, 6)), 'io'), (34, dict(head=(4, -8, 7)), 'io'),
        (38, dict(head=(7, -3, -2)), 'in'), (42, dict(head=(-6, 4, -15)), 'out'), (45, dict(head=(-5, 5, -13)), 'io'), (49, dict(head=(1.5, 8, -7)), 'io'), (54, dict(head=(1, 6, -10)), 'io'),
        (59, dict(head=(-6, 8, -3)), 'io'), (61, dict(head=(-7, 8.5, -2)), 'io'), (64, dict(head=(-6, 5, -17)), 'out'), (66, dict(head=(-5, 4, -15)), 'io'), (69, dict(head=(6, 1, -9)), 'in'), (76, dict(head=(1.5, 5.5, -3.5)), 'io'), (M_, dict(head=(1, 5, -4)), 'io')]
# --- arms: right goes first and holds the left elbow, left folds over it
Ls, Rs = IDLE['armL'], IDLE['armR']
droopL = dict(w=(1.15, -0.33, 1.46), hand='fist', rot=(0, 8, 0), shrug=-.03); droopR = dict(w=(1.19, -0.21, 1.40), hand='fist', rot=(0, 6, 0), shrug=-.03)
# hands go into the jacket pockets: right first, then left. They come out in the other order
pocL = dict(w=(.35, -.70, 1.73), pole=(1, .35, .1), hand='pocket', clear=.30); pocR = dict(w=(.35, -.66, 1.71), pole=(1, .2, .1), hand='pocket', clear=.30)
outL = dict(w=(1.14, -.78, 1.66), pole=(1, .4, .1), hand='relax'); outR = dict(w=(1.10, -.42, 1.50), pole=(1, .4, .1), hand='relax')
ARML = [(0, dict(armL=Ls), 'io'), (6, dict(armL=Ls), 'io'), (12, dict(armL=dict(w=(1.31, -0.19, 1.54), hand='relax', shrug=.06)), 'io'), (17, dict(armL=droopL), 'in'), (36, dict(armL=droopL), 'io'),
        (40, dict(armL=outL), 'io'), (42, dict(armL=pocL), 'out'), (47, dict(armL=dict(pocL, shrug=.08)), 'io'), (64, dict(armL=dict(pocL, shrug=.10)), 'io'), (67, dict(armL=dict(pocL, shrug=.0)), 'in'), (69, dict(armL=pocL), 'io'), (71, dict(armL=outL), 'out'), (76, dict(armL=dict(w=(1.25, -0.16, 1.47))), 'out'), (M_, dict(armL=Ls), 'io')]
ARMR = [(0, dict(armR=Rs), 'io'), (5, dict(armR=Rs), 'io'), (11, dict(armR=dict(w=(1.33, -0.09, 1.51), hand='relax', shrug=.05)), 'io'), (16, dict(armR=droopR), 'in'), (33, dict(armR=droopR), 'io'),
        (38, dict(armR=outR), 'io'), (39, dict(armR=pocR), 'out'), (46, dict(armR=dict(pocR, shrug=.08)), 'io'), (65, dict(armR=dict(pocR, shrug=.10)), 'io'), (68, dict(armR=dict(pocR, shrug=.0)), 'in'), (71, dict(armR=pocR), 'io'), (73, dict(armR=outR), 'out'), (M_-.5, dict(armR=Rs), 'out'), (M_, dict(armR=Rs), 'io')]
# --- feet: the right one never moves. The left one is light, so it turns in and scuffs on its toe (z keeps the tilted toe on the floor)
fl = lambda x, y, yaw, tip=0, z=None: dict(footL=dict(p=(x, y, .0037*tip if z is None else z), yaw=yaw, pitch=-tip))
FEET = [(0, fl(.46, .02, 8), 'io'), (40, fl(.46, .02, 8), 'io'), (43, fl(.48, .08, -2, 20), 'io'), (45, fl(.46, .13, -5, 24), 'io'), (47, fl(.72, -.16, 10, 12), 'snap'), (49, fl(.75, -.19, 12, 11), 'io'),
        (53, fl(.50, .04, -5, 20), 'io'), (55, fl(.47, .0, -9), 'in'), (69, fl(.47, .0, -9), 'io'), (72, fl(.465, .01, 1, 4, .07), 'out'), (74, fl(.46, .02, 8), 'in'), (M_, fl(.46, .02, 8), 'io')]
FEET_R = [(0, dict(footR=IDLE['footR']), 'io'), (M_, dict(footR=IDLE['footR']), 'io')]
# --- faces (start frame, whole face)
F = lambda **k: dict(dict(eyes='half', look=(0, 0), brow=(.11, -.05, 0), mouth='pout', blush=.25, puff=0.), **k)
FACE = [(0, IDLE['face']), (4, F(eyes='dash', mouth='flat', brow=(.05, -.02, 0))), (8, F(eyes='open', eye_open=.95, brow=(.10, -.04, .05), mouth='frown', look=(.6, 0))),
        (14, F(eyes='sad', mouth='wobble', brow=(.14, -.06, -.03))), (17, F(look=(.6, .1), mouth='frown')),
        (22, F(look=(.6, .1), puff=.9, blush=.6)), (31, F(eyes='closed', puff=.9, blush=.6)),
        (34, F(look=(-1.3, -.2), puff=.45, blush=.6)), (38, F(eyes='closed', mouth='frown')),
        (41, F(eyes='closed', puff=.7, blush=.6, brow=(.02, .03, -.02))), (45, F(look=(-.8, -.7), mouth='frown')), (52, F(eyes='closed')),
        (55, F(eyes='open', eye_open=.85, look=(1.7, 0), brow=(.10, .04, .03), mouth='pout')), (60, F(eyes='open', eye_open=1.12, look=(1.7, .1), brow=(.10, .06, .12), mouth='o', mouth_open=.6)),
        (63, F(eyes='closed', puff=1., blush=.6, brow=(.02, .03, 0))), (67, F(eyes='closed', mouth='o', mouth_dy=-.11, mouth_open=.7, brow=(.10, -.04, .0))), (71, F(eyes='dash', mouth='pout', brow=(.05, -.02, 0))), (75, IDLE['face'])]
EXPOSE = [0, 4, 6, 8, 10, 12, 14, 15, 17, 19, 22, 25, 28, 31, 34, 36, 38, 39, 40, 42, 45, 49, 53, 54, 55, 58, 60, 63, 65, 68, 71, 73, 77, 81, 82, 84, 86, 88, 89, 90, 92]
def pose(f):
    P = {}; f = float(np.interp(f, [a for a, _ in WARP], [b for _, b in WARP]))
    for K in (BODY, CHEST, HEAD, ARML, ARMR, FEET, FEET_R): P.update(keys(K, f))
    P['face'] = [q for t, q in FACE if t <= f][-1] if f < M_ else IDLE['face']; return P

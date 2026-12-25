"""the desk poses. body lowers him onto a chair; hands reach the keyboard"""
from common import *
hand = lambda x, y, z, **k: dict(dict(w=(x, y, z), sp='world', pole=(1, .25, -.45), hand='relax', rot=(0, 0, 0), shrug=.02, clear=0.), **k)
SIT = dict(root=(0, 0, 0), body=(0, -.02, -.10), pelvis=(2, 0, 0), chest=(6, 0, 0), squash=.97, head=(3, 0, 0))
TYPE = but(SIT, chest=(5, 0, 0), head=(0, 4, 0), armL=hand(.80, -.92, 2.0, pole=(1, .1, -.1)), armR=hand(.84, -.96, 2.0, pole=(1, .1, -.1)), face=dict(eyes='open', eye_open=.92, look=(0, -.8), mouth='omega', blush=.25, brow=(.02, .0, .04)))
SLEEP = but(SIT, body=(-.55, -.02, -.62), chest=(8, 10, 0), pelvis=(2, 4, 0), head=(-4, 28, 0), lid=138, armL=hand(1.30, -.95, 1.90, pole=(1, .5, 0)), armR=hand(1.45, -.95, 1.90, pole=(1, .5, 0)), face=dict(eyes='closed', mouth='o', mouth_open=1., blush=.45, brow=(.06, -.03, .06)))
TYPE['lid'] = 112
def blend(a, b, t):
    "every number moves, everything else stays as in a"
    if isinstance(a, dict): return {k: blend(a[k], b.get(k, a[k]), t) if k in a else b[k] for k in {**a, **b} if k in a or k in b}
    if isinstance(a, (tuple, list)): return tuple(blend(x, y, t) for x, y in zip(a, b))
    return a+(b-a)*t if isinstance(a, (int, float)) and not isinstance(a, bool) else a
def mix(a, b, t, face=None, **k): return but({**blend({q: v for q, v in a.items() if q != 'face'}, {q: v for q, v in b.items() if q != 'face'}, t), 'face': face or b['face']}, **k)
FC = lambda **k: dict(dict(eyes='open', eye_open=.92, look=(0, -.8), mouth='omega', blush=.25, brow=(.02, .0, .04)), **k)
D = {}
# asleep: one breath in, six drawings; the page plays them forwards, then backwards
for i in range(6):
    q = float(smooth(i/5)); D[f's{i}'] = but(SLEEP, body=(-.55, -.02, -.62+.07*q), breath=.06*q, squash=.97+.018*q, head=(-4-2.*q, 28-2.2*q, 0), headsq=1+.008*q, lid=138-2*q, face=dict(mouth_open=.75+.4*q))
# waking up: a snort, up too fast, wide eyes, shakes it off, back to work
UP = but(TYPE, body=(.02, .02, .06), chest=(-4, 0, 0), squash=1.04, breath=.05, armL=hand(1.0, -.86, 2.32, pole=(1, .1, -.1)), armR=hand(1.05, -.88, 2.30, pole=(1, .1, -.1)))
D['w0'] = but(SLEEP, body=(-.55, -.02, -.68), squash=.94, head=(0, 31, 0), headsq=.975, face=dict(eyes='squeeze', mouth='wobble', brow=(-.03, .03, 0)))
D['w1'] = mix(SLEEP, UP, .45, FC(eyes='closed', mouth='o', mouth_open=.7, brow=(.08, .02, .10)), head=(-7, 20, 3), headsq=1.02)
D['w2'] = but(UP, body=(.03, .03, .13), head=(-8, -3, 0), headsq=1.045, lid=108, face=FC(eye_open=1.2, look=(0, 0), brow=(.10, .06, .16), mouth='o', mouth_open=.7))
D['w3'] = but(UP, head=(-4, 1, 0), headsq=.985, squash=1.0, lid=113, face=FC(eye_open=1.15, look=(0, 0), brow=(.10, .06, .13), mouth='o', mouth_open=.5))
D['w4'] = but(UP, squash=1.0, head=(-2, 3, 12), face=FC(eye_open=1.05, look=(1.4, 0), brow=(.08, .04, .10), mouth='flat'))
D['w5'] = mix(UP, TYPE, .4, FC(eyes='squeeze', mouth='wobble', brow=(-.02, .02, 0)), head=(4, 5, -16))
D['w6'] = mix(UP, TYPE, .6, FC(eyes='squeeze', mouth='wobble', brow=(-.02, .02, 0)), head=(4, -3, 14))
D['w7'] = mix(UP, TYPE, .8, FC(eyes='closed', mouth='flat', brow=(.04, 0, .02)), head=(3, 5, -6))
D['w8'] = mix(UP, TYPE, .95, FC(eyes='half', mouth='flat', look=(0, -.4)), head=(2, 5, -2))
# typing: the hands take turns, the eyes read along the line
def ty(l, r, look, face=None, **k):
    A = lambda a, up: dict(TYPE[a], w=tuple(np.array(TYPE[a]['w'])+[.03*up, .02*up, .17*up]), shrug=.02+.035*up)
    return but(TYPE, armL=A('armL', l), armR=A('armR', r), face=face or FC(look=(look, -.8)), **k)
D['t0'] = ty(1, 0, -.9, chest=(5, 1.2, 0), head=(0, 3, -3)); D['t1'] = ty(0, 1, -.9, chest=(5.6, -1.2, 0), head=(1.6, 3.4, -3))
D['t2'] = ty(1, 0, 0, chest=(5, 1.2, 0), head=(0, 4, 0)); D['t3'] = ty(0, 1, 0, chest=(5.6, -1.2, 0), head=(1.6, 4.4, 0))
D['t4'] = ty(1, 0, .9, chest=(5, 1.2, 0), head=(0, 5, 3)); D['t5'] = ty(0, 1, .9, chest=(5.6, -1.2, 0), head=(1.6, 5.4, 3))
D['t6'] = ty(1, 0, 0, FC(eyes='dash'), chest=(5, 1.2, 0), head=(0, 4, 0)); D['t7'] = ty(0, 1, 0, FC(eyes='dash'), chest=(5.6, -1.2, 0), head=(1.6, 4.4, 0))
# stops, looks up at you, smiles
D['t8'] = ty(0, 0, 0, FC(look=(.3, 0), eye_open=1., brow=(.05, .02, .08)), chest=(2, 0, 0), head=(-4, 2, 6), headsq=1.01); D['t9'] = ty(0, 0, 0, FC(eyes='happy', mouth='smile', blush=.55, brow=(.05, .02, .08)), chest=(1, 1, 0), head=(-5, 8, 8), body=(0, -.02, -.07)); D['t10'] = ty(0, 0, 0, FC(eyes='happy', mouth='smile', blush=.55, brow=(.05, .02, .08)), chest=(1, 1, 0), head=(-4, 10, 8), headsq=.99)

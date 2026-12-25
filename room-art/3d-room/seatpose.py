"""seatpose.py: every pose he has in the new room.
ST[name] = dict(pose=<pose for Char.pose>, x=, y=, turn=)   x, y, turn place him AND the chair: turn 0 faces the visitor, 180 faces the desk.
He ends at DESK: turned a little past the desk so his arm and the keyboard show past the chair's back."""
from kit import *
import deskclip

# ---- sitting legs. His standing legs are .80 long, too short to reach over a seat this deep, so a foot with `knee` bends hip > knee > ankle and may stretch.
_stand = Char._legcurve
def _sitleg(s, P, n, sd):
    f = P['foot'+n]; _stand(s, P, n, sd)
    if 'knee' not in f: return
    o, R = s.L['foot.'+n]; A = o+R@(ANK*[1, 1, 1]); T = s.sp[5]; root = np.array(P['root'], float); K = root+T@(np.array(f['knee'], float)*[sd, 1, 1]); S = s.tmap([HIP*[sd, 1, 1]])[0]
    c1, c2 = S+(K-S)*.75, A+(K-A)*.75; t = np.linspace(0, 1, 121)[:, None]; C = s._even((1-t)**3*S+3*t*(1-t)**2*c1+3*t*t*(1-t)*c2+t**3*A, 17)
    T_, Fr = s._frames(C, s.sp[2][0]@np.array([0, 0, -1.]), s.sp[2][0]@np.array([0, -1., 0])); O = np.cross(Fr, T_)*sd
    k = 1-f.get('flat', 0.)*np.sin(np.linspace(0, 1, 17)*pi)[:, None]          # the thigh spreads on the cushion
    s.L['leg.'+n] = (C, T_, Fr*k, O, LL)
Char._legcurve = _sitleg
_face0 = Char._face
def _face(s, f):
    "a new face is made from new objects: hang them on him, so they follow when he and the chair stand somewhere else"
    _face0(s, f)
    if hasattr(s, 'handle'):
        for o, _ in s.facebits: o.parent = s.handle
Char._face = _face
_head0 = Char._headframe
def _headframe(s, P):
    "headoff (his left, back, up) moves the head on the neck: a sleeping head sinks into the hood"
    _head0(s, P); s.hO = s.hO+s.sp[2][39]@np.array(P.get('headoff', (0, 0, 0)), float)
Char._headframe = _headframe


# ---- places. Everything he touches is written in chair space (he faces -Y) or, with key(), in desk space, so a hand stays on its key whatever way the chair is turned
VISIT, DESK, HOME = dict(x=-2.35, y=.1, turn=48), dict(x=1.52, y=1.54, turn=215), (.88, 1.95)          # HOME: where the desk itself is built, turn 180
def key(x, y, z, side, **k):
    "a hand at a point of the desk (its own coordinates: +x screen left, keyboard about (.25, -1.35), key tops z 1.865)"
    wx, wy = HOME[0]-x-DESK['x'], HOME[1]-y-DESK['y']; a = rad(DESK['turn']); lx, ly = wx*math.cos(a)+wy*math.sin(a), -wx*math.sin(a)+wy*math.cos(a)
    return arm(lx*side, ly, z, **k)
arm = lambda x, y, z, **k: deskclip.hand(x, y, z, **k)
foot = lambda x=.48, y=-1.17, z=.46, p=17, yaw=9., knee=(.48, -.62, 1.28), flat=.25: dict(p=(x, y, z), pitch=p, yaw=yaw, roll=0., knee=knee, flat=flat)

# ---- the ways he sits
LEGS = dict(footL=foot(), footR=foot(y=-1.16, z=.42, p=12, yaw=13))
REST_ = dict(armL=arm(1.22, -.40, 1.82, pole=(1, .7, 0), shrug=.05), armR=arm(1.22, -.36, 1.82, pole=(1, .7, 0), shrug=.05))      # hands on the armrests
SEAT = dict(root=(0, 0, 0), body=(0, .0, .07), pelvis=(-3, 0, 0), chest=(10, 0, 0), squash=.97, head=(2, 0, 0), **LEGS, **REST_)
FC = deskclip.FC; HAPPY = dict(eyes='happy', mouth='smile', blush=.55, brow=(.05, .02, .08))
ST = {'idle': dict(pose=but(SEAT, face=HAPPY, chest=(12, 1, -4), head=(-3, 5, -36)), **VISIT),
      'blink': dict(pose=but(SEAT, face=dict(eyes='dash', mouth='omega', blush=.4), chest=(12, 1, -4), head=(-2, 5, -36)), **VISIT)}

# asleep: slid down in the chair, head dropped on one shoulder, one hand in his lap. s0 empty lungs .. s4 full
SLUMP = but(SEAT, headoff=(-.14, 0, -.24), body=(.05, -.12, .03), pelvis=(-10, 3, 0), chest=(9, 7, -6), head=(3, 21, -34), footL=foot(.60, -1.10, .38, 8, 22), footR=foot(.52, -1.16, .42, 16, 20),
            armR=arm(1.22, -.38, 1.80, pole=(1, .7, 0)), armL=arm(.52, -.86, 1.80, pole=(1, .3, -.3)), face=dict(eyes='closed', mouth='o', mouth_open=1., blush=.45, brow=(.06, -.03, .06)))
for i in range(0, 5, 2):
    q = i/4; ST[f's{i}'] = dict(pose=but(SLUMP, body=(.05, -.12, .06+.07*q), breath=.10*q, squash=.955+.03*q, chest=(14-3*q, 10-1*q, -6), head=(6-6*q, 19-6*q, -34), headsq=.995+.012*q, face=dict(mouth_open=.65+.6*q)), **VISIT)

# waking: a snort, half up, bolt upright with both hands clamped on the armrests, then a look to the side
ST['w0'] = dict(pose=but(SLUMP, body=(.05, -.12, .05), squash=.93, chest=(14, 11, -6), head=(7, 21, -34), headsq=.975, face=dict(eyes='squeeze', mouth='wobble', blush=.45, brow=(-.03, .03, 0))), **VISIT)
ST['w1'] = dict(pose=but(SEAT, headoff=(-.06, 0, -.10), body=(.03, .0, .05), squash=.99, chest=(8, 4, -5), head=(-4, 13, -35), headsq=1.015, footL=foot(.54, -1.13, .46, 18, 14), footR=foot(.50, -1.17, .48, 22, 15), armL=arm(.80, -.72, 1.86, pole=(1, .4, 0)), face=FC(eyes='closed', mouth='o', mouth_open=.7, brow=(.08, .02, .10), blush=.4)), **VISIT)
UP = but(SEAT, body=(0, -.11, .13), squash=1.03, breath=.05, chest=(11, 0, -4), footL=foot(.50, -1.16, .66, 38, 9), footR=foot(.50, -1.19, .62, 34, 11), armL=arm(1.22, -.34, 1.85, pole=(1, .5, .3), shrug=.10), armR=arm(1.22, -.32, 1.85, pole=(1, .5, .3), shrug=.10))
ST['w2'] = dict(pose=but(UP, head=(-7, -3, -36), headsq=1.04, face=FC(eye_open=1.2, look=(0, 0), brow=(.10, .06, .16), mouth='o', mouth_open=.7)), **VISIT)
ST['w4'] = dict(pose=but(UP, body=(0, -.05, .10), squash=1., head=(-2, 3, -18), footL=foot(.49, -1.18, .54, 25, 9), footR=foot(.49, -1.17, .50, 20, 12), face=FC(eye_open=1.05, look=(1.4, 0), brow=(.08, .04, .10), mouth='flat')), **VISIT)

# looking at the things in the room: the chair swivels a little with him
def look(turn, y, p, r=0, lk=(0, 0), **f): return dict(pose=but(SEAT, body=(0, -.07, .07), chest=(12, r*.3, y*.16), head=(p, r, y), face={**dict(eyes='open', eye_open=1., look=lk, brow=(.05, .02, .08), mouth='omega', blush=.4), **f}), **{**VISIT, 'turn': turn})
ST['tv'] = look(22, -52, 3, -4, (-1.4, -.2), mouth='smile'); ST['cert'] = look(57, 4, -17, 5, (1.4, 1.2), mouth='o', mouth_open=.6); ST['gym'] = look(52, -10, 11, 6, (1.3, -.9), mouth='smile'); ST['door'] = look(58, -2, 0, 7, (1.5, .1), mouth='o', mouth_open=.7)
ST['cert']['pose']['headoff'] = (0, -.04, -.17)          # looking up lifts the chin: keep the neck in the hood

# rolling over: he throws his weight towards the desk and swings his legs; the turn and the way are spread evenly over the pictures
def roll(t, body, lean, hd, kick, fc):
    a, b = VISIT, DESK; m = {k: a[k]+(b[k]-a[k])*t for k in a}; y, z, p = kick
    return dict(pose=but(SEAT, body=body, pelvis=(lean*.3, 0, 0), chest=(lean, 0, 0), head=hd, footL=foot(.47, y, z, p, 6), footR=foot(.47, y-.03, z-.05, p-5, 9), armL=arm(1.22, -.42, 1.83, pole=(1, .7, .2), shrug=.07), armR=arm(1.22, -.42, 1.83, pole=(1, .7, .2), shrug=.07), face=fc), **m)
GO = dict(eyes='open', eye_open=1., look=(.6, 0), mouth='smile', blush=.45, brow=(.05, .02, .08))
ST['r1'] = roll(.25, (0, -.08, .07), 14, (-6, 2, -16), (-1.10, .30, -4), GO); ST['r2'] = roll(.50, (0, .0, .07), 10, (-4, -3, -4), (-1.18, .60, 32), {**GO, 'eyes': 'happy'}); ST['r3'] = roll(.75, (0, .03, .07), 7, (0, 2, 6), (-1.14, .44, 14), GO)

# typing: elbows out so they show past the chair's back, hands take turns, the head nods with them
def ty(l, r, **k):
    H = dict(pole=(1, .35, .05), rot=(0, 14, 0)); return dict(pose=but(SEAT, body=(0, .02, .07), pelvis=(0, 0, 0), armL=key(.84, -1.20, 2.07+.15*l, 1, shrug=.05+.05*l, **H), armR=key(-.22, -1.10, 2.21+.15*r, -1, shrug=.05+.05*r, **H), face=FC(), **k), **DESK)
ST['t2'] = ty(1, 0, chest=(13, 2, 0), head=(-1, 4, -4)); ST['t3'] = ty(0, 1, chest=(13.6, -2, 0), head=(1, 1, -4))

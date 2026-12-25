from anim import *
# every clip starts and ends here, so clips can follow each other on the website
IDLE = dict(body=(.05, 0, -.01), pelvis=(0, 4, 0), chest=(1, -7, 3), head=(1, 5, -4), armL=dict(w=(1.22, -.20, 1.48)), armR=dict(w=(1.27, -.06, 1.43)),
            footL=dict(p=(.46, .02, 0), yaw=8), footR=dict(p=(.50, -.06, 0), yaw=14), face=dict(eyes='dash', mouth='omega'))
def but(base, **k):
    "copy of a pose with changes; dict values (arms, feet, face) are merged"
    o = dict(base)
    for q, v in k.items(): o[q] = {**o.get(q, {}), **v} if isinstance(v, dict) and isinstance(o.get(q), dict) else v
    return o

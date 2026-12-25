"""toonfilm.py <clip> <frames dir> <out name>: gif + mp4 at 720x840 with the clip's holds"""
import sys, os, importlib; _R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_R, _R+'/outfits', _R+'/clips']
from anim import *; from PIL import Image
if __name__ == '__main__':
    c, d, o = sys.argv[1:4]; clip = importlib.import_module(c); E = list(clip.EXPOSE); os.makedirs(d+'/s', exist_ok=True); P = []
    for f in E: p = f'{d}/s/f{f:03d}.png'; Image.open(f'{d}/p{f:03d}.png').convert('RGB').resize((720, 840), Image.LANCZOS).save(p); P.append(p)
    movie(P, [b-a for a, b in zip(E, E[1:]+[clip.N])], o, dither=False)

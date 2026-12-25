"""assemble.py <zip> <pass name> <clip:outfit>... : frames zip from the graphics card -> gif, mp4 and contact sheet on pink"""
import sys, os, zipfile, importlib, glob
from anim import *
from PIL import Image
z, ps, *J = sys.argv[1:]; W = _R+'/render'; os.makedirs(W, exist_ok=True); zipfile.ZipFile(z).extractall(W)
for j in J:
    k, o = j.split(':'); clip = importlib.import_module(k); E = list(clip.EXPOSE); H_ = [b-a for a, b in zip(E, E[1:]+[clip.N])]; d = f'{W}/frames/{ps}/{k}'; q = d+'_pink'; os.makedirs(q, exist_ok=True); P = []
    for f in E: i = Image.open(f'{d}/f{f:03d}.png').convert('RGBA'); b = Image.new('RGBA', i.size, '#F8C1BF'); b.alpha_composite(i); p = f'{q}/f{f:03d}.png'; b.convert('RGB').save(p); P.append(p)
    os.makedirs(f'{W}/{ps}', exist_ok=True); movie(P, H_, f'{W}/{ps}/{k}'); sheet(P, f'{W}/{ps}/{k}-sheet.png', cols=8, w=240, labels=E); print(k, len(P), sum(H_))

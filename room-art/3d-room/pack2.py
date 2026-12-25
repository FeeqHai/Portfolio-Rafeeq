"""pack2.py <renders> <assets/room>: grade the renders, soften the crops' edges and save them for the page (new desk, layout C)"""
import sys, os; from PIL import Image, ImageFilter; import numpy as np
src, out = sys.argv[1:3]; W, H = 1920, 1080
HIM = 's0 s2 s4 w0 w1 w2 w4 idle blink tv cert gym door r1 r2 r3 t2 t3'.split(); BOX = dict(wide=(499, 324), him=(576, 357), bell=(1257, 713), cert=(1228, 493), door=(1574, 227))      # each crop's exact top left pixel
def grade(i):
    a = np.asarray(i.convert('RGB'), np.float32)/255; a = (a-.5)*1.1+.5; l = (a@np.array([.2126, .7152, .0722], np.float32))[..., None]; return Image.fromarray((np.clip(l+(a-l)*1.22, 0, 1)*255+.5).astype('uint8'))
def soft(i, f=18, right=True):
    w, h = i.size; x, y = np.arange(w), np.arange(h); r = np.minimum(1, (w-1-x)/f) if right else np.ones(w); return np.minimum(np.minimum(1, x/f), r)[None]*np.minimum(np.minimum(1, y/f), (h-1-y)/f)[:, None]
def cutout(i, m, n): i.putalpha(Image.fromarray((np.clip(m, 0, 1)*255).astype('uint8'))); i.save(f'{out}/{n}.webp', quality=86, method=5, alpha_quality=85)
grade(Image.open(src+'/base.png')).save(out+'/base.webp', quality=90, method=5)
for n in HIM:
    raw = Image.open(f'{src}/{n}.png'); i = grade(raw); a = np.asarray(Image.open(f'{src}/{n}_m.png').getchannel('A').filter(ImageFilter.GaussianBlur(.6)), np.float32)/255
    y, x = np.mgrid[:i.height, :i.width]; k = 'wide' if n in ('tv', 'w2') else 'him'; fx = (x+BOX[k][0])/W; fy = (y+BOX[k][1])/H
    blur = lambda q, r: np.asarray(Image.fromarray((q*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)), np.float32)/255
    # only his outline: over the TV (the popcat moves there), beside the sign (its lights go behind him) and at the certificates and dumbbells
    alone = np.maximum(blur(np.maximum((fx < .328)*(fy > .53)*(fy < .72), (fx > .600)*(fy < .47)).astype(np.float32), 2), blur((fx > .652).astype(np.float32), 10))
    cutout(i, soft(i)*(1-alone)+np.minimum(a, soft(i, 2))*alone, n)
X, Y = BOX['cert']
for n in ('cert1', 'cert2', 'cert3', 'cert4'):              # without the laptop's corner, which stands in front and must not move
    i = grade(Image.open(f'{src}/{n}.png')); y, x = np.mgrid[:i.height, :i.width]; x = x+X; y = y+Y
    laptop = Image.fromarray((((x < 1297)*(y > 615+(x-1220)*.05))*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.6)); cutout(i, soft(i, 6)*(1-np.asarray(laptop)/255), n)
for n in ('bell1', 'bell2'): i = grade(Image.open(f'{src}/{n}.png')); cutout(i, soft(i), n)
for n in ('door1', 'door2'): i = grade(Image.open(f'{src}/{n}.png')); cutout(i, soft(i, right=False), n)

"""blender --background --factory-startup --python gpu_render.py -- jobs.json   (jobs: [{clip, outfit, out, res, samples, frames?}])
Renders transparent PNGs on the graphics card. Finished frames are skipped, so it can be stopped and restarted."""
import sys, os, json, importlib, time, traceback
R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [R, R+'/outfits', R+'/clips']
import bpy
from anim import *
def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    bpy.context.scene.cycles.device = 'GPU'; bpy.context.scene.cycles.denoiser = 'OPENIMAGEDENOISE'
import subprocess
def temp():
    try: return float(subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu', '--format=csv,noheader'], capture_output=True, text=True, timeout=20, creationflags=0x08000000).stdout.split()[0])
    except Exception: return -1.
def cool(hot=80, ok=68):
    "rest between frames when the graphics card gets hot"
    t = temp()
    if t < hot: return t
    say('HOT', t, 'pausing'); n = 0
    while t > ok and n < 90: time.sleep(10); t = temp(); n += 1
    say('COOL', t, 'going on'); return t
log = open(R+'/render.log', 'a'); say = lambda *a: (log.write(' '.join(map(str, a))+'\n'), log.flush())
try:
    for j in json.load(open(sys.argv[sys.argv.index('--')+1])):
        clip = importlib.import_module(j['clip']); c = Char(importlib.import_module(j['outfit']).build); gpu(); lag = Lag(c, clip); out = os.path.join(R, 'frames', j['out']); os.makedirs(out, exist_ok=True); t = time.time(); n = 0
        c.camera(j.get('yaw', getattr(clip, 'YAW', 17)))
        for f in j.get('frames') or clip.EXPOSE:
            p = f'{out}/f{f:03d}.png'
            if os.path.exists(p) and not j.get('redo'): continue
            print('TEMP', cool(), flush=True); c.lag = lag.at(f); c.pose(clip.pose(f)); c.render(p, tuple(j['res']), j['samples'], bg=None); n += 1
        say('OK', j['out'], n, 'frames', round(time.time()-t, 1), 's')
    say('ALL DONE')
except Exception: say('FAILED', traceback.format_exc())

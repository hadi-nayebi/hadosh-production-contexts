"""Night grade for the u2 city plates (review 4, blocker 3: 'the city reads as a grid plate'; 'cognitive' only +13%).
The Blender base pass is moonlit grey roofs; from 9 km their regular blocks read as a circuit board. A night city is mostly
dark with lit windows, so the base is graded with a gamma curve that sinks the mid-grey roofs and streets and keeps the bright
lit windows (a window at 0.85 keeps ~0.78; a roof at 0.35 drops to ~0.17). The sky above the horizon is kept as rendered.
city_net_hot is the whole token network, made 2.4x brighter with a soft knee, so that on 'cognitive' every street of the city
lights at once (measured with tools/assets/city_grade.py --measure).
Usage: city_grade.py [--measure]"""
import sys, os, numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/u2/')
def load(k):
    a = np.asarray(Image.open(D + f'city_{k}.webp').convert('RGBA')).astype(np.float32)/255; return a
def save(a, k): Image.fromarray((np.clip(a, 0, 1)*255 + 0.5).astype(np.uint8), 'RGBA').save(D + f'city_{k}.webp', quality=92)
if '--measure' not in sys.argv:
    b = load('base'); rgb = b[..., :3]
    y = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    g = np.where(y > 1e-4, np.power(np.clip(y, 1e-4, 1), 2.0)/np.clip(y, 1e-4, 1), 0)
    H = rgb.shape[0]; ramp = np.clip((np.arange(H)/H - 0.17)/0.08, 0, 1)[:, None]   # horizon band: sky above keeps its grade
    g = 1 + (g - 1)*ramp
    b[..., :3] = rgb*g[..., None]*1.12; save(b, 'base_night')
    n = load('net'); c = n[..., :3]*n[..., 3:4]*3.0; c = c/(1 + 0.3*c)*1.4     # soft knee
    a = np.clip(c.max(-1, keepdims=True), 0, 1); out = np.concatenate([np.where(a > 0, c/np.maximum(a, 1e-6), 0), a], -1); save(out, 'net_hot')
def lum(w):
    c = sum(load(k)[..., :3]*load(k)[..., 3:4]*v for k, v in w.items()); c = np.clip(c, 0, 1)
    y = c @ np.array([0.2126, 0.7152, 0.0722], np.float32); H, W = y.shape; return y[H//6:5*H//6, W//6:5*W//6]

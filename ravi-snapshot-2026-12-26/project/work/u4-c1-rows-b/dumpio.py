"""memmap reader for the accepted Unit 4 v3 evaluated dump (unit4-build/dump). Read-only."""
import json, os
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
def load(ddir=os.path.join(ROOT, 'unit4-build/dump'), label='v3'):
    meta = json.load(open(os.path.join(ddir, label + '.json')))
    sh = meta['shapes']
    mw = np.memmap(os.path.join(ddir, label + '.mw.f32'), np.float32, 'r', shape=tuple(sh['mw.f32']))
    pres = np.memmap(os.path.join(ddir, label + '.pres.u8'), np.uint8, 'r', shape=tuple(sh['pres.u8']))
    col = np.memmap(os.path.join(ddir, label + '.col.f32'), np.float32, 'r', shape=tuple(sh['col.f32']))
    ch = np.memmap(os.path.join(ddir, label + '.ch.f32'), np.float32, 'r', shape=tuple(sh['ch.f32']))
    idx = {n: i for i, n in enumerate(meta['keys'])}
    return meta, idx, mw, pres, col, ch

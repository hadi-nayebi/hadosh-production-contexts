"""W25 / U6-25: one short accent on "both" (F1247) on the two 'stay aboard' arrows the narration pairs:
the cruise-ship arrow (runabout - the arrow the "cruise ship" label's pointer lands on) and the houseboat arrow.
Units 1-5 envelope via u6lib.glow_envelope: 0@P-6, full@P, hold to P+6, 0@P+14. Adds on top of existing colour
keys (runabout alpha breathing is untouched; only RGB changes). Saves in place."""
import bpy, sys, os
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts')
import u6lib as L
P = 1247
MODE = os.environ.get('W25_MODE', 'amber')   # chosen: amber (see report)     # 'amber' (u6lib.add_glow) or 'warmwhite'
PEAK = float(os.environ.get('W25_PEAK', '0.6'))
WARM_WHITE = (1.0, 0.92, 0.78)                  # linear; own-hue brightening toward warm white
BOATS = ('runabout', 'houseboat')
PARTS = ('Shaft', 'Head', 'Pin', 'Nucleus')

def targets():
    return [p + ' | ' + b for b in BOATS for p in PARTS]

def warm_white_glow(obj, P, peak):
    fcs = {fc.array_index: fc for fc in L.fcurves(obj) if fc.data_path == 'color'}
    env = L.glow_envelope(P)
    for i in range(3):
        fc = fcs[i]
        base = {f: fc.evaluate(f) for f in env}
        L.bake(fc, list(env), [base[f] + peak * env[f] * (WARM_WHITE[i] - base[f]) for f in env])

def run():
    names = targets()
    for n in names:
        o = bpy.data.objects[n]
        if MODE == 'amber': L.add_glow(o, P, PEAK)
        else: warm_white_glow(o, P, PEAK)
    return names

if __name__ == '__main__' and not getattr(sys, '_w25_noexec', False):
    print('W25', MODE, PEAK, run())
    bpy.ops.wm.save_mainfile()

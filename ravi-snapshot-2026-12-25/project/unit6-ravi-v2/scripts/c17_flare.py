# Item 17 -> Option C (Option B test failed, see CHANGES.md): one warm flare on BOTH steps on "same way."
# P = F1830 (between "same" 1825 and "way." 1834), u6lib.add_glow envelope 1824-1844, same mechanism as W32.
import bpy, sys, json, time
sys.path.insert(0, bpy.path.abspath('//../../../scripts')); import u6lib as L
t0 = time.time()
P = 1830
PEAKS = {'Step • original • shaft': 3.0, 'Step • original • head': 3.0,   # near-white cream: W32 measured 3.0 needed
         'House mean • shaft': 0.6, 'House mean • head': 0.6}            # gold copy: standard accent peak
for n in PEAKS:
    if bpy.data.objects[n].get('c17_applied'): raise SystemExit('C17 already applied')
sig0 = L.all_curves_signature(skip=set(PEAKS))
for n, pk in PEAKS.items():
    o = bpy.data.objects[n]; L.add_glow(o, P, pk); o['c17_applied'] = pk
sig1 = L.all_curves_signature(skip=set(PEAKS))
log = {'option': 'C', 'P': P, 'peaks': PEAKS, 'others_unchanged': sig0 == sig1, 'edit_s': round(time.time() - t0, 2)}
json.dump(log, open(bpy.path.abspath('//../../../logs/c17_flare.json'), 'w'))
bpy.ops.wm.save_mainfile()
print('C17', log)

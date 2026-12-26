"""DRAFT-BENCH-RES: measure draft percent x samples on locked Unit 2 GEN frames.

Run inside Blender (-b Picture-02-GEN.blend -t 2 -P bench.py) under blender.lock.
Uses the reviewed draft tool's apply_draft (kit preset + percent/samples overrides,
preset_diff refusal) with root=draft/bench-res so nothing lands in a real chunk folder.
Manifest binding is not used: these are measurement stills, not chunk frames.
Never saves the .blend. Writes bench-res/results.json with per-render seconds.
"""
import json, os, sys, time

T_SCRIPT = time.time()
import bpy  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DRAFT = os.path.dirname(HERE)
sys.path.insert(0, DRAFT)
import draft_preset  # noqa: E402

FRAMES = [9, 783, 1485, 1690]
SETTINGS = [(50, 3), (50, 1), (40, 3), (40, 1), (30, 3), (30, 1)]
scene = bpy.context.scene
results = {"blend": bpy.data.filepath, "script_start_epoch": T_SCRIPT, "renders": []}

# Warm-up (discarded): first Cycles render pays kernel/BVH setup that no draft frame pays alone.
folder = draft_preset.apply_draft(scene, 'u2', 'warmup', root=HERE, percent=30, samples=1)
scene.frame_set(9)
scene.render.filepath = os.path.join(folder, 'warmup.png')
t0 = time.perf_counter()
bpy.ops.render.render(write_still=True)
results["warmup_s"] = round(time.perf_counter() - t0, 3)
print('BENCH warmup %.3fs' % results["warmup_s"], flush=True)

for percent, samples in SETTINGS:
    chunk = 'p%ds%d' % (percent, samples)
    folder = draft_preset.apply_draft(scene, 'u2', chunk, root=HERE, percent=percent, samples=samples)
    w = scene.render.resolution_x * percent // 100
    h = scene.render.resolution_y * percent // 100
    for f in FRAMES:
        scene.frame_set(f)
        out = os.path.join(folder, 'f_%04d.png' % f)
        if os.path.exists(out):
            raise SystemExit('BENCH REFUSED: %s exists (stale frame would fake the timing)' % out)
        scene.render.filepath = out
        t0 = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        dt = time.perf_counter() - t0
        if not os.path.exists(out) or os.path.getsize(out) == 0:
            raise SystemExit('BENCH FAILED: no frame written at %s' % out)
        results["renders"].append({"percent": percent, "samples": samples, "width": w, "height": h,
                                   "frame": f, "seconds": round(dt, 3), "bytes": os.path.getsize(out),
                                   "path": os.path.relpath(out, HERE)})
        print('BENCH p%d s%d f%d %.3fs' % (percent, samples, f, dt), flush=True)

results["script_end_epoch"] = time.time()
with open(os.path.join(HERE, 'results.json'), 'w') as fh:
    json.dump(results, fh, indent=1)
print('BENCH DONE', len(results["renders"]), 'renders', flush=True)

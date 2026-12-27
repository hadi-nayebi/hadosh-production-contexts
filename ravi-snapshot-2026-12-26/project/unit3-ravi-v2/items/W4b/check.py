"""W4b in-blend check: run on the W4b blend. Compares each copied curve with its untouched original on every
frame 1..4084, checks values, monotonic ramps (no overshoot/blink), Body==Bounce, fast-renderer fill/direct."""
import bpy, json, sys
out = sys.argv[sys.argv.index('--')+1]
R = {}
for obj, boat in [("Arrowhead.005", "canoe"), ("Arrowhead.011", "hovercraft")]:
    o = bpy.data.objects[obj]; m = o.material_slots[0].material
    assert m.name == f"Map | {boat} | head honey W4b", m.name
    oa = bpy.data.materials[f"Map | {boat} | line"].node_tree.animation_data.action
    na = m.node_tree.animation_data.action
    r = {"material": m.name, "action": na.name, "slots": [s.material.name for s in o.material_slots]}
    outside_maxdiff = 0; changed = set()
    for path in ['nodes["Body"].inputs[0].default_value', 'nodes["Bounce"].inputs[0].default_value']:
        for i in range(4):
            a, b = oa.fcurves.find(path, index=i), na.fcurves.find(path, index=i)
            for f10 in range(10, 40850):   # every 1/10 frame
                f = f10 / 10; d = abs(a.evaluate(f) - b.evaluate(f))
                if d > 1e-7: changed.add(int(f) if f == int(f) else f)
                if (f < 2913 or f > 2944) and d > outside_maxdiff: outside_maxdiff = d
    ints = sorted(x for x in changed if x == int(x))
    r["outside_2913_2944_maxdiff"] = outside_maxdiff
    r["changed_whole_frames"] = [min(ints), max(ints), len(ints)] if ints else []
    vals = {}
    for f in [2912, 2913, 2918, 2923, 2933, 2943, 2944, 2945]:
        body = [na.fcurves.find('nodes["Body"].inputs[0].default_value', index=i).evaluate(f) for i in range(3)]
        bounce = [na.fcurves.find('nodes["Bounce"].inputs[0].default_value', index=i).evaluate(f) for i in range(3)]
        assert max(abs(x - y) for x, y in zip(body, bounce)) < 1e-9
        fill = [0.36 * x for x in bounce]; direct = [k * x for k, x in zip((.91355, .8497, .7492), body)]
        vals[f] = {"body": [round(x, 5) for x in body], "fast_fill": [round(x, 4) for x in fill], "fast_direct": [round(x, 4) for x in direct]}
    r["values"] = vals
    # monotonic per channel in 2913..2923 (up/down toward honey) and 2923..2944, sampled at 1/10 frame
    mono = True
    for i in range(3):
        fc = na.fcurves.find('nodes["Body"].inputs[0].default_value', index=i)
        for lo, hi in [(2913, 2923), (2923, 2944)]:
            s = [fc.evaluate(lo + k / 10) for k in range((hi - lo) * 10 + 1)]
            sign = 1 if s[-1] >= s[0] else -1
            if any(sign * (s[k+1] - s[k]) < -1e-7 for k in range(len(s) - 1)): mono = False
            if max(s) > max(s[0], s[-1]) + 1e-7 or min(s) < min(s[0], s[-1]) - 1e-7: mono = False
    r["monotonic_no_overshoot"] = mono
    R[obj] = r
# both heads identical at every frame
ca = bpy.data.materials["Map | canoe | head honey W4b"].node_tree.animation_data.action
ha = bpy.data.materials["Map | hovercraft | head honey W4b"].node_tree.animation_data.action
R["heads_match_2900_2960_maxdiff"] = max(abs(ca.fcurves.find(p, index=i).evaluate(f) - ha.fcurves.find(p, index=i).evaluate(f))
    for p in ['nodes["Body"].inputs[0].default_value', 'nodes["Bounce"].inputs[0].default_value'] for i in range(3) for f in range(2900, 2961))
json.dump(R, open(out, 'w'), indent=1); print("CHECK DONE")

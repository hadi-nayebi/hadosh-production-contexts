"""Attribute every newly rendered frame to the change(s) that made it differ from Cut 13.
Evaluates all curves in both blends: v4 at frame f vs original at the pre-pause frame W^-1(f)."""
import bpy, json, sys, os
mode = sys.argv[-1]
sc = bpy.context.scene
C3, S4A, S4B, C6, C8 = 492, 518, 597, 776, 1212
def W(x):
    y = x
    if x > C3: y += 13
    if x > S4A: y += 53 * min(1.0, (x - S4A) / (S4B - S4A))
    if x > C6: y += 27
    if x > C8: y += 13
    return y
def Winv(y):
    lo, hi = 0.0, 1400.0
    for _ in range(60):
        m = (lo + hi) / 2
        if W(m) < y: lo = m
        else: hi = m
    return hi
plan = json.load(open('work/plan.json'))
frames = plan['render']
out = {}
for f in frames:
    t = f if mode == 'new' else Winv(f)
    vals = {}
    for act in bpy.data.actions:
        for c in act.fcurves:
            vals[act.name + '|' + c.data_path + '|' + str(c.array_index)] = round(c.evaluate(t), 5)
    out[f] = dict(t=t, vals=vals)
json.dump(out, open('/tmp/attr-%s.json' % mode, 'w'))

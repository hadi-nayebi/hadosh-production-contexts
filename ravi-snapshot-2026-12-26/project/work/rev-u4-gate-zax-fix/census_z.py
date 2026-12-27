"""REV-U4-GATE-ZAX-FIX census: every rendered (MESH/CURVE/FONT, or instancer EMPTY) object in the real v3
dump that is a Z-axis part -- descendant of 'B036 | Speed axis', or a name containing spindle / speed axis /
'z spindle' / 'z+ ruler' / 'z- ruler' / GridZ -- classified by the gate's own KIT_Z_PAT / Z_PAT.
Prints count_outside = Z parts the gate does not judge."""
import os, sys, json, re
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "unit4-build"))
import gate_u4_gen as g
objs = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))["objects"]
by = {o["name"]: o for o in objs}
ROOT = "B036 | Speed axis"
BROAD = re.compile(r"(?i)spindle|speed axis|gridz|z spindle|z[+-] ruler")


def under(n):
    seen = set()
    while n and n not in seen:
        seen.add(n)
        if n == ROOT:
            return True
        n = (by.get(n) or {}).get("parent")
    return False


rows, outside = [], []
for o in objs:
    n, t = o["name"], o.get("type")
    if not (under(n) or BROAD.search(n)):
        continue
    if g.KIT_Z_PAT.search(n):
        cls = "kit"
    elif g.Z_PAT.search(n) and t in ("MESH", "CURVE", "FONT"):
        cls = "story"
    elif t in ("MESH", "CURVE", "FONT"):
        cls = "OUTSIDE"
        outside.append(n)
    else:
        cls = "non-render (%s)" % t
    rows.append((cls, n, t, o.get("parent")))
for r in rows:
    print("%-18s %-40r %-6s parent=%r" % r)
print("census objects %d; outside the gate's Z sets: count_outside %d %s" % (len(rows), len(outside), outside))

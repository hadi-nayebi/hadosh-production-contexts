"""REV-U3-SPEC-SKELETON probe: builder-consumed literals in the skeleton must fail check() when mutated.
Consumers: kit/build_unit.py L0 (render: frame_start, look, exposure, gamma, film_transparent, view_transform),
L1 (sets.library.path/collection), L2 (assets.library), kit/fades.py (property sz_fade)."""
import copy, glob, os, sys
SP = os.path.expanduser("~/workspace/projects/section-zero-blender/unit3-build/spec")
sys.path.insert(0, SP)
import check_skeleton as C
spec = C.load(); u2 = sorted(os.path.basename(p) for p in glob.glob(os.path.join(C.U2, "*.json"))); man = C.manifest_paths()
live = C.check(spec, u2, man); print("LIVE", live or "PASS")
def mut(f, keys, val):
    s = copy.deepcopy(spec); d = s[f]
    for k in keys[:-1]: d = d[k]
    d[keys[-1]] = val; return s
cases = [("render.json", ["frame_start"], 0), ("render.json", ["film_transparent"], True),
         ("render.json", ["exposure"], 1.0), ("render.json", ["gamma"], 2.2), ("render.json", ["look"], "High Contrast"),
         ("render.json", ["view_transform"], "Filmic"), ("render.json", ["percent"], 50), ("render.json", ["motion_blur"], True),
         ("sets.json", ["library", "path"], "kit/assets/other.blend"), ("sets.json", ["library", "collection"], "Nope"),
         ("assets.json", ["library"], "unit2-build/assets/u2_props.blend"), ("fades.json", ["property"], "alpha"),
         ("leaders.json", ["items", 1, "enter", "mode"], "grow"), ("leaders.json", ["items", 2, "enter", "mode"], "grow"),
         ("arrows.json", ["history_axis", 0, "head"], "doubled"), ("sound.json", ["mix", "score"], "/tmp/x.wav")]
caught = 0
for f, k, v in cases:
    r = C.check(mut(f, k, v), u2, man); ok = bool(r); caught += ok
    print("CAUGHT " if ok else "MISSED ", f, ".".join(map(str, k)), "=", v)
print(f"{caught}/{len(cases)} caught")

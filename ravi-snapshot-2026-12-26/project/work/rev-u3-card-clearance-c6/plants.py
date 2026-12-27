#!/usr/bin/env python3
"""Own plants for REV-U3-CARD-CLEARANCE-C6. Real copies (shutil.copyfile,
inode asserted different), blends symlinked read-only, live dump untouched.
1 honest control on copy -> 0 hits
2 settled overlap: Map pin|hovercraft origin := Rim|speedboat origin
  f3500-3510 -> class A hit for that pair
3 NaN pin origin one frame -> refusal by name (non-finite gap)
4 missing dump dir -> refusal by name
"""
import importlib.util, json, os, shutil, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
HERE = os.path.join(PROJ, "work/rev-u3-card-clearance-c6")
SCRATCH = os.path.join(HERE, "scratch")
spec = importlib.util.spec_from_file_location(
    "probe", os.path.join(PROJ, "work/u3-card-clearance-c5c6/probe.py"))
probe = importlib.util.module_from_spec(spec); spec.loader.exec_module(probe)

def setup(root, with_dump=True):
    dd = os.path.join(root, "unit3-build/dump-gen-c06")
    os.makedirs(os.path.join(root, "unit3-build/assets"), exist_ok=True)
    for src, dst in [
        ("unit3-build/Picture-03-GEN-c06.blend",
         "unit3-build/Picture-03-GEN-c06.blend"),
        ("unit3-build/assets/u3_props.blend",
         "unit3-build/assets/u3_props.blend")]:
        d = os.path.join(root, dst)
        if os.path.islink(d):
            os.unlink(d)
        if not os.path.isfile(d):
            shutil.copyfile(os.path.join(PROJ, src), d)
            assert os.stat(os.path.join(PROJ, src)).st_ino != os.stat(d).st_ino
    if with_dump:
        os.makedirs(dd, exist_ok=True)
        for f in os.listdir(os.path.join(PROJ, "unit3-build/dump-gen-c06")):
            if f.startswith("gen."):
                s = os.path.join(PROJ, "unit3-build/dump-gen-c06", f)
                d = os.path.join(dd, f)
                shutil.copyfile(s, d)
                assert os.stat(s).st_ino != os.stat(d).st_ino, f
    probe.PROJ = root
    return dd

fails = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (" " + detail if detail else ""))
    if not cond:
        fails.append(name)

dd = setup(SCRATCH)
hits, err = probe.analyse("c06", "gen")
check("honest control copy 0 hits", err is None and hits == [], repr(err))

meta = json.load(open(os.path.join(dd, "gen.json")))
keys = meta["keys"]; nf, no = meta["shapes"]["pres.u8"]; f0 = meta["frames"][0] \
    if isinstance(meta.get("frames"), list) else meta.get("f0", 3432)
print("meta frames field:", meta.get("frames"), "f0 used", f0, "nf", nf)
mw = np.memmap(os.path.join(dd, "gen.mw.f32"), dtype="<f4", mode="r+",
               shape=(nf, no, 3, 4))
pin = keys.index("Map pin | hovercraft"); rim = keys.index("Rim | speedboat")
a, b = 3500 - f0, 3510 - f0
mw[a:b + 1, pin, :, 3] = mw[a:b + 1, rim, :, 3]
mw.flush(); del mw
hits, err = probe.analyse("c06", "gen")
a_hits = [h for h in (hits or []) if h[0] == "A"
          and h[1] == "Rim | speedboat" and h[2] == "Map pin | hovercraft"]
check("settled overlap class A", err is None and len(a_hits) == 1
      and a_hits[0][3] == list(range(3500, 3511)),
      repr((err, [(h[0], h[1], h[2], h[3]) for h in (hits or [])])))

mw = np.memmap(os.path.join(dd, "gen.mw.f32"), dtype="<f4", mode="r+",
               shape=(nf, no, 3, 4))
mw[3600 - f0, pin, 0, 3] = np.nan
mw.flush(); del mw
hits, err = probe.analyse("c06", "gen")
check("NaN pin origin refused by name",
      hits is None and err is not None and "non-finite gap" in err, repr(err))

setup(os.path.join(HERE, "scratch-empty"), with_dump=False)
hits, err = probe.analyse("c06", "gen")
check("missing dump refused by name",
      hits is None and err is not None and "NOT proven" in err, repr(err))

print("FAILS", fails)
sys.exit(1 if fails else 0)

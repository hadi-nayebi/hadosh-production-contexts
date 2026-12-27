#!/usr/bin/env python3
"""Reviewer own plants for REV-U3-CARD-CLEARANCE-C5C6.
Scratch tree with COPIED dump (copyfile, inode asserted != live);
live files never written. Each plant runs the builder probe copy
(PROJ patched to scratch) and checks the named outcome."""
import json, os, shutil, subprocess, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.join(HERE, "scratch-proj")
UB = os.path.join(SCR, "unit3-build")
DUMP = os.path.join(UB, "dump-gen-c05")
LIVE_DUMP = os.path.join(PROJ, "unit3-build/dump-gen-c05")

def build_scratch():
    if os.path.isdir(SCR):
        shutil.rmtree(SCR)
    os.makedirs(UB)
    os.makedirs(os.path.join(SCR, "origin-grid"))
    os.symlink(os.path.join(PROJ, "kit"), os.path.join(SCR, "kit"))
    os.symlink(os.path.join(PROJ, "unit2-build"), os.path.join(SCR, "unit2-build"))
    os.symlink(os.path.join(PROJ, "origin-grid/stability"),
               os.path.join(SCR, "origin-grid/stability"))
    for name in os.listdir(os.path.join(PROJ, "unit3-build")):
        if name.endswith(".py"):
            os.symlink(os.path.join(PROJ, "unit3-build", name),
                       os.path.join(UB, name))
    os.symlink(os.path.join(PROJ, "unit3-build/spec"), os.path.join(UB, "spec"))
    os.makedirs(os.path.join(UB, "assets"))
    shutil.copyfile(os.path.join(PROJ, "unit3-build/assets/u3_props.blend"),
                    os.path.join(UB, "assets/u3_props.blend"))
    shutil.copyfile(os.path.join(PROJ, "unit3-build/Picture-03-GEN-c05.blend"),
                    os.path.join(UB, "Picture-03-GEN-c05.blend"))
    os.makedirs(DUMP)
    for name in os.listdir(LIVE_DUMP):
        shutil.copyfile(os.path.join(LIVE_DUMP, name), os.path.join(DUMP, name))
        assert os.stat(os.path.join(DUMP, name)).st_ino != \
            os.stat(os.path.join(LIVE_DUMP, name)).st_ino, name
    src = open(os.path.join(PROJ, "work/u3-card-clearance-c5c6/probe.py")).read()
    src = src.replace('PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")',
                      'PROJ = %r' % SCR)
    assert SCR in src
    open(os.path.join(HERE, "probe_scratch.py"), "w").write(src)

def fresh_dump():
    for name in os.listdir(LIVE_DUMP):
        shutil.copyfile(os.path.join(LIVE_DUMP, name), os.path.join(DUMP, name))

def run(chunk="c05"):
    p = subprocess.run([sys.executable, os.path.join(HERE, "probe_scratch.py"), chunk],
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

def meta():
    return json.load(open(os.path.join(DUMP, "gen.json")))

def mw():
    m = meta(); nf, no = m["shapes"]["pres.u8"]
    return np.memmap(os.path.join(DUMP, "gen.mw.f32"), dtype="<f4",
                     mode="r+", shape=(nf, no, 3, 4)), m

results = []
def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print("%s %s %s" % ("PASS" if cond else "FAIL", name, detail))

build_scratch()

# 1. honest copy: clear, 0 hits (control)
rc, out = run()
check("honest-copy-clear", rc == 0 and "hit pairs by class: {} total 0" in out
      and "worst settled gap overall: 21.2 px" in out, "rc=%d" % rc)

# 2. settled overlap: shift Rim|speedboat origin onto Map pin|hovercraft
#    origin for the whole chunk -> class A must appear
fresh_dump(); a, m = mw()
ci = m["keys"].index("Rim | speedboat"); pi = m["keys"].index("Map pin | hovercraft")
f0 = m["frames"][0]; lo, hi = 2949 - f0, 3461 - f0
shift = (np.asarray(a[lo, pi, :, 3], dtype=np.float64)
         - np.asarray(a[lo, ci, :, 3], dtype=np.float64))
a[lo:hi + 1, ci, :, 3] = (np.asarray(a[lo:hi + 1, ci, :, 3], dtype=np.float64)
                          + shift).astype("<f4")
a.flush(); del a
rc, out = run()
check("settled-overlap-class-A", rc == 0 and "'A':" in out
      and "class A Rim | speedboat vs Map pin | hovercraft" in out,
      [l for l in out.splitlines() if "class" in l][:3])

# 3. transient overlap: same shift on 2 frames only -> class B, never A
fresh_dump(); a, m = mw()
mid = lo + 200
a[mid:mid + 2, ci, :, 3] = (np.asarray(a[mid:mid + 2, ci, :, 3], dtype=np.float64)
                            + shift).astype("<f4")
a.flush(); del a
rc, out = run()
check("transient-overlap-class-B", rc == 0 and "'B':" in out and "'A':" not in out,
      [l for l in out.splitlines() if "class" in l][:3])

# 4. NaN pin origin one frame -> refuse by name, no clear claim
fresh_dump(); a, m = mw()
a[lo + 10, pi, 0, 3] = np.float32("nan"); a.flush(); del a
rc, out = run()
check("nan-gap-refused", rc == 2 and "REFUSED by name: non-finite gap" in out,
      "rc=%d" % rc)

# 5. census broken: rename one Rim key in header -> refuse 11 covers
fresh_dump(); m = meta()
m["keys"][m["keys"].index("Rim | yacht")] = "Rim | yachtX"
json.dump(m, open(os.path.join(DUMP, "gen.json"), "w"))
rc, out = run()
check("census-refused", rc == 2 and "subject census 11 covers" in out, "rc=%d" % rc)

# 6. blend/dump sha binding broken -> refuse by name
fresh_dump(); m = meta(); m["sha256_before"] = "0" * 64
json.dump(m, open(os.path.join(DUMP, "gen.json"), "w"))
rc, out = run()
check("sha-binding-refused", rc == 2 and "!= dump header" in out, "rc=%d" % rc)

# 7. C6 absent in scratch -> refuse by name rc2 (the live claim)
rc, out = run("c06")
check("c06-absent-refused", rc == 2 and "card clearance NOT proven for c06" in out,
      "rc=%d" % rc)

# 8. C6 dump dir present but empty -> must not claim clear (fail closed)
os.makedirs(os.path.join(UB, "dump-gen-c06"))
rc, out = run("c06")
check("c06-empty-fails-closed", rc != 0 and "total 0" not in out,
      "rc=%d tail=%s" % (rc, out.strip().splitlines()[-1][:120] if out.strip() else ""))
shutil.rmtree(os.path.join(UB, "dump-gen-c06"))

# 9. bogus chunk arg -> refuse
rc, out = run("c99")
check("bogus-arg-refused", rc == 2 and "REFUSED by name: usage" in out, "rc=%d" % rc)

print("PLANTS %d/%d PASS" % (sum(1 for _, ok in results if ok), len(results)))
sys.exit(0 if all(ok for _, ok in results) else 1)

"""REV-U3-SPEC-SKELETON-2 probe: music score pin vs clean-music plan. Read-only."""
import sys, os, json, copy, hashlib
SPEC = os.path.expanduser("~/workspace/projects/section-zero-blender/unit3-build/spec")
ROOT = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, SPEC)
import check_skeleton as C
base = C.load()
score = base["sound.json"]["mix"]["score"]
print("pinned score:", score)
print("clean-music PLAN.md:72 'Do not take the bed from the Cut 16 film bed or the old score files.'")
print("FOUND.md:11 Units 3 and 4 scores have the shutter added; FOUND.md:60 u3-clean-part.wav = u3-score.wav with shutter removed")
clean = os.path.join(ROOT, "clean-music/units/u3-clean-bed.wav")
print("old score mtime", os.path.getmtime(score) if os.path.isabs(score) else None, "clean bed exists", os.path.exists(clean))
def run(spec):
    for name in ("check", "check_all", "run_checks", "problems"):
        if hasattr(C, name):
            return getattr(C, name)(spec)
    raise SystemExit("no check entry")
print("entry points:", [n for n in dir(C) if not n.startswith("_")][:40])
import glob
u2_files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(C.U2, "*.json")))
live = C.check(base, u2_files)
print("LIVE check problems:", len(live))
good = copy.deepcopy(base)
good["sound.json"]["mix"]["score"] = clean
fixed = C.check(good, u2_files)
print("CORRECT clean bed refused by check:", [p for p in fixed][:3])
both = [k for k in ("shutter",) if k in base["sound.json"]["mix"]]
print("spec also declares separate shutter strip:", both, "-> old score + shutter strip = shutter twice")
print("RESULT: HOLE" if not live and fixed else "RESULT: no hole")

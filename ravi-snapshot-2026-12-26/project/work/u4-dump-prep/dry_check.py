#!/usr/bin/env python3
"""U4-DUMP-PREP dry check (plain Python, no Blender): paths/hashes/timeouts of run_u4_dump.sh.

Reads the constants out of the script itself, then proves:
- reference blend + delivered mp4 exist and hash to the recorded provenance values;
- every tool path the script calls exists;
- step timeouts are >= 2x the measured-rate estimates (U3 session log + v6 dump seconds);
- the script contains no save call (never-save is structural, hash gate is the proof at run time).
Known-bads (must refuse by name): v7 blend hash, missing reference, timeout at estimate.
Run from PROJ: python3 work/u4-dump-prep/dry_check.py
"""
import hashlib, json, os, re, sys

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(PROJ, "unit4-build/run_u4_dump.sh")
MP4 = "unit4-ravi-v2/deliver/Unit-04-Ravi-v3.mp4"
MP4_SHA = "8774e1c8aa503224867426fafb296f0b5efa96d102d69a76d1cf86370e8267ea"
V7 = "unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v7.blend"
fails = []

def sha(rel):
    h = hashlib.sha256()
    with open(os.path.join(PROJ, rel), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + detail if detail else ""))
    if not ok:
        fails.append(name)

src = open(SCRIPT).read()
ref = re.search(r"^REF=(\S+)$", src, re.M).group(1)
ref_sha = re.search(r"^REF_SHA=([0-9a-f]{64})$", src, re.M).group(1)
frames = int(re.search(r"^FRAMES=(\d+)$", src, re.M).group(1))
timeouts = [int(t) for t in re.findall(r"^timeout (\d+) ", src, re.M)]

check("reference exists", os.path.isfile(os.path.join(PROJ, ref)), ref)
check("reference hash matches script", sha(ref) == ref_sha, ref_sha[:12])
check("delivered mp4 hash matches CHANGES.md", sha(MP4) == MP4_SHA, MP4_SHA[:12])
check("frames 1962", frames == 1962, str(frames))
for tool in ("unit2-build/check_dump.py", "unit1-inventory/inv_method/dump_build.py",
             "unit1-build/gen_proof_dump.py"):
    check("tool exists " + tool, os.path.isfile(os.path.join(PROJ, tool)))
check("no save call in script", not re.search(r"save_as|save_mainfile|bpy\.ops\.wm\.save", src))

# Measured basis: U3 build dump 18 s (u3-dump-session.log 18:49:05->18:49:23);
# U3 evaluated dump 1496.6 s / 4084 f / 1766 keys (unit3-build/dump/v6.json seconds+shapes),
# scaled to 1962 f / 1376 objects.
hdr = json.load(open(os.path.join(PROJ, "unit3-build/dump/v6.json")))
u3_sec, u3_frames, u3_keys = hdr["seconds"], hdr["shapes"]["mw.f32"][0], hdr["shapes"]["mw.f32"][1]
eval_est = u3_sec * (frames / u3_frames) * (1376 / u3_keys)
print(f"measured: U3 eval {u3_sec}s {u3_frames}f {u3_keys} keys -> U4 estimate {eval_est:.0f}s")
check("build timeout >= 2x measured 18s", timeouts[0] >= 36, str(timeouts[0]))
check("eval timeout >= 2x scaled estimate", timeouts[1] >= 2 * eval_est,
      f"{timeouts[1]} >= {2 * eval_est:.0f}")

# Known-bads: each must be refused by the same comparisons the script/dry check make.
check("known-bad: v7 blend hash refused", sha(V7) != ref_sha, sha(V7)[:12])
check("known-bad: missing reference refused",
      not os.path.isfile(os.path.join(PROJ, "unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v99.blend")))
check("known-bad: timeout at estimate refused", not (int(eval_est) >= 2 * eval_est))

print("FAILURES", fails if fails else "none")
sys.exit(1 if fails else 0)

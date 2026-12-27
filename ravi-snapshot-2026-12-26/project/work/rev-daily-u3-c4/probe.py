#!/usr/bin/env python3
"""REV-DAILY-U3-C4 own probe: delivered bytes, parts, classification binding, hostile."""
import hashlib, json, os, subprocess, sys, tempfile, wave

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
YF = os.path.expanduser("~/workspace/your_files/unit3-c4")
fails = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + detail if detail else ""))
    if not ok: fails.append(name)
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

expect = {
 "Unit-03-C4-draft.mp4": "1c7c1053091fa1d6fcc3504f55249448be405bff3708c75adc75cdb4d0558fd3",
 "Units-01-02-03C1C2C3C4-joined-draft.mp4": "d43e38749f8955470db3d259a9084aa858578ad9f25590999b96033d929668ea",
 "Unit-03-C4-still-f2774.png": "4f5197a8a761c3053e862b99f82747528f2150068632f34467d6f018732fe29c",
}
for name, want in expect.items():
    got = sha(os.path.join(YF, name))
    check(f"delivered sha {name}", got == want, got[:8])
    work = os.path.join(PROJ, "work/daily-u3-c4", name)
    if os.path.exists(work):
        check(f"gate copy == work {name}", sha(work) == want)

# joined parts by SHA vs locked-parts + deliveries
asm = json.loads(open(os.path.join(PROJ, "work/daily-u3-c4/assemble-joined.log")).read().split("DRAFT OK ",1)[1])
locked = {p["sha256"] for p in json.load(open(os.path.join(PROJ,"draft/locked-parts.json")))["parts"]}
check("locked U1/U2 parts in joined", locked <= set(asm["part_sha256"]), str(sorted(s[:8] for s in locked)))
for path, want in zip(asm["parts"], asm["part_sha256"]):
    check(f"part bytes {os.path.basename(path)}", sha(path) == want, want[:8])
check("joined frames sum", asm["frames"] == 1356+2748+842+460+886+760 == 7052)
check("C4 part == delivered C4", asm["part_sha256"][-1] == expect["Unit-03-C4-draft.mp4"])

# classification binding
cls = json.load(open(os.path.join(PROJ, "draft/u3/c04/gate-classification.json")))
from collections import Counter
c = Counter(p["class"] for p in cls["pairs"])
check("classification 19B+5C no A", c == Counter({"B":19,"C":5}), str(dict(c)))
check("judgment pending-hadi", cls["judgment"] == "pending-hadi")
check("classifier/reviewer", (cls["classified_by"], cls["reviewed_by"]) ==
      ("U3-CARD-CLEARANCE-C4", "REV-U3-CARD-CLEARANCE-C4"))
check("every pair reason non-empty", all(p.get("reason","").strip() for p in cls["pairs"]))
check("pairs unique", len({(p["card"],p["point"]) for p in cls["pairs"]}) == len(cls["pairs"]))
fc = json.load(open(os.path.join(PROJ, "draft/u3/c04/film-checks.json")))
verdicts = {k: v["verdict"] for k, v in fc["checks"].items()}
check("film checks PASS/PASS/FAIL(open)", verdicts.get("draft-frames")=="PASS"
      and verdicts.get("every-frame-compare")=="PASS" and verdicts.get("unit-gate")=="FAIL", str(verdicts))
man = os.path.join(PROJ, "draft/u3/c04/manifest.json")
check("checks manifest == live manifest", all(v.get("manifest_sha256")==sha(man) for v in fc["checks"].values()))
check("classification manifest == live", cls["manifest_sha256"] == sha(man))
check("classification blend == checks blend", cls["blend_sha256"] ==
      fc["checks"]["draft-frames"]["blend_sha256"])
for log in ("deliver-c04.log", "deliver-joined.log"):
    txt = open(os.path.join(PROJ, "work/daily-u3-c4", log)).read()
    check(f"{log} classified line verbatim", "FILM GATE CLASSIFIED FAIL: u3 c04: unit-gate FAIL (G11) "
          "delivered for Hadi judgment: 19 class B + 5 class C" in txt and "judgment pending-hadi" in txt)

# joined audio read-only (builder command rewrites wav; verify bytes/proof instead)
proof = json.load(open(os.path.join(PROJ, "work/daily-u3-c4/joined-audio-proof.json")))
wavp = os.path.join(PROJ, "unit3-build/audio/units-01-03c1c2c3c4-joined.wav")
check("joined wav sha == proof", sha(wavp) == proof["sha256"], proof["sha256"][:8])
import struct
raw = open(wavp, "rb").read(4096)
assert raw[:4] == b"RIFF"
sr = struct.unpack("<I", raw[24:28])[0]; block = struct.unpack("<H", raw[32:34])[0]
# data chunk size: scan chunks
off, n = 12, None
data = open(wavp, "rb").read()
while off + 8 <= len(data):
    cid, size = data[off:off+4], struct.unpack("<I", data[off+4:off+8])[0]
    if cid == b"data": n = size // block; break
    off += 8 + size + (size % 2)
check("wav samples = 7052 frames @48k", n == 11283200 == 7052*1600 and sr == 48000, f"{n} {sr}")
check("proof voice residual tiny", proof["voice_residual_max"] < 1e-6 and proof["identical_to_full_joined_before_fade"])

# hostile: bogus delivery report refused, nothing copied
with tempfile.TemporaryDirectory() as td:
    rep = os.path.join(td, "bogus.mp4.report.json")
    json.dump({"kind":"chunk","unit":"u3","chunk":"c04"}, open(rep,"w"))
    dest = os.path.join(td, "dest"); os.makedirs(dest)
    r = subprocess.run([sys.executable, os.path.join(PROJ,"draft/film_gate.py"), "deliver", rep, dest],
                       capture_output=True, text=True, cwd=PROJ)
    check("bogus report refused rc!=0 named", r.returncode != 0 and "REFUSED" in (r.stdout+r.stderr),
          f"rc{r.returncode}")
    check("bogus copied nothing", os.listdir(dest) == [])

print("FAILURES", fails if fails else "none")
sys.exit(1 if fails else 0)

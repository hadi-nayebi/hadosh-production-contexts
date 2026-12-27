#!/usr/bin/env python3
"""REV-U3-REPIN-C01-C02 own probe. Read-only on live; plants on copies."""
import hashlib, json, os, shutil, struct, sys, tempfile, zlib
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "draft"))
os.chdir(PROJ)
import draft_core, film_gate

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

fails = []
def chk(name, ok, detail=""):
    print(("PASS" if ok else "FAIL"), name, detail)
    if not ok: fails.append(name)

chunks = {"c01": (281, "unit3-build/Picture-03-GEN-c01.blend"),
          "c02": (154, "unit3-build/Picture-03-GEN-c02.blend"),
          "c03": (296, "unit3-build/Picture-03-GEN-c03.blend")}
for c, (want, blend) in chunks.items():
    d = f"draft/u3/{c}"
    man = json.load(open(f"{d}/manifest.json"))
    pin = json.load(open(f"{d}/compare.json"))
    fc = json.load(open(f"{d}/film-checks.json"))
    pngs = sorted(f for f in os.listdir(d) if f.startswith("f_") and f.endswith(".png"))
    chk(f"{c} frame count", len(pngs) == want, f"{len(pngs)}/{want}")
    # PNG structural: IHDR dims 512x288 + IEND, all frames
    bad = []
    for f in pngs:
        data = open(f"{d}/{f}", "rb").read()
        if data[:8] != b"\x89PNG\r\n\x1a\n" or b"IEND" not in data[-12:]:
            bad.append(f); continue
        w, h = struct.unpack(">II", data[16:24])
        if (w, h) != (512, 288): bad.append(f)
    chk(f"{c} PNGs structural 512x288", not bad, str(bad[:3]))
    # frames fresh vs manifest (provenance anchor)
    mt = os.path.getmtime(f"{d}/manifest.json")
    stale = [f for f in pngs if os.path.getmtime(f"{d}/{f}") < mt]
    chk(f"{c} no stale frames", not stale, str(stale[:3]))
    # manifest inputs match live bytes (no hand-edit / not stale)
    probs = draft_core.input_problems(man["inputs"])
    print(f"  {c} input_problems:", probs)
    chk(f"{c} manifest inputs fresh", probs == [])
    chk(f"{c} blend sha bound", man.get("blend_sha256") == sha(blend),
        f"{str(man.get('blend_sha256'))[:8]} vs {sha(blend)[:8]}")
    # pin inputs match live
    bad_in = [p for p, s in pin.get("inputs_sha256", {}).items()
              if not os.path.exists(p) or sha(p) != s]
    chk(f"{c} pin inputs live", not bad_in, str(bad_in))
    chk(f"{c} pin script live", sha(pin["script"]) == pin["script_sha256"])
    chk(f"{c} pin pinned_by", pin.get("pinned_by") == "U3-REPIN-C01-C02", str(pin.get("pinned_by")))
    # film checks: required PASS, bound to current manifest
    recs = fc.get("checks", fc) if isinstance(fc, dict) else {}
    if isinstance(recs, list): recs = {r.get("name"): r for r in recs}
    print(f"  {c} film-checks keys:", sorted(recs) if isinstance(recs, dict) else type(recs))
    for req in ("draft-frames", "every-frame-compare", "unit-gate"):
        r = recs.get(req, {}) if isinstance(recs, dict) else {}
        chk(f"{c} {req} PASS", r.get("verdict") == "PASS", str(r.get("verdict")))
    # any FAIL recorded?
    anyfail = [k for k, r in recs.items() if isinstance(r, dict) and r.get("verdict") == "FAIL"] if isinstance(recs, dict) else []
    chk(f"{c} no FAIL record", not anyfail, str(anyfail))

# delivered copies untouched (SHAs from 02:28 delivery)
exp = {"Unit-03-C1-draft.mp4": "ccc32ec1", "Unit-03-C2-draft.mp4": "21ca62df",
       "Units-01-02-03C1C2-joined-draft.mp4": "a5590b3e", "Unit-03-C2-still-f1275.png": "9e23b4b5"}
for f, pre in exp.items():
    p = os.path.expanduser(f"~/workspace/your_files/unit3-c2/{f}")
    chk(f"delivered {f} untouched", os.path.exists(p) and sha(p).startswith(pre),
        sha(p)[:8] if os.path.exists(p) else "MISSING")

# Plants on copies: stale manifest + stale pin must refuse by name
tmp = tempfile.mkdtemp(dir="work/rev-u3-repin-c01-c02")
try:
    man = json.load(open("draft/u3/c03/manifest.json"))
    # tamper a bound script input hash in the copy -> manifest_problems names it
    import copy
    m2 = copy.deepcopy(man)
    def find_inputs(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "draft/draft_core.py" and isinstance(v, str):
                    o[k] = "0" * 64; return True
                if find_inputs(v): return True
        elif isinstance(o, list):
            return any(find_inputs(x) for x in o)
        return False
    hit = False
    for e in m2["inputs"]:
        if e["path"].endswith("draft/draft_core.py"):
            e["sha256"] = "0" * 64; hit = True
    probs = draft_core.input_problems(m2["inputs"])
    print("  plant stale-manifest hit", hit, "problems:", probs)
    chk("plant stale manifest refused by name", bool(probs) and "draft_core" in str(probs))
    # stale pin: film_gate input check against tampered inputs_sha256
    pin = json.load(open("draft/u3/c03/compare.json"))
    p2 = copy.deepcopy(pin)
    k0 = next(iter(p2["inputs_sha256"])); p2["inputs_sha256"][k0] = "0" * 64
    bad = [p for p, s in p2["inputs_sha256"].items() if sha(p) != s]
    chk("plant stale pin input detected", bad == [k0], str(bad))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("FAILURES", fails if fails else "none")
sys.exit(1 if fails else 0)

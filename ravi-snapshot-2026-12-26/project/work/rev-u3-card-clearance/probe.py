"""REV-U3-CARD-CLEARANCE own probe: independent census + G9 shaft convention."""
import os, sys
import numpy as np
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, "unit3-build"))
import gate_u3_gen as gate

HUB = np.array([0.1, -0.58, 0.1442])
fails = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (" " + detail if detail else ""))
    if not cond: fails.append(name)

# 1. Independent drawn census (own rule from raw arrays, not Dump.drawn)
def census(dump_dir, label):
    meta, mw, pres, col, ch = gate.load_dump(os.path.join(PROJ, dump_dir), label)
    keys = meta["keys"]; f0 = meta["frames"][0]
    out = {}
    for i, k in enumerate(keys):
        if not (isinstance(k, str) and k.startswith("Rim | ")): continue
        scale = np.linalg.norm(np.asarray(mw[:, i, :, :3], dtype=np.float64), axis=1)
        drawn = (np.asarray(pres[:, i]) > 0) & (np.asarray(col[:, i, 3], dtype=np.float64) > 0.05) & (scale.max(axis=1) > 0.01)
        idx = np.nonzero(drawn)[0]
        out[k] = (len(idx), int(f0 + idx[0]) if len(idx) else None, int(f0 + idx[-1]) if len(idx) else None)
    return out

for dd in ("unit3-build/dump-gen", "unit3-build/dump-gen-c02", "unit3-build/dump-gen-c03"):
    rows = census(dd, "gen")
    boats = {k: v for k, v in rows.items() if k != "Rim | slip"}
    check(f"{dd} GEN 0 boat cards", all(v[0] == 0 for v in boats.values()) and len(boats) == 12,
          f"boats={len(boats)} slip={rows.get('Rim | slip')}")
rows = census("unit3-build/dump-gen", "v6")
boats = {k: v for k, v in rows.items() if k != "Rim | slip"}
total = sum(v[0] for v in boats.values())
first = min(v[1] for v in boats.values()); last_first = max(v[1] for v in boats.values())
check("v6 12 boat cards, 18898 frames, first f2471, last-first f2563, all to 4084",
      len(boats) == 12 and total == 18898 and first == 2471 and last_first == 2563
      and all(v[2] == 4084 for v in boats.values()),
      f"total={total} first={first} last_first={last_first}")

# 2. G9 flag: GEN c03 shaft origins vs hub; v6 shaft origin convention
def shafts(dump_dir, label):
    meta, mw, pres, col, ch = gate.load_dump(os.path.join(PROJ, dump_dir), label)
    keys = meta["keys"]; res = {}
    for i, k in enumerate(keys):
        if not (isinstance(k, str) and k.startswith("Shaft | ")): continue
        scale = np.linalg.norm(np.asarray(mw[:, i, :, :3], dtype=np.float64), axis=1)
        drawn = (np.asarray(pres[:, i]) > 0) & (np.asarray(col[:, i, 3], dtype=np.float64) > 0.05) & (scale.max(axis=1) > 0.01)
        if not drawn.any(): continue
        org = np.asarray(mw[drawn, i, :, 3], dtype=np.float64)
        basis = np.asarray(mw[drawn, i, :, :3], dtype=np.float64)  # columns
        res[k] = (int(drawn.sum()), float(np.linalg.norm(org - HUB, axis=1).max()),
                  [float(np.linalg.norm(basis[:, :, c], axis=1).max()) for c in range(3)])
    return res

gen = shafts("unit3-build/dump-gen-c03", "gen")
for k, (n, off, cols) in sorted(gen.items()):
    print(f"  GEN {k}: drawn {n} f, origin max off hub {off:.3e} u, basis col norms max {[round(c,4) for c in cols]}")
check("GEN c03 every shaft origin == hub (tail at origin)",
      len(gen) == 5 and all(v[1] < 1e-6 for v in gen.values()))
v6 = shafts("unit3-build/dump-gen", "v6")
for k, (n, off, cols) in sorted(v6.items()):
    print(f"  v6 {k}: drawn {n} f, origin max off hub {off:.4f} u, basis col norms max {[round(c,4) for c in cols]}")

# 3. Hostile: census missing dir/label refuse by name (builder census fn)
sys.path.insert(0, os.path.join(PROJ, "work/u3-card-clearance"))
import census as bcensus
for dd, lab in (("unit3-build/no-such-dump", "gen"), ("unit3-build/dump-gen", "nope")):
    try:
        bcensus.census(dd, lab); check(f"census {dd}/{lab} refuses", False, "no refusal")
    except SystemExit as e:
        check(f"census {dd}/{lab} refuses by name", "refused:" in str(e), str(e))

print("FAILURES", fails if fails else "none")
sys.exit(1 if fails else 0)

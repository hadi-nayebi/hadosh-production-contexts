"""REV-U4-GATE-ZAX-FIX unseen plants: real v3 C1 slice fixture (same as gate selftest), plants the
builder never wrote. Read-only: imports gate_u4_gen, writes nothing."""
import os, sys, json
import numpy as np
U4 = os.path.expanduser("~/workspace/projects/section-zero-blender/unit4-build")
sys.path.insert(0, U4)
import gate_u4_gen as g
GA = g.GA
hubfill = json.load(open(os.path.join(U4, "spec-hub-fill.json")))["hub"]["point"]
cfg = dict(grid_name="Grid \u2022 size and history", hub=[float(v) for v in hubfill],
           size=0.943098539, appear=40, leave=1962 + GA.DEFAULT_EXIT,
           window=(40 + GA.ALPHA_IN, 1962), alpha_min=0.9, scale_min=0.9 * 0.943098539,
           desk_words={"decision": "omit"}, boats=["galleon", "yacht", "speedboat", "houseboat", "cutter"],
           z_axis=False, z_from=g.ref_z_intro(), hist_ids=["B023 EARLIER", "B023 RECENT"])
vmeta, vmw, vpres, vcol, vch = g.load_dump(*g.REF_DUMP)
lo, hi = 1, 680
KIT_SP, KIT_INST = "GridZ | spindle", "Origin grid | " + cfg["grid_name"] + " | z spindle"
KIT_RUL = "Origin grid | " + cfg["grid_name"] + " | z+ ruler"
keys = list(vmeta["keys"]) + [KIT_SP, KIT_INST, KIT_RUL, g.GRID_GEN]
nf, no, nv = hi - lo + 1, len(keys), len(vmeta["keys"])
mw = np.zeros((nf, no, 3, 4)); mw[:, :nv] = vmw[lo - 1:hi]
pres = np.zeros((nf, no), dtype=np.uint8); pres[:, :nv] = vpres[lo - 1:hi]
col = np.ones((nf, no, 4)); col[:, :nv] = vcol[lo - 1:hi]
ch = np.asarray(vch[lo - 1:hi], dtype=np.float64)
gi = no - 1
mw[:, gi, :, :3] = np.eye(3) * cfg["size"]; mw[:, gi, :, 3] = cfg["hub"]
pres[cfg["appear"] - 1:, gi] = 1
col[:, gi, 3] = 0.0
col[cfg["appear"] - 1:, gi, 3] = np.clip(np.arange(nf - cfg["appear"] + 1) / GA.ALPHA_IN, 0, 1)
raw_keys = list(keys)
keys = ["desk-stripped %d" % i if any(n == k or n.startswith(k + " |") or n.startswith(k + "#")
                                      for k in g.DESK_KEYS) else n for i, n in enumerate(keys)]
types = {k: (vmeta["types"].get(r, "MESH")) for k, r in zip(keys, raw_keys)}
types[KIT_INST] = "EMPTY"; types[KIT_RUL] = "MESH"


def run(fn=None, c=None, kk=None):
    m2, p2, c2 = mw.copy(), pres.copy(), col.copy()
    if fn:
        fn(m2, p2, c2)
    meta = dict(vmeta, keys=kk or keys, types=dict(types, **{k: "MESH" for k in (kk or []) if k not in types}),
                frames=[lo, hi], not_evaluated=[], late_keys=[], unreadable={}, shapes={"pres.u8": [nf, no]})
    rows = g.check(meta, m2, p2, c2, ch, c or cfg, rng=(lo, hi))[0]
    return [r for r in rows if r[0] == "ZAX"][0]


zi = keys.index(g.Z_REF); ki = keys.index(KIT_SP); kr = keys.index(KIT_RUL)
ah = keys.index("Arrowhead")


def on(k, f0, f1=hi):
    def fn(m2, p2, c2):
        m2[f0 - 1:f1, k, :, :3] = np.eye(3) * cfg["size"]; m2[f0 - 1:f1, k, :, 3] = cfg["hub"]
        p2[f0 - 1:f1, k] = 1; c2[f0 - 1:f1, k, 3] = 1.0
    return fn


def hide(ks, f0, f1):
    def fn(m2, p2, c2):
        for k in ks:
            p2[f0 - 1:f1, k] = 0
    return fn


def early(k, f0=41):
    def fn(m2, p2, c2):
        m2[f0 - 1:57, k] = m2[57, k]; p2[f0 - 1:57, k] = 1; c2[f0 - 1:57, k] = c2[57, k]
    return fn


# GEN kit-arrow route naming: rename the story spindle + head to arrow_layer names (history kind)
gen_names = list(keys)
gen_names[zi] = "Rod | B036 | Speed axis"; gen_names[ah] = "Arrowhead | B036 | Speed axis"
alt_names = list(keys)
alt_names[zi] = "Rod | B036 Speed axis"; alt_names[ah] = "Arrowhead | B036 Speed axis"

cases = [
    ("control: real v3, z_axis false", None, None, None, True),
    ("PLANT kit GridZ | spindle drawn ONLY f600", on(ki, 600, 600), None, None, False),
    ("PLANT kit z+ ruler drawn f300-320 (z_axis false)", on(kr, 300, 320), None, None, False),
    ("PLANT story Z hidden f58-88 (drawn from f89)", hide([zi, ah], 58, 88), None, None, False),
    ("PLANT story Z hidden f58-87 (drawn from f88, inside grace)", hide([zi, ah], 58, 87), None, None, True),
    ("PLANT only Arrowhead (unnamed head) drawn early f41", early(ah), None, None, None),
    ("GEN names 'Rod/Arrowhead | B036 | Speed axis', right timing", None, None, gen_names, True),
    ("GEN names 'Rod/Arrowhead | B036 | Speed axis', rod early f41", early(zi), None, gen_names, False),
    ("GEN names, only arrowhead early f41", early(ah), None, gen_names, False),
    ("GEN names, Z hidden f58-88", hide([zi, ah], 58, 88), None, gen_names, False),
    ("alt names 'Rod/Arrowhead | B036 Speed axis', head early f41", early(ah), None, alt_names, False),
]
bad = 0
for name, fn, c, kk, want in cases:
    r = run(fn, c, kk)
    ok = want is None or r[1] == want
    bad += not ok
    print("%s %-62s ZAX %s (want %s) -- %s" % ("ok  " if ok else "BAD ", name, "PASS" if r[1] else "FAIL",
                                              {True: "PASS", False: "FAIL", None: "info"}[want], r[2][-200:]))
print("UNSEEN %d/%d as expected" % (len(cases) - bad, len(cases)))

#!/usr/bin/env python3
"""Reviewer census + unseen plants for REV-U4-TEXT-CARD-ORIENTATION-AUDIT."""
import json, os, re, sys
import numpy as np
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-text-card-orientation-audit"))
import importlib.util
spec = importlib.util.spec_from_file_location(
    "orient", os.path.join(PROJ, "work/u4-text-card-orientation-audit/audit.py"))
O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)

meta = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))
keys, types = meta["keys"], meta["types"]
# synonym census: texty words outside builder regex
builder = re.compile(r"(?i)\b(ink|print|label|text|sign|cover|letter|word|title|caption)\b")
syn = re.compile(r"(?i)\b(glyph|heading|inscription|plaque|legend|annotation|subtitle|callout|tag|banner)\b")
outside = [k for k in keys if types[k] != "FONT" and syn.search(k) and not builder.search(k)]
print("synonym census count_outside", len(outside), outside[:20])
font_keys = [k for k in keys if types[k] == "FONT"]
print("keys", len(keys), "FONT", len(font_keys), "non-FONT", len(keys)-len(font_keys))

nf = 20
cam = np.stack([O.mat([2.0*f/(nf-1),0,0], [(1,0,0),(0,1,0),(0,0,1)]) for f in range(nf)])
pres = np.ones(nf, dtype=np.uint8)
ident = [(0.1,0,0),(0,0.1,0),(0,0,0.1)]
def plant(label, name, body, m, pres_use=None, cam_use=None):
    cls,_ = O.classify(name, body)
    x = O.measure(m, pres if pres_use is None else pres_use,
                  cam if cam_use is None else cam_use)
    v, flags = O.judge(cls, x)
    print(label, "class", cls, "verdict", v, "flags", flags,
          "ang_vis_max %.1f" % x["ang_vis_max"],
          "roll_vis_max %.1f" % x["roll_vis_max"],
          "nvar %.1f" % x["normal_var"], "rot_span", x["rotation_span"],
          "csvar %.4f" % x["csvar"], "cammove %.2f" % x["cammove"],
          "posmove %.2f" % x["posmove"])
    return cls, v, x

# unseen spellings through classify+measure+judge
for name, body in [("Caption | SPEED","SPEED"), ("Glyph | canoe","canoe"),
                   ("Ink | speed","speed"), ("INK | CANOE","canoe"),
                   ("Ink|CANOE.001","canoe"), ("Ink | CANOE#3","canoe"),
                   ("Print | B","B"), ("Cover | English.001","English")]:
    plant("unseen "+name, name, body, np.stack([O.mat([1,0,-3], ident)]*nf))

# upside-down card: facing square, roll 180
plant("upside-down card", "Ink | CANOE.001", "canoe",
      np.stack([O.mat([1,0,-3], [(-0.1,0,0),(0,-0.1,0),(0,0,0.1)])]*nf))
# pinned with jitter: follows camera + 0.05 offset wobble
plant("pinned jitter 0.05", "Ink | CANOE.001", "canoe",
      np.stack([O.mat([2.0*f/(nf-1)+(0.05 if f%2 else -0.05),0,-3], ident)
                for f in range(nf)]))
# reaim while absent: drawn f1-5 aim A, absent 6-15, drawn 16-20 aim B
import math
def rotz_card(deg):
    a = math.radians(deg)
    return [(0.1*math.cos(a),0,-0.1*math.sin(a)),(0,0.1,0),
            (0.1*math.sin(a),0,0.1*math.cos(a))]
ms, pr = [], np.zeros(nf, dtype=np.uint8)
for f in range(nf):
    deg = 0 if f < 5 else (40.0*(f-4)/11 if f < 15 else 40.0)
    ms.append(O.mat([1,0,-3], rotz_card(deg)))
    pr[f] = 1 if (f < 5 or f >= 15) else 0
cls, v, x = plant("reaim while absent", "Ink | CANOE.001", "canoe",
                  np.stack(ms), pres_use=pr)
print("reaim mode would read", "FIXED" if x["normal_var"]<=1 else
      ("ROTATES-ON-SCREEN" if x["rotation_span"]!="never" else "REAIMED-WHILE-ABSENT"))
# prop rotates only while tiny (entrance), fixed settled
ms = []
for f in range(nf):
    if f < 5:
        ms.append(O.mat([1,0,-3], [(0.01*math.cos(f),0,-0.01*math.sin(f)),
                                   (0,0.01,0),(0.01*math.sin(f),0,0.01*math.cos(f))]))
    else:
        ms.append(O.mat([1,0,-3], ident))
plant("prop rotates while tiny", "Print | A", "A", np.stack(ms))
# card edge-on 1 settled frame only
ms = [O.mat([1,0,-3], ident)]*nf
ms[10] = O.mat([1,0,-3], [(0,0,-0.1),(0,0.1,0),(0.1,0,0)])
plant("edge-on 1 frame", "Ink | CANOE.001", "canoe", np.stack(ms))

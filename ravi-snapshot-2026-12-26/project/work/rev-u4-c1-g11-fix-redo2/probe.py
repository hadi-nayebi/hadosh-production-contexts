#!/usr/bin/env python3
"""REV-U4-C1-G11-FIX-REDO2 independent plants: unseen spellings/shapes vs
geometry.validate_head_z / rig_channel_disposition + live census."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "u4-c1-g11-fix-redo"))
import geometry as GEO

ROOT = GEO.ROOT
span = (1, 1962)
filled = json.load(open(os.path.join(GEO.SPEC_COPY, "arrows.json")))
anim = json.load(open(os.path.join(GEO.SPEC_BASIS, "anim.json")))
channels = anim["channels"] + anim.get("static", [])
good = [i for i in filled["map_arrows"]["items"] if i["id"] == "houseboat"][0]["head_z"]

# census: rig channels outside the claimed disposition set, per boat
boats = [i["id"] for i in filled["map_arrows"]["items"]]
claimed = set()
for b in boats:
    claimed |= {(f"Head | {b}", "location", 0), (f"Length | {b}", "scale", 0),
                (f"Head | {b}", "location", 1), (f"Head | {b}", "location", 2),
                (f"Head | {b}", "scale", 0)}
rig_owners = {f"{r} | {b}" for b in boats
              for r in ("Vector", "Length", "Shaft", "Head", "Arrowhead")}
rig = [c for c in channels if c.get("owner") in rig_owners]
bare = [c for c in channels if c.get("owner") == "Arrowhead"]
print(f"census bare 'Arrowhead' owner channels {len(bare)} (history-axis object, not a boat rig)")
outside = [c for c in rig if (c["owner"], c.get("path"), c.get("index")) not in claimed]
print(f"census rig channels {len(rig)} boats {len(boats)} count_outside {len(outside)}")
hz_out = sum(1 for i in filled["map_arrows"]["items"]
             if set(i["head_z"]) != {"interpolation", "keys"}
             or any(not isinstance(k[0], int) or isinstance(k[0], bool)
                    for k in i["head_z"]["keys"]))
print(f"census head_z items {len(boats)} schema_outside {hz_out}")

def trial(label, fn):
    try:
        r = fn()
    except Exception as e:
        print(f"PLANT {label}: refused {type(e).__name__}: {str(e)[:100]}")
    else:
        print(f"PLANT {label}: ACCEPTED -> {str(r)[:100]}")

# unseen head_z spellings/shapes
v = copy.deepcopy(good); v["interpolation"] = "Linear"
trial("interp 'Linear' case", lambda: GEO.validate_head_z(v, span))
v = copy.deepcopy(good); v["keys"][0] = [1, "0.124"]
trial("z as string", lambda: GEO.validate_head_z(v, span))
v = copy.deepcopy(good); v["keys"][0] = [True, 0.124]
trial("frame bool True", lambda: GEO.validate_head_z(v, span))
v = copy.deepcopy(good); v["keys"] = {"1": 0.124}
trial("keys as dict", lambda: GEO.validate_head_z(v, span))
v = copy.deepcopy(good); v["keys"][0] = [1, float("nan")]
trial("z NaN", lambda: GEO.validate_head_z(v, span))
v = copy.deepcopy(good); v["keys"][-1][0] = 1961
trial("last key 1961 < span end", lambda: GEO.validate_head_z(v, span))

# unseen channel spellings/shapes
def disp(chs):
    d = GEO.rig_channel_disposition(chs, "houseboat", span)
    return d["census"]
bad = channels + [{"owner": "Head | houseboat", "path": "Location", "index": 0,
                   "keys": [{"co": [1.0, 0.0], "ipo": "LINEAR"}]}]
trial("path 'Location' case", lambda: disp(bad))
bad = channels + [{"owner": "Shaft | houseboat", "path": "color", "index": 3,
                   "keys": [{"co": [1.0, 1.0], "ipo": "LINEAR"}]}]
trial("Shaft color[3] anim", lambda: disp(bad))
bad = channels + [{"owner": "Vector | houseboat", "path": "rotation_quaternion", "index": 0,
                   "keys": [{"co": [1.0, 1.0], "ipo": "LINEAR"}]}]
trial("root rotation_quaternion anim", lambda: disp(bad))
bad = [dict(c) for c in channels]
for c in bad:
    if c["owner"] == "Head | houseboat" and c["path"] == "location" and c["index"] == 0:
        c = c  # q source made static below via replacement
bad = [c for c in channels if not (c["owner"] == "Head | houseboat"
       and c["path"] == "location" and c["index"] == 0)] + [
    {"owner": "Head | houseboat", "path": "location", "index": 0, "value": 0.6}]
trial("q source static (no keys)", lambda: disp(bad))
bad = channels + [{"owner": "Head|houseboat", "path": "location", "index": 0,
                   "keys": [{"co": [1.0, 9.0], "ipo": "LINEAR"}]}]
trial("owner 'Head|houseboat' no spaces (extra)", lambda: disp(bad))
bad = [c for c in channels if not (c["owner"] == "Head | houseboat"
       and c["path"] == "location" and c["index"] == 1)] + [
    {"owner": "Head | houseboat", "path": "location", "index": True, "value": 0}]
trial("static-rest index bool True for 1", lambda: disp(bad))
bad = channels + [{"owner": "Head | houseboat", "path": "location", "index": 0.0,
                   "keys": [{"co": [1.0, 0.0], "ipo": "LINEAR"}]}]
trial("duplicate q index float 0.0", lambda: disp(bad))
bad = [c for c in channels if not (c["owner"] == "Head | houseboat"
       and c["path"] == "location" and c["index"] == 1)] + [
    {"owner": "Head | houseboat", "path": "location", "index": 1, "keys": [], "value": 0}]
trial("static-rest keys=[] + value", lambda: disp(bad))
bad = channels + [{"owner": "Vector | houseboat", "path": "scale", "index": 0,
                   "value": -1.0},
                  {"owner": "Vector | houseboat", "path": "scale", "index": 1, "value": -1.0},
                  {"owner": "Vector | houseboat", "path": "scale", "index": 2, "value": -1.0}]
trial("s_root static -1 uniform", lambda: disp(bad))
# q key with h1/h2 AUTO (handle types): definition pins _eval_tip_curve semantics
bad = copy.deepcopy(channels)
for c in bad:
    if c["owner"] in ("Head | houseboat", "Length | houseboat"):
        for k in c.get("keys") or []:
            k["h1"] = k["h2"] = "AUTO"
trial("q keys h1/h2 AUTO", lambda: disp(bad))
print("PROBE DONE")

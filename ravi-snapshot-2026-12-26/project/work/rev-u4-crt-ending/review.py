#!/usr/bin/env python3
"""REV-U4-CRT-ENDING independent proof. From PROJ:
python3 work/rev-u4-crt-ending/review.py
Recomputes from live spec + fill (not builder spec-copy except census target),
own projection, exact census classification, plants."""
import copy, json, math, os, sys
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, "kit"))
import numpy as np
import spec_eval as E

AMBER = "Amber • CRT phosphor"; END = 1962; FAIL = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + str(detail) if detail else ""))
    if not ok: FAIL.append(name)
def load(p):
    with open(os.path.join(PROJ, p)) as f: return json.load(f)

fill = load("unit4-build/spec-rows-crt-ending-fill.json")
entries = {e["op"]: e for e in fill["entries"]}
spec_files = sorted(f for f in os.listdir(os.path.join(PROJ, "unit4-build/spec")) if f.endswith(".json"))
live = {f: load(f"unit4-build/spec/{f}") for f in spec_files}
copy_spec = {f: load(f"work/u4-crt-ending/spec-copy/{f}") for f in spec_files}

# ---- camera: apply only dolly tail myself ----
cam_old = live["camera.json"]
cam_new = copy.deepcopy(cam_old)
tail = entries["replace_dolly_tail"]["value"]; was = entries["replace_dolly_tail"]["was"]
old_keys = cam_old["rig"]["dolly_keys"]
check("fill was == live tail 1931-1962",
      [k for k in old_keys if 1931 <= k["co"][0] <= 1962] == was)
check("tail frames contiguous 1931-1962, LINEAR",
      [k["co"][0] for k in tail] == [float(f) for f in range(1931, 1963)]
      and all(k["ipo"] == "LINEAR" for k in tail))
check("dolly value monotone increasing, end value 1.0 == old end",
      all(tail[i]["co"][1] < tail[i+1]["co"][1] for i in range(len(tail)-1))
      and tail[-1]["co"][1] == was[-1]["co"][1] == 1.0)
cam_new["rig"]["dolly_keys"] = sorted(
    [k for k in old_keys if not (1931 <= k["co"][0] <= 1962)] + copy.deepcopy(tail),
    key=lambda k: k["co"][0])
check("dolly keys identical through f1930",
      [k for k in cam_new["rig"]["dolly_keys"] if k["co"][0] <= 1930]
      == [k for k in old_keys if k["co"][0] <= 1930])
for k in ("camera_rail", "aim_rail", "aim_remap_keys", "start", "end", "look", "target"):
    check(f"rig {k} untouched", cam_new["rig"][k] == cam_old["rig"][k])
check("DOF settings + camera data untouched (in fill application)",
      cam_new.get("dof_settings") == cam_old.get("dof_settings") and cam_new["data"] == cam_old["data"])
check("spec-copy camera == my application", copy_spec["camera.json"] == cam_new)

def series(cam, f0=1842, f1=END):
    M = {f: E.camera_rig_matrix(cam, f) for f in range(f0, f1+1)}
    pos = {f: M[f][:3, 3] for f in M}
    step = {f: float(np.linalg.norm(pos[f]-pos[f-1])) for f in range(f0+1, f1+1)}
    rot = {}
    for f in range(f0+1, f1+1):
        R = M[f-1][:3, :3].T @ M[f][:3, :3]
        rot[f] = float(np.degrees(np.arccos(np.clip((np.trace(R)-1)/2, -1, 1))))
    return M, pos, step, rot

M0, p0, s0, r0 = series(cam_old)
M1, p1, s1, r1 = series(cam_new)
unchanged = max(float(np.linalg.norm(p1[f]-p0[f])) for f in range(1842, 1931))
unchanged_rot = max(abs(r1[f]-r0[f]) for f in range(1843, 1931))
print(f"camera unchanged<=1930 pos {unchanged:.2e} rotstep {unchanged_rot:.2e}")
check("camera identical to f1930 (pos+rot)", unchanged < 1e-12 and unchanged_rot < 1e-12)
end_pos = float(np.linalg.norm(p1[END]-p0[END]))
R = M0[END][:3, :3].T @ M1[END][:3, :3]
end_rot = float(np.degrees(np.arccos(np.clip((np.trace(R)-1)/2, -1, 1))))
print(f"end pose pos diff {end_pos:.2e} rot diff deg {end_rot:.2e} end_pos {np.round(p1[END],4).tolist()}")
check("end pose unchanged", end_pos < 1e-12 and end_rot < 1e-9)
print(f"steps old max {max(s0.values()):.4f}@{max(s0,key=s0.get)} end {s0[END]:.4f} | "
      f"new max {max(s1.values()):.4f}@{max(s1,key=s1.get)} end {s1[END]:.4f}")
print("new steps 1928-1940", {f: round(s1[f],4) for f in range(1928,1941)})
print("new steps 1955-1962", {f: round(s1[f],4) for f in range(1955,1963)})
print(f"rot steps old end {r0[END]:.4f} max {max(r0.values()):.4f} | new end {r1[END]:.4f} "
      f"max {max(r1.values()):.4f} tail1955-62 {[round(r1[f],4) for f in range(1955,1963)]}")
check("max step <= old max x1.05", max(s1.values()) <= max(s0.values())*1.05,
      f"{max(s1.values()):.4f} vs {max(s0.values()):.4f}")
check("end step near rest <0.01 and < old/10", s1[END] < 0.01 and s1[END] < s0[END]/10, f"{s1[END]:.4f} vs {s0[END]:.4f}")
check("tail steps monotone decreasing after peak f1935",
      all(s1[f] <= s1[f-1]+1e-12 for f in range(1936, END+1)))
# velocity continuity: step-change (accel) in tail vs unchanged rush segment
acc_pre = max(abs(s1[f]-s1[f-1]) for f in range(1900, 1931))
acc_tail = max(abs(s1[f]-s1[f-1]) for f in range(1931, END+1))
acc_join = abs(s1[1931]-s1[1930])
print(f"step-change max pre(1900-1930) {acc_pre:.4f} tail {acc_tail:.4f} at-join {acc_join:.4f}")
check("no velocity discontinuity at join / tail accel within rush range",
      acc_join <= acc_pre and acc_tail <= max(acc_pre, 0.01))
# dolly param velocity at end (per-frame increments)
inc = [tail[i+1]["co"][1]-tail[i]["co"][1] for i in range(len(tail)-1)]
print("dolly increments first3", [round(x,5) for x in inc[:3]], "last3", [round(x,6) for x in inc[-3:]])
check("dolly increments shrink to ~0 at end", inc[-1] < inc[0]/10 and inc[-1] < 0.001)

# ---- amber identity vs Unit 5 ----
lay4 = live["layout.json"]["objects"]; lay5 = load("unit5-build/spec/layout.json")["objects"]
a_fill = entries["add_object"]["value"]; a5 = lay5[AMBER]
for field in ("type", "data", "materials", "mat_link", "color", "cycles_vis",
              "holdout", "shadow_catcher", "modifiers", "constraints", "mpi", "delta"):
    check(f"amber {field} identical to Unit5", a_fill.get(field) == a5.get(field),
          a_fill.get(field) if field in ("materials", "color") else "")
print("amber data", a_fill["data"])
check("amber final scale == Unit5 f1 scale key 0.0105",
      a_fill["scale"] == [0.0105]*3)
ch5 = [c for c in load("unit5-build/spec/anim.json")["channels"] if c["owner"] == AMBER and c["path"] == "scale"]
print("Unit5 amber scale f1 keys", [c["keys"][0]["co"] for c in ch5])
check("Unit5 amber scale f1 keys all 0.0105 (float32 rounding)",
      len(ch5) == 3 and all(c["keys"][0]["co"][0] == 1.0
                            and abs(c["keys"][0]["co"][1]-0.0105) < 1e-8 for c in ch5))
# parent chain static? no anim channels on chain owners in U4
chain = []; n = a_fill["parent"]
lay_new = copy.deepcopy(lay4); lay_new[AMBER] = copy.deepcopy(a_fill)
while n: chain.append(n); n = lay_new[n].get("parent")
print("amber parent chain", chain)
ch4_owners = {c["owner"] for c in live["anim.json"]["channels"]}
check("parent chain has no anim channels (static world centre)",
      not (set(chain) & ch4_owners), sorted(set(chain) & ch4_owners))
check("amber loc == B048 Interior loc, same parent",
      a_fill["loc"] == lay4["B048 | Interior"]["loc"]
      and a_fill["parent"] == lay4["B048 | Interior"]["parent"])

def world_loc(layout, name):
    ch, n = [], name
    while n: ch.append(layout[n]); n = layout[n].get("parent")
    M = np.eye(4)
    for v in reversed(ch):
        mpi = np.array(v.get("mpi") or np.eye(4), float)
        M = M @ E.trs(v["loc"], v.get("rot_euler") or [0,0,0], v["scale"]) @ mpi
    return M[:3, 3]
amber_c = world_loc(lay_new, AMBER); interior_c = world_loc(lay4, "B048 | Interior")
print("amber world", np.round(amber_c,6).tolist(), "interior", np.round(interior_c,6).tolist(),
      "u5 loc", a5["loc"])
check("amber world centre == interior == Unit5 amber loc",
      np.linalg.norm(amber_c-interior_c) < 1e-9
      and np.linalg.norm(amber_c-np.array(a5["loc"])) < 1e-5)

# own projection: camera looks down -Z, x right, y up; lens/sensor from data
def project(M, pt, lens=35.0, sensor=36.0, W=1280, H=720):
    v = np.linalg.inv(M) @ np.append(pt, 1.0)
    f_px = lens/sensor*W
    return np.array([W/2 + f_px*v[0]/-v[2], H/2 - f_px*v[1]/-v[2]]), float(-v[2])
proj_end, depth_end = project(M1[END], amber_c, cam_new["data"]["lens"], cam_new["data"]["sensor"])
dist_end = float(np.linalg.norm(p1[END]-amber_c))
dia_end = 2*0.0105/dist_end*(35/36*1280)
cam5 = load("unit5-build/spec/camera.json"); M5 = E.camera_rig_matrix(cam5, 1)
proj5, depth5 = project(M5, np.array(a5["loc"]), cam5["data"]["lens"], cam5["data"]["sensor"])
dist5 = float(np.linalg.norm(M5[:3,3]-np.array(a5["loc"])))
dia5 = 2*0.0105/dist5*(35/36*1280)
print(f"final proj {np.round(proj_end,3).tolist()} dist {dist_end:.4f} depth {depth_end:.4f} dia {dia_end:.2f}px | "
      f"U5f1 proj {np.round(proj5,3).tolist()} dist {dist5:.4f} dia {dia5:.2f}px ratio {dia_end/dia5:.4f}")
check("final amber centred within 1px", np.linalg.norm(proj_end-[640,360]) < 1.0)
check("U5 f1 centred within 1px (reference)", np.linalg.norm(proj5-[640,360]) < 1.0)
check("final diameter within 10% of U5 f1", abs(dia_end/dia5-1) < 0.10, f"{dia_end:.1f} vs {dia5:.1f}")

# scale grow bezier evaluated exactly (cubic, solve x(t)=frame)
keys = entries["add_channels"]["value"][0]["keys"]
def bez(p0,p1,p2,p3,t):
    return ((1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)
            +3*(1-t)*t*t*np.array(p2)+t**3*np.array(p3))
def scale_at(f):
    p0,p1,p2,p3 = keys[0]["co"],keys[0]["hr"],keys[1]["hl"],keys[1]["co"]
    lo,hi = 0.0,1.0
    for _ in range(60):
        t=(lo+hi)/2
        if bez(p0,p1,p2,p3,t)[0] < f: lo=t
        else: hi=t
    return float(bez(p0,p1,p2,p3,(lo+hi)/2)[1])
scales = {f: scale_at(f) for f in range(1950, 1963)}
print("amber scale 1950/1956/1962", scales[1950], round(scales[1956],6), scales[1962])
check("scale grow monotone 1950->1962, ends 0.0105",
      all(scales[f] <= scales[f+1]+1e-12 for f in range(1950,1962))
      and abs(scales[1962]-0.0105) < 1e-9 and abs(scales[1950]-0.003675) < 1e-9)
check("3 scale channels identical", len({json.dumps(c["keys"]) for c in entries["add_channels"]["value"]}) == 1)

# drawn runs
runs = entries["add_runs"]["value"]["runs"]
hide = live["u4-hide-render.json"]["objects"]
print("amber runs", runs, "phosphor", hide["B048 | Phosphor"]["runs"], "interior", hide["B048 | Interior"]["runs"])
check("amber drawn exactly 1950-1962 with interior, after phosphor ends 1949",
      runs == [[1950,1962]] and hide["B048 | Interior"]["runs"] == [[1950,1962]]
      and hide["B048 | Phosphor"]["runs"] == [[1865,1949]])

# ---- exact census live vs spec-copy ----
def diffs(a,b,path=""):
    out=[]
    if type(a) is not type(b): return [path]
    if isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b: out.append(f"{path}.{k}" if path else k)
            else: out += diffs(a[k],b[k],f"{path}.{k}" if path else k)
    elif isinstance(a,list):
        if len(a)!=len(b): out.append(f"{path}[len {len(a)}->{len(b)}]")
        for i,(x,y) in enumerate(zip(a,b)): out += diffs(x,y,f"{path}[{i}]")
    elif a!=b: out.append(path)
    return out
all_d = {f: diffs(live[f], copy_spec[f]) for f in spec_files}
for f in spec_files:
    if all_d[f]: print(f"census {f}: {len(all_d[f])} diffs", all_d[f][:6], "..." if len(all_d[f])>6 else "")
total = sum(len(v) for v in all_d.values())
print("census total diff paths", total)
# classify precisely
cam_d = all_d["camera.json"]
check("camera diffs only dolly co/hl/hr y-values in tail",
      all(d.startswith("rig.dolly_keys[") and (d.endswith(".co[1]") or d.endswith(".hl[1]") or d.endswith(".hr[1]")) for d in cam_d),
      f"{len(cam_d)} paths")
anim_d = all_d["anim.json"]
check("anim diff only channels len (3 appended)",
      anim_d == [f"channels[len {len(live['anim.json']['channels'])}->{len(copy_spec['anim.json']['channels'])}]"]
      and copy_spec["anim.json"]["channels"][-3:] == entries["add_channels"]["value"]
      and copy_spec["anim.json"]["channels"][:-3] == live["anim.json"]["channels"])
check("layout diff only new amber object",
      all_d["layout.json"] == [f"objects.{AMBER}"]
      and copy_spec["layout.json"]["objects"][AMBER] == a_fill)
check("assets diff only group members len, amber appended",
      len(all_d["assets.json"]) == 1 and "members[len" in all_d["assets.json"][0]
      and copy_spec["assets.json"]["groups"]["u4_props:B048  •  Inside the computer"]["members"][-1] == AMBER)
check("hide-render diff only amber runs",
      all_d["u4-hide-render.json"] == [f"objects.{AMBER}"]
      and copy_spec["u4-hide-render.json"]["objects"][AMBER] == entries["add_runs"]["value"])
check("intended-differences only appended row",
      len(all_d["intended-differences.json"]) == 1
      and copy_spec["intended-differences.json"]["differences"][-1] == entries["add_difference"]["value"])
others = [f for f in spec_files if f not in
          ("camera.json","anim.json","layout.json","assets.json","u4-hide-render.json","intended-differences.json")]
check("all other spec files identical (DOF/sound/pauses/render length untouched)",
      all(not all_d[f] for f in others), [f for f in others if all_d[f]])
check("length 1962 / retime 1950 / pauses unchanged",
      copy_spec["render.json"]["frame_end"] == 1962
      and copy_spec["sound.json"] == live["sound.json"]
      and live["sound.json"]["post_compare_retime"]["frames"] == 1950
      and live["sound.json"]["post_compare_retime"]["pauses"] == [[119,-9],[1290,-3]])
check("spec-copy DOF identical to live",
      copy_spec["camera.json"].get("dof_settings") == live["camera.json"].get("dof_settings"))

# ---- plants ----
# 1 velocity discontinuity: shift dolly +0.02 from f1945 (step spike)
bad_cam = copy.deepcopy(cam_new)
for k in bad_cam["rig"]["dolly_keys"]:
    if k["co"][0] >= 1945: k["co"][1] += 0.02
_,_,sb,_ = series(bad_cam)
acc_bad = max(abs(sb[f]-sb[f-1]) for f in range(1931, END+1))
print(f"PLANT velocity-discontinuity max step-change {acc_bad:.4f} (bound {max(acc_pre,0.01):.4f})")
check("plant velocity discontinuity caught", acc_bad > max(acc_pre, 0.01))
# 1b original tail (no ease) end step
print(f"PLANT no-ease end step {s0[END]:.4f}")
check("plant no-ease caught by end-step bound", s0[END] >= 0.01)
# 2 amber off-centre
lay_bad = copy.deepcopy(lay_new); lay_bad[AMBER]["loc"] = [0.05, 1.272, 0.0]
proj_bad,_ = project(M1[END], world_loc(lay_bad, AMBER))
print(f"PLANT amber off-centre proj {np.round(proj_bad,1).tolist()}")
check("plant amber off-centre caught (>1px)", np.linalg.norm(proj_bad-[640,360]) > 1.0)
# 3 early draw
bad_runs = [[1940, 1962]]
check("plant early draw caught (runs != [[1950,1962]], overlaps phosphor)",
      bad_runs != [[1950,1962]] and bad_runs[0][0] <= 1949)

print("RESULT", "PASS" if not FAIL else f"FAIL {FAIL}")
sys.exit(1 if FAIL else 0)

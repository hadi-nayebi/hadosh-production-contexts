#!/usr/bin/env python3
"""U4-CRT-ENDING proof: census current ending, apply fill to a spec COPY,
per-frame camera continuity, final-frame amber projection vs Unit 5 opening,
census diff declared-only, known-bads caught. No Blender, live spec untouched.
Run from PROJ: python3 work/u4-crt-ending/check_crt_ending.py
"""
import copy
import hashlib
import json
import math
import os
import shutil
import sys

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, "kit"))
import numpy as np  # noqa: E402
import spec_eval as E  # noqa: E402

AMBER = "Amber • CRT phosphor"
END = 1962
FAIL = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + detail if detail else ""))
    if not ok:
        FAIL.append(name)


def load(p):
    with open(os.path.join(PROJ, p)) as f:
        return json.load(f)


def world_loc(layout, name):
    chain, n = [], name
    while n:
        chain.append(layout[n])
        n = layout[n].get("parent")
    M = np.eye(4)
    for v in reversed(chain):
        mpi = np.array(v.get("mpi") or np.eye(4), float)
        M = M @ E.trs(v["loc"], v.get("rot_euler") or [0, 0, 0], v["scale"]) @ mpi
    return M[:3, 3]


def apply_fill(spec, fill):
    """spec: dict filename->json (mutated copy). Refuses unknown ops by name."""
    for e in fill["entries"]:
        op, target = e["op"], e.get("target")
        if op == "requirement":
            continue
        name = target.split("/")[-1]
        if name not in spec:
            raise ValueError(f"fill target missing: {target}")
        d = spec[name]
        if op == "replace_dolly_tail":
            keys = d["rig"]["dolly_keys"]
            frames = [k["co"][0] for k in e["value"]]
            if frames != list(range(e["select"]["from_frame"], e["select"]["to_frame"] + 1)):
                raise ValueError("dolly tail frames not contiguous declared span")
            keep = [k for k in keys if k["co"][0] not in frames]
            if len(keep) + len(frames) != len(keys):
                raise ValueError("dolly tail replaces frames not present")
            d["rig"]["dolly_keys"] = sorted(keep + copy.deepcopy(e["value"]),
                                            key=lambda k: k["co"][0])
        elif op == "add_object":
            if e["select"]["owner"] in d["objects"]:
                raise ValueError(f"add_object already present: {e['select']['owner']}")
            d["objects"][e["select"]["owner"]] = copy.deepcopy(e["value"])
        elif op == "add_group_member":
            g = d["groups"][e["select"]["group"]]
            if e["value"] in g["members"]:
                raise ValueError("group member already present")
            g["members"].append(e["value"])
        elif op == "add_runs":
            if e["select"]["owner"] in d["objects"]:
                raise ValueError("add_runs owner already present")
            d["objects"][e["select"]["owner"]] = copy.deepcopy(e["value"])
        elif op == "add_channels":
            for c in e["value"]:
                if any(x["owner"] == c["owner"] and x["path"] == c["path"]
                       and x["index"] == c["index"] for x in d["channels"]):
                    raise ValueError(f"channel already present {c['owner']} {c['path']}[{c['index']}]")
                d["channels"].append(copy.deepcopy(c))
        elif op == "add_difference":
            if any(x.get("id") == e["value"]["id"] for x in d["differences"]):
                raise ValueError("difference id already present")
            d["differences"].append(copy.deepcopy(e["value"]))
        else:
            raise ValueError(f"unknown fill op: {op}")
    return spec


def diff_paths(a, b, path=""):
    out = []
    if type(a) is not type(b):
        return [path or "<root>"]
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}.{k}" if path else k)
            else:
                out += diff_paths(a[k], b[k], f"{path}.{k}" if path else k)
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append(f"{path}[len {len(a)}->{len(b)}]")
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff_paths(x, y, f"{path}[{i}]")
    elif a != b:
        out.append(path)
    return out


def cam_series(cam, f0=1842, f1=END):
    pos, rot = {}, {}
    for f in range(f0, f1 + 1):
        M = E.camera_rig_matrix(cam, f)
        pos[f], rot[f] = M[:3, 3], M[:3, :3]
    steps = {f: float(np.linalg.norm(pos[f] - pos[f - 1])) for f in range(f0 + 1, f1 + 1)}
    rots = {}
    for f in range(f0 + 1, f1 + 1):
        R = rot[f - 1].T @ rot[f]
        rots[f] = float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))
    return pos, steps, rots


def amber_diameter_px(dist, scale=0.0105, lens=35.0, sensor=36.0, W=1280):
    # ball mesh assumed unit radius (stills verify at application); same
    # assumption both sides of the join, so the ratio is assumption-free.
    return 2 * scale / dist * (lens / sensor * W)


def main():
    fill = load("unit4-build/spec-rows-crt-ending-fill.json")
    spec_files = sorted(f for f in os.listdir(os.path.join(PROJ, "unit4-build/spec"))
                        if f.endswith(".json"))
    live = {f: load(f"unit4-build/spec/{f}") for f in spec_files}
    live_hash = {f: hashlib.sha256(open(os.path.join(
        PROJ, "unit4-build/spec", f), "rb").read()).hexdigest() for f in spec_files}

    # ---- census: current ending ----
    cam, lay = live["camera.json"], live["layout.json"]["objects"]
    interior_c = world_loc(lay, "B048 | Interior")
    amber5 = load("unit5-build/spec/layout.json")["objects"][AMBER]
    print("census interior_centre", np.round(interior_c, 6).tolist(),
          "unit5_amber_loc", amber5["loc"])
    check("interior centre == unit5 amber loc",
          float(np.linalg.norm(interior_c - np.array(amber5["loc"]))) < 1e-5,
          f"dist {float(np.linalg.norm(interior_c - np.array(amber5['loc']))):.2e}")
    hide = live["u4-hide-render.json"]["objects"]
    print("census phosphor runs", hide["B048 | Phosphor"]["runs"],
          "interior runs", hide["B048 | Interior"]["runs"],
          "amber in unit4 layout", AMBER in lay)
    proj = [c for c in live["anim.json"]["channels"]
            if c["owner"] == "B048 | Phosphor projection" and c["index"] == 0][0]
    print("census projection scale first/last",
          [(k["co"][0], round(k["co"][1], 4)) for k in proj["keys"][:1] + proj["keys"][-2:]])
    print("census render frames", live["render.json"]["frame_end"],
          "retime", live["sound.json"]["post_compare_retime"]["frames"],
          live["sound.json"]["post_compare_retime"]["pauses"],
          "B048 take start", live["sound.json"]["mix"]["takes"][-1][1])
    print("census dof_settings", json.dumps(cam.get("dof_settings"))[:300])

    pos0, steps0, rots0 = cam_series(cam)
    print(f"census current max_step {max(steps0.values()):.4f} at {max(steps0, key=steps0.get)}"
          f" end_step {steps0[END]:.4f} max_rot_deg {max(rots0.values()):.3f}"
          f" end_pos {np.round(pos0[END], 4).tolist()}"
          f" dist_amber_end {np.linalg.norm(pos0[END] - interior_c):.4f}")

    # ---- apply to copy ----
    spec = apply_fill(copy.deepcopy(live), fill)
    copy_dir = os.path.join(PROJ, "work/u4-crt-ending/spec-copy")
    if os.path.isdir(copy_dir):
        shutil.rmtree(copy_dir)
    shutil.copytree(os.path.join(PROJ, "unit4-build/spec"), copy_dir)
    for f in spec_files:
        with open(os.path.join(copy_dir, f), "w") as fh:
            json.dump(spec[f], fh, indent=1)
    print("spec copy written", os.path.relpath(copy_dir, PROJ))

    # census diff declared only
    declared_prefixes = ("camera.json:rig.dolly_keys", "layout.json:objects." + AMBER,
                         "assets.json:groups.u4_props:B048",
                         "u4-hide-render.json:objects." + AMBER,
                         "anim.json:channels", "intended-differences.json:differences")
    all_diffs = []
    for f in spec_files:
        for p in diff_paths(live[f], spec[f]):
            all_diffs.append(f"{f}:{p}")
    undeclared = [d for d in all_diffs if not d.startswith(declared_prefixes)]
    print("census diff paths", len(all_diffs), "undeclared", undeclared)
    for d in all_diffs:
        if "dolly_keys" not in d and "channels" not in d:
            print(" diff", d)
    check("diffs declared only", not undeclared)
    check("dof untouched", live["camera.json"].get("dof_settings")
          == spec["camera.json"].get("dof_settings")
          and live["camera.json"]["data"] == spec["camera.json"]["data"])
    check("length/retime unchanged",
          spec["render.json"]["frame_end"] == 1962
          and spec["sound.json"]["post_compare_retime"]["frames"] == 1950
          and spec["sound.json"] == live["sound.json"])
    check("rails/aim/end untouched",
          all(live["camera.json"]["rig"][k] == spec["camera.json"]["rig"][k]
              for k in ("camera_rail", "aim_rail", "aim_remap_keys", "start", "end",
                        "look", "target")))

    # ---- new camera continuity ----
    pos, steps, rots = cam_series(spec["camera.json"])
    unchanged = max(float(np.linalg.norm(pos[f] - pos0[f])) for f in range(1842, 1931))
    print(f"new unchanged_to_1930 max_pos_diff {unchanged:.2e}"
          f" max_step {max(steps.values()):.4f} at {max(steps, key=steps.get)}"
          f" end_step {steps[END]:.4f} max_rot_deg {max(rots.values()):.3f}"
          f" end_pos {np.round(pos[END], 4).tolist()}")
    step_changes = [abs(steps[f] - steps[f - 1]) for f in range(1931, END + 1)]
    print(f"new tail step f1930 {steps[1930]:.4f} f1931 {steps[1931]:.4f}"
          f" max_step_change_tail {max(step_changes):.4f}"
          f" last_steps {[round(steps[f], 4) for f in range(1958, END + 1)]}")
    check("camera unchanged to f1930", unchanged < 1e-9)
    check("end pose unchanged", float(np.linalg.norm(pos[END] - pos0[END])) < 1e-9)
    check("eases to rest (end step < 0.01)", steps[END] < 0.01, f"{steps[END]:.4f}")
    check("no step spike (max step <= current max x1.05)",
          max(steps.values()) <= max(steps0.values()) * 1.05,
          f"{max(steps.values()):.4f} vs {max(steps0.values()):.4f}")
    check("tail steps monotone decreasing after f1935",
          all(steps[f] <= steps[f - 1] + 1e-9 for f in range(1936, END + 1)))

    # ---- amber projection final + Unit 5 opening ----
    lay_new = spec["layout.json"]["objects"]
    amber_c = world_loc(lay_new, AMBER)
    print("amber world centre", np.round(amber_c, 6).tolist())
    check("amber centre == interior centre",
          float(np.linalg.norm(amber_c - interior_c)) < 1e-6)
    for f in (1950, 1956, 1962):
        M = E.camera_rig_matrix(spec["camera.json"], f)
        dist = float(np.linalg.norm(M[:3, 3] - amber_c))
        scale = 0.0105 * (0.35 + 0.65 * (f - 1950) / 12)  # approx of bezier grow
        print(f"f{f} proj {np.round(E.project(M, amber_c), 2).tolist()}"
              f" dist {dist:.4f} diameter_px~{amber_diameter_px(dist, scale):.1f}")
    M = E.camera_rig_matrix(spec["camera.json"], END)
    proj_end = E.project(M, amber_c)
    dist_end = float(np.linalg.norm(M[:3, 3] - amber_c))
    dia_end = amber_diameter_px(dist_end)
    cam5 = load("unit5-build/spec/camera.json")
    M5 = E.camera_rig_matrix(cam5, 1)
    dist5 = float(np.linalg.norm(M5[:3, 3] - np.array(amber5["loc"])))
    dia5 = amber_diameter_px(dist5, amber5["scale"][0])
    print(f"final proj {np.round(proj_end, 2).tolist()} dist {dist_end:.4f} diameter_px {dia_end:.1f}"
          f" | unit5 f1 proj {np.round(E.project(M5, np.array(amber5['loc'])), 2).tolist()}"
          f" dist {dist5:.4f} diameter_px {dia5:.1f} ratio {dia_end / dia5:.3f}")
    check("final amber centred", float(np.linalg.norm(proj_end - [640, 360])) < 1.0,
          np.round(proj_end, 2).tolist().__repr__())
    check("final diameter within 10% of unit5 f1", abs(dia_end / dia5 - 1) < 0.10,
          f"{dia_end:.1f} vs {dia5:.1f}")

    # ---- known-bads ----
    def expect_fail(name, mutate):
        bad = copy.deepcopy(fill)
        mutate(bad)
        try:
            s = apply_fill(copy.deepcopy(live), bad)
            p, st, _ = cam_series(s["camera.json"])
            Mbad = E.camera_rig_matrix(s["camera.json"], END)
            c_bad = world_loc(s["layout.json"]["objects"], AMBER) \
                if AMBER in s["layout.json"]["objects"] else interior_c
            pr = E.project(Mbad, c_bad)
            ok = (st[END] < 0.01 and pr is not None
                  and float(np.linalg.norm(pr - [640, 360])) < 1.0
                  and AMBER in s["layout.json"]["objects"])
        except Exception as ex:  # refusal by name counts as caught
            print(f"known-bad {name}: refused {ex}")
            return
        check(f"known-bad caught: {name}", not ok)

    expect_fail("no ease (current dolly tail)",
                lambda b: b["entries"][0].update(value=b["entries"][0]["was"]))
    expect_fail("amber missing",
                lambda b: b["entries"].__delitem__(1))
    expect_fail("amber off-centre (loc shifted)",
                lambda b: b["entries"][1]["value"].update(loc=[0.5, 1.272, 0.0]))
    expect_fail("unknown op",
                lambda b: b["entries"][0].update(op="teleport_camera"))
    expect_fail("dolly tail wrong span",
                lambda b: b["entries"][0]["value"].pop())

    # live untouched
    after = {f: hashlib.sha256(open(os.path.join(
        PROJ, "unit4-build/spec", f), "rb").read()).hexdigest() for f in spec_files}
    changed_live = [f for f in spec_files if after[f] != live_hash[f]]
    print("live spec changed during check:", changed_live)
    check("live spec untouched", not changed_live)

    print("RESULT", "PASS" if not FAIL else f"FAIL {FAIL}")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())

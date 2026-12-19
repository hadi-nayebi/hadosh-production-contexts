#!/usr/bin/env python3
"""build_gate.py — C477 gate (Hadi 2026-12-19 17:22): beat->scene->unit
checkpoints + shared assets. Deterministic, video-agnostic.

  build_gate.py <unit_json> --registry <registry_json>
                [--checkpoints <status_json>] [--root <dir>]
  build_gate.py --video <video_json> --repo <git_mirror>
  build_gate.py --selftest

Fails (exit 1, every fault named) when:
  * a beat has no scene_id, or its scene_id names no scene in the unit;
  * the scenes' beat lists do not cover the unit's beats exactly once
    (missing, duplicated, or unknown beat in a scene);
  * an asset used in the JSON has no registry entry carrying
    id + path + sha pin;
  * the same asset id appears with two different shas anywhere
    (registry duplicate, JSON pin vs registry, two JSON pins) —
    a duplicated asset, not a shared one;
  * a checkpoint CP1..CP4 is claimed without its evidence file existing.

Unit JSON: root or root.unit, with beats[] {id, scene_id, ...} and
scenes[] {id, beat_ids[]}. Asset uses are collected from: top-level or
unit-level "assets" {id: {src, sha256}} pins; any {"asset_id": ...};
"background": {"pointer": <id>} (pointer "void" exempt); string lists
under "asset_ids". Registry: {"entries": [{id, asset_path|path,
asset_sha256|sha256|sha}]} (a bare list also accepted).
Checkpoints: --checkpoints file's "checkpoints" dict (or the unit
JSON's), keys CP1*/CP2*/CP3*/CP4*; claimed = status done/pass/ready/
claimed (dict {status, evidence} or string "done: <path>"); "pending"
is not a claim. Evidence paths resolve against --root, then the
checkpoints file's folder, then cwd. Exit 0 pass, 1 refuse, 2 usage.

--video mode (C050): context/video.json is the video-level root index;
the muse-scene/2 root it points at IS the video level (Ravi ruling
2026-12-19). Every listed pointer {branch, path} — live scene/player,
staging scene, standards, and each unit's staging compartment,
staging fragments and live pointers — must exist on its branch in the
--repo mirror (origin/<branch>). Units must be U1..U14 in order, each
with beats[] and a staging compartment pointer.
"""
import json, os, sys, tempfile

CP_KEYS = ("CP1", "CP2", "CP3", "CP4")
CLAIMED = ("done", "pass", "passed", "ready", "claimed", "complete")


def _load(path):
    def no_dup(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"duplicate JSON key {k!r} in {path}")
            out[k] = v
        return out
    with open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=no_dup)


def _unit(doc):
    u = doc.get("unit") if isinstance(doc, dict) else None
    return u if isinstance(u, dict) else doc


def _collect_assets(node, uses, pins, path="$"):
    """uses: {asset_id: [where]}; pins: {asset_id: {sha: where}}."""
    if isinstance(node, dict):
        assets = node.get("assets")
        if isinstance(assets, dict):
            for aid, spec in assets.items():
                uses.setdefault(aid, []).append(f"{path}.assets")
                if isinstance(spec, dict):
                    sha = spec.get("sha256") or spec.get("sha")
                    if sha:
                        pins.setdefault(aid, {})[sha] = f"{path}.assets.{aid}"
        aid = node.get("asset_id")
        if isinstance(aid, str) and aid:
            uses.setdefault(aid, []).append(path)
            sha = node.get("sha256") or node.get("sha")
            if sha:
                pins.setdefault(aid, {})[sha] = path
        bg = node.get("background")
        if isinstance(bg, dict):
            ptr = bg.get("pointer")
            if isinstance(ptr, str) and ptr and ptr != "void":
                uses.setdefault(ptr, []).append(f"{path}.background")
        ids = node.get("asset_ids")
        if isinstance(ids, list):
            for aid in ids:
                if isinstance(aid, str) and aid:
                    uses.setdefault(aid, []).append(f"{path}.asset_ids")
        for k, v in node.items():
            _collect_assets(v, uses, pins, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _collect_assets(v, uses, pins, f"{path}[{i}]")


def check(unit_doc, registry_doc, checkpoints=None, evidence_roots=()):
    errs = []
    unit = _unit(unit_doc)
    if not isinstance(unit, dict):
        return ["unit JSON is not an object"]
    beats = unit.get("beats") or []
    scenes = unit.get("scenes") or []
    if not isinstance(beats, list) or not beats:
        errs.append("unit has no beats[]")
        beats = beats if isinstance(beats, list) else []
    if not isinstance(scenes, list) or not scenes:
        errs.append("unit has no scenes[] (beat->scene->unit required)")
        scenes = scenes if isinstance(scenes, list) else []

    beat_ids, seen_beats = [], set()
    for b in beats:
        bid = b.get("id") if isinstance(b, dict) else None
        if not bid:
            errs.append(f"beat without id: {b!r:.80}")
            continue
        if bid in seen_beats:
            errs.append(f"beat {bid} appears twice in unit beats[]")
        seen_beats.add(bid)
        beat_ids.append(bid)

    scene_ids, coverage = set(), {}
    for s in scenes:
        if not isinstance(s, dict) or not s.get("id"):
            errs.append(f"scene without id: {s!r:.80}")
            continue
        sid = s["id"]
        if sid in scene_ids:
            errs.append(f"scene {sid} appears twice in scenes[]")
        scene_ids.add(sid)
        members = s.get("beat_ids", s.get("beats"))
        if not isinstance(members, list) or not members:
            errs.append(f"scene {sid} has no beat_ids[]")
            continue
        for bid in members:
            if bid not in seen_beats:
                errs.append(f"scene {sid} lists unknown beat {bid}")
            coverage.setdefault(bid, []).append(sid)

    for b in beats:
        if not isinstance(b, dict) or not b.get("id"):
            continue
        sid = b.get("scene_id")
        if not sid:
            errs.append(f"beat {b['id']} has no scene_id")
        elif sid not in scene_ids:
            errs.append(f"beat {b['id']} scene_id {sid} names no scene in unit")
        elif coverage.get(b["id"]) != [sid]:
            errs.append(
                f"beat {b['id']} scene_id {sid} disagrees with scene "
                f"coverage {coverage.get(b['id'])}")
    for bid in beat_ids:
        n = len(coverage.get(bid, []))
        if n == 0:
            errs.append(f"beat {bid} is in no scene (coverage must be exactly once)")
        elif n > 1:
            errs.append(f"beat {bid} is in {n} scenes {coverage[bid]} (exactly once)")

    entries = registry_doc.get("entries") if isinstance(registry_doc, dict) else registry_doc
    if not isinstance(entries, list):
        errs.append("registry has no entries[] list")
        entries = []
    reg = {}
    for e in entries:
        if not isinstance(e, dict) or not e.get("id"):
            continue
        sha = e.get("asset_sha256") or e.get("sha256") or e.get("sha")
        path = e.get("asset_path") or e.get("path")
        prev = reg.get(e["id"])
        if prev and sha and prev.get("sha") and sha != prev["sha"]:
            errs.append(f"asset {e['id']} has two registry shas "
                        f"{prev['sha'][:12]} vs {sha[:12]} (duplicated asset)")
        if prev is None or (sha and not prev.get("sha")):
            reg[e["id"]] = {"path": path, "sha": sha}

    uses, pins = {}, {}
    _collect_assets(unit_doc, uses, pins)
    for aid in sorted(uses):
        entry = reg.get(aid)
        if entry is None:
            errs.append(f"asset {aid} used at {uses[aid][0]} has no registry entry")
            continue
        if not entry.get("path"):
            errs.append(f"asset {aid} registry entry has no path pin")
        if not entry.get("sha"):
            errs.append(f"asset {aid} registry entry has no sha pin")
        for sha, where in pins.get(aid, {}).items():
            if entry.get("sha") and sha != entry["sha"]:
                errs.append(f"asset {aid} pin at {where} sha {sha[:12]} != "
                            f"registry sha {entry['sha'][:12]} (duplicated asset)")
    for aid, by_sha in pins.items():
        if len(by_sha) > 1:
            errs.append(f"asset {aid} pinned with {len(by_sha)} different shas "
                        f"in JSON {sorted(s[:12] for s in by_sha)} (duplicated asset)")

    cps = checkpoints
    if cps is None and isinstance(unit, dict):
        cps = unit.get("checkpoints")
    if isinstance(cps, dict):
        for key in sorted(cps):
            if not key.startswith(CP_KEYS):
                continue
            val = cps[key]
            status, evidence = None, None
            if isinstance(val, dict):
                status = str(val.get("status", "")).lower()
                if val.get("claimed") is True:
                    status = status or "claimed"
                evidence = val.get("evidence")
            elif isinstance(val, str):
                head, _, tail = val.partition(":")
                status = head.strip().lower()
                evidence = tail.strip() or None
            if status in CLAIMED or any(status.startswith(c) for c in CLAIMED):
                if not evidence:
                    errs.append(f"checkpoint {key} claimed ({status}) with no evidence file named")
                elif not any(os.path.isfile(os.path.join(r, evidence))
                             for r in evidence_roots) \
                        and not os.path.isfile(evidence):
                    errs.append(f"checkpoint {key} claimed but evidence file "
                                f"{evidence} does not exist")
    return errs


def _pointers(node, where="$"):
    """Yield (where, branch, path) for every {branch, path} pointer."""
    if isinstance(node, dict):
        if isinstance(node.get("branch"), str) and isinstance(node.get("path"), str):
            yield where, node["branch"], node["path"]
        for k, v in node.items():
            yield from _pointers(v, f"{where}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _pointers(v, f"{where}[{i}]")


def check_video(doc, exists):
    """C050: video.json root index. exists(branch, path) -> bool."""
    errs = []
    if not isinstance(doc, dict):
        return ["video.json is not an object"]
    if not doc.get("schema"):
        errs.append("video.json has no schema name")
    live = doc.get("live") or {}
    for k in ("url", "repo", "branch", "root", "scene"):
        if not live.get(k):
            errs.append(f"video.json live.{k} missing (live_verify resolves "
                        "the live root from here)")
    units = doc.get("units")
    if not isinstance(units, list) or not units:
        errs.append("video.json has no units[]")
        units = units if isinstance(units, list) else []
    want = [f"U{n}" for n in range(1, 15)]
    got = [u.get("id") if isinstance(u, dict) else None for u in units]
    if got != want:
        errs.append(f"video.json units must be U1..U14 in order, got {got}")
    for u in units:
        if not isinstance(u, dict):
            continue
        uid = u.get("id")
        if not u.get("beats"):
            errs.append(f"unit {uid} lists no beats[]")
        comp = (u.get("staging") or {}).get("compartment") or {}
        if not (comp.get("branch") and comp.get("path")):
            errs.append(f"unit {uid} has no staging compartment pointer")
        if not (u.get("live") or {}).get("pointers"):
            errs.append(f"unit {uid} lists no live pointers")
    n = 0
    for where, branch, path in _pointers(doc):
        n += 1
        if not exists(branch, path):
            errs.append(f"pointer {where} -> {branch}:{path} does not exist")
    if n == 0:
        errs.append("video.json lists no {branch, path} pointers at all")
    return errs


def _git_exists(repo):
    """One ls-tree per branch, cached; per-pointer cat-file on this
    mirror took >100 s for ~70 pointers (measured 2026-12-19)."""
    import subprocess
    cache = {}
    def paths(branch):
        if branch not in cache:
            found = set()
            for ref in (f"origin/{branch}", branch):
                r = subprocess.run(
                    ["git", "-C", repo, "ls-tree", "-r", "--name-only", ref],
                    capture_output=True, text=True)
                if r.returncode == 0:
                    found = set(r.stdout.splitlines())
                    break
            cache[branch] = found
        return cache[branch]
    return lambda branch, path: path in paths(branch)


def _selftest():
    sha_a, sha_b = "a" * 64, "b" * 64
    reg = {"entries": [
        {"id": "sphere", "asset_path": "assets/sphere.png", "asset_sha256": sha_a},
        {"id": "arrow", "asset_path": "assets/arrow.png", "asset_sha256": sha_b}]}
    good = {"unit": {"id": "U8",
        "scenes": [{"id": "S1", "beat_ids": ["B1", "B2"]},
                   {"id": "S2", "beat_ids": ["B3"]}],
        "beats": [{"id": "B1", "scene_id": "S1",
                   "visual": {"nodes": [{"asset_id": "sphere", "sha256": sha_a}]}},
                  {"id": "B2", "scene_id": "S1", "background": {"pointer": "void"}},
                  {"id": "B3", "scene_id": "S2", "asset_ids": ["arrow"]}],
        "assets": {"sphere": {"src": "assets/sphere.png", "sha256": sha_a}}}}
    import copy
    cases = []
    cases.append(("good unit passes", good, reg, None, True))
    d = copy.deepcopy(good); del d["unit"]["beats"][0]["scene_id"]
    cases.append(("beat without scene_id fails", d, reg, None, False))
    d = copy.deepcopy(good); d["unit"]["beats"][0]["scene_id"] = "S9"
    cases.append(("beat scene_id names no scene fails", d, reg, None, False))
    d = copy.deepcopy(good); d["unit"]["scenes"][1]["beat_ids"] = ["B3", "B2"]
    cases.append(("beat covered twice fails", d, reg, None, False))
    d = copy.deepcopy(good); d["unit"]["scenes"][1]["beat_ids"] = []
    cases.append(("beat in no scene fails", d, reg, None, False))
    d = copy.deepcopy(good); d["unit"]["beats"][2]["asset_ids"] = ["ghost"]
    cases.append(("unregistered asset fails", d, reg, None, False))
    r = copy.deepcopy(reg); del r["entries"][0]["asset_sha256"]
    cases.append(("registry entry without sha pin fails", good, r, None, False))
    r = copy.deepcopy(reg)
    r["entries"].append({"id": "sphere", "asset_path": "assets/s2.png",
                         "asset_sha256": sha_b})
    cases.append(("same id two registry shas fails", good, r, None, False))
    d = copy.deepcopy(good)
    d["unit"]["beats"][0]["visual"]["nodes"][0]["sha256"] = sha_b
    cases.append(("JSON pin != registry sha fails", d, reg, None, False))
    cases.append(("CP claimed, no evidence named, fails", good, reg,
                  {"CP1_asset_sheet": "done"}, False))
    cases.append(("CP claimed, evidence missing, fails", good, reg,
                  {"CP2_first_beat": {"status": "pass",
                                      "evidence": "nope/missing.png"}}, False))
    cases.append(("CP pending is not a claim", good, reg,
                  {"CP1_asset_sheet": "pending", "CP4_unit": "pending"}, True))
    with tempfile.TemporaryDirectory() as td:
        ev = os.path.join(td, "CP1-assets.png")
        open(ev, "wb").write(b"png")
        cases.append(("CP claimed with existing evidence passes", good, reg,
                      {"CP1_asset_sheet": {"status": "done",
                                           "evidence": "CP1-assets.png"}}, True))
        roots = (td,)
        failed = 0
        for name, unit, registry, cps, want_pass in cases:
            errs = check(unit, registry, cps, roots)
            ok = (not errs) == want_pass
            print(f"{'ok  ' if ok else 'FAIL'} {name}"
                  + ("" if ok else f"  errs={errs}"))
            failed += 0 if ok else 1
    # C050 --video cases (planted): good index passes, missing pointer,
    # wrong unit order and a unit without live pointers all fail.
    def vdoc():
        return {"schema": "video-root/1",
                "live": {"url": "https://x/", "repo": "o/r", "branch": "live",
                         "root": "sys", "scene": "root.json",
                         "scene_pointer": {"branch": "live",
                                           "path": "sys/scenes/root.json"}},
                "units": [{"id": f"U{n}", "beats": [f"B{n:03d}"],
                           "staging": {"compartment":
                                       {"branch": "stage",
                                        "path": f"unit-{n:02d}.json"}},
                           "live": {"pointers":
                                    [{"branch": "live",
                                      "path": f"unit-{n:02d}.json"}]}}
                          for n in range(1, 15)]}
    all_exist = lambda b, p: True
    vcases = [("video index good passes", vdoc(), all_exist, True)]
    d = vdoc(); d["units"][3]["staging"]["compartment"]["path"] = "ghost.json"
    vcases.append(("video pointer missing on branch fails", d,
                   lambda b, p: p != "ghost.json", False))
    d = vdoc(); d["units"][0], d["units"][1] = d["units"][1], d["units"][0]
    vcases.append(("video units out of order fails", d, all_exist, False))
    d = vdoc(); d["units"][7]["live"]["pointers"] = []
    vcases.append(("video unit without live pointers fails", d,
                   all_exist, False))
    d = vdoc(); del d["live"]["scene"]
    vcases.append(("video live root incomplete fails", d, all_exist, False))
    for name, doc, exists, want_pass in vcases:
        errs = check_video(doc, exists)
        ok = (not errs) == want_pass
        print(f"{'ok  ' if ok else 'FAIL'} {name}"
              + ("" if ok else f"  errs={errs}"))
        failed += 0 if ok else 1
    total = len(cases) + len(vcases)
    print(f"build_gate selftest: {total - failed}/{total}")
    return 1 if failed else 0


def main(argv):
    if "--selftest" in argv:
        return _selftest()
    args, opts = [], {}
    it = iter(argv[1:])
    for a in it:
        if a.startswith("--"):
            opts[a[2:]] = next(it, None)
        else:
            args.append(a)
    if opts.get("video"):
        if not opts.get("repo"):
            print(__doc__)
            return 2
        try:
            doc = _load(opts["video"])
        except (OSError, ValueError) as e:
            print(f"build_gate REFUSED: cannot load video.json: {e}")
            return 1
        errs = check_video(doc, _git_exists(opts["repo"]))
        if errs:
            print(f"build_gate REFUSED ({len(errs)} fault(s)):")
            for e in errs:
                print(f"  - {e}")
            return 1
        n = sum(1 for _ in _pointers(doc))
        print(f"build_gate PASS: video.json U1..U14 ordered, {n} pointers "
              "all exist on their branches")
        return 0
    if len(args) != 1 or not opts.get("registry"):
        print(__doc__)
        return 2
    try:
        unit_doc = _load(args[0])
        registry_doc = _load(opts["registry"])
        cps, roots = None, [os.getcwd()]
        if opts.get("root"):
            roots.insert(0, opts["root"])
        if opts.get("checkpoints"):
            doc = _load(opts["checkpoints"])
            cps = doc.get("checkpoints", doc) if isinstance(doc, dict) else None
            roots.insert(0, os.path.dirname(os.path.abspath(opts["checkpoints"])))
        roots.append(os.path.dirname(os.path.abspath(args[0])))
    except (OSError, ValueError) as e:
        print(f"build_gate REFUSED: cannot load inputs: {e}")
        return 1
    errs = check(unit_doc, registry_doc, cps, roots)
    if errs:
        print(f"build_gate REFUSED ({len(errs)} fault(s)):")
        for e in errs:
            print(f"  - {e}")
        return 1
    print("build_gate PASS: beat->scene->unit coverage exact, assets "
          "registered+pinned, checkpoints evidenced")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

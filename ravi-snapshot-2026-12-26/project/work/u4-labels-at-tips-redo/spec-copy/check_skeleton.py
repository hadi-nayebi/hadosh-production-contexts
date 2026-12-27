"""check_skeleton.py -- U4 port (U4-SPEC-FILL Dec 26 2026) of the U3-SPEC-SKELETON proof; previous-unit reference = unit3-build/spec (as built).
Origin: U3-SPEC-SKELETON proof (plain Python, seconds).
check(spec_dict) -> list of problems ([] = OK). spec_dict = {filename: parsed json}.
Run: python3 check_skeleton.py          (live check + known-bad mutants, exits 1 on any failure)
     python3 check_skeleton.py --todo   (prints every TODO_DUMP marker with its fill source)"""
import copy, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
U2 = os.path.join(HERE, "..", "..", "unit3-build", "spec")   # previous unit (name kept: U3 code reads U2 as "previous spec")
IDS = {"axis-head-size-lift", "boat-head-lift", "tether-live-anchor", "thread-shadows-off", "map-true-xy", "print-world", "arrow-world-size", "workshop-sign-linked", "emphasis-on-word", "exit-shrink-14f", "text-face-constraint", "leader-rig-ends", "leader-only-when-needed", "z-axis-scene-drawn", "grid-exit-dissolve", "right-angle-early-dropped", "speed-grid-on-words", "dof-off", "leader-exit-with-label", "axes-kept-past-f93", "boats-u3-continuity", "fleet-locked-scale", "camera-rush-ease", "retime-pending", "shutter-mechanical", "photo-rim", "unit-opening-lead", "model-paint-exempt", "set-extras-dropped"}   # Unit 3 carried (minus bead-on-arrow, z-axis-not-introduced) + U4 declarations (U4-SPEC-FILL, C1 decisions)
# U2 spec file -> U3 counterpart (None = produced at fill time, recorded inside the named file)
COUNTERPART = {"u3-hide-render.json": "u4-hide-render.json"}
# dump-dependent fields that MUST be TODO_DUMP in the skeleton (a literal here is a guess)
MUST_TODO = [("render.json", ["frame_end"]), ("render.json", ["camera"]), ("render.json", ["name"]),
             ("layout.json", ["objects"]), ("anim.json", ["channels"]), ("anim.json", ["static"]),
             ("look.json", ["params"]), ("camera.json", ["object"]), ("camera.json", ["data"]),
             ("sound.json", ["mix", "takes"]), ("sound.json", ["mix", "frames"]),
             ("u4-hide-render.json", ["objects"]), ("sets.json", ["tray", "top_z"]),
             ("assets.json", ["groups"]), ("INDEX.json", ["counts", "objects"])]

# rule literals the builder will consume (FIX-PATTERNS): a changed value is a changed rule, not free text
PINNED = [("arrows.json", ["history_axis", 0, "sizing"], "world"), ("arrows.json", ["history_axis", 1, "sizing"], "world"),
          ("arrows.json", ["history_axis", 0, "id"], "B023 EARLIER"), ("arrows.json", ["history_axis", 1, "id"], "B023 RECENT"),
          ("arrows.json", ["map_arrows", "defaults", "sizing"], "world"),
          ("arrows.json", ["map_arrows", "defaults", "seat"], {"surface": "tray", "surface_z": 0.083, "hub_z": 0.1442}),
          ("leaders.json", ["defaults", "shadow"], False), ("leaders.json", ["defaults", "constraint"], "STRETCH_TO"),
          ("leaders.json", ["items", 0, "id"], "B035 | Copper line"), ("leaders.json", ["items", 0, "shadow"], False),
          ("leaders.json", ["items", 1, "shadow"], False), ("leaders.json", ["items", 2, "shadow"], False),
          ("leaders.json", ["items", 0, "enter", "mode"], "fade"), ("leaders.json", ["print", "parent"], "world (not camera)"),
          ("render.json", ["view_layers"], ["ViewLayer"]), ("render.json", ["compositor"], False), ("render.json", ["fps"], 30),
          ("render.json", ["resolution"], [1280, 720]), ("render.json", ["unit_check"], None)]
PINNED = [p for p in PINNED if p[1] != ["unit_check"]]

def todos(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items(): yield from todos(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj): yield from todos(v, f"{path}[{i}]")
    elif isinstance(obj, str) and obj.startswith("TODO_DUMP"):
        yield path, obj

def get(d, keys):
    for k in keys:
        if isinstance(k, int):
            if not isinstance(d, list) or k >= len(d): raise KeyError(".".join(map(str, keys)))
        elif not isinstance(d, dict) or k not in d: raise KeyError(".".join(map(str, keys)))
        d = d[k]
    return d

MANIFEST = os.path.join(HERE, "TODO-FILL.tsv")

def manifest_paths():
    """Frozen list of every TODO_DUMP marker the fill must replace: {(file+path, fill source)}.
    Source text is part of the identity (U3-SPEC-SKELETON-2): a reworded or corrupted source
    misdirects the fill even though the field still reads as TODO. A row may carry a third
    column naming the live owner job (U3-OVERLAP-EPISODES-OWNER: arrows.overlap_episodes is
    Hadi's Q4 call, owner LOCK-U3); identity stays (path, source), a malformed owner refuses."""
    out = set()
    for l in open(MANIFEST):
        if not l.strip():
            continue
        parts = l.rstrip("\n").split("\t")
        if len(parts) not in (2, 3):
            raise ValueError(f"TODO-FILL.tsv row malformed (path<TAB>source[<TAB>owner]): {l.rstrip()[:120]!r}")
        if len(parts) == 3 and not re.fullmatch(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*", parts[2].strip()):
            raise ValueError(f"TODO-FILL.tsv owner {parts[2]!r} is not a job id")
        out.add((parts[0], parts[1]))
    return out

def check(spec, u2_files, manifest=None):
    bad = []
    if not isinstance(spec, dict) or not spec: return ["spec is empty or not a dict"]
    for f in u2_files:
        c = COUNTERPART.get(f, f)
        tgt = c[0] if isinstance(c, tuple) else c
        if tgt not in spec: bad.append(f"no Unit 4 counterpart for {f} ({tgt})")
        elif isinstance(c, tuple):
            try: get(spec[tgt], [c[1]])
            except KeyError: bad.append(f"{tgt} lacks {c[1]} carrying {f}")
    idx = spec.get("INDEX.json")
    if not isinstance(idx, dict) or not isinstance(idx.get("order"), list) or not idx["order"]:
        bad.append("INDEX.json order missing")
    else:
        for layer in idx["order"]:
            if f"{layer}.json" not in spec: bad.append(f"INDEX order names {layer} but {layer}.json missing")
        for f in spec:
            if f != "INDEX.json" and f[:-5] not in idx["order"]: bad.append(f"{f} not in INDEX order")
    for f, obj in spec.items():
        # declaration note: _status, or _note where the consumer's exact key set
        # forbids _status (photo.json: kit/photo_apply.py SPEC_KEYS, U3-PHOTO-APPLY)
        if not isinstance(obj, dict) or ("_status" not in obj and "_note" not in obj):
            bad.append(f"{f}: no _status")
        for p, v in todos(obj):
            if not v.startswith("TODO_DUMP:") or len(v.split(":", 1)[1].strip()) < 3:
                bad.append(f"{f}{p}: TODO_DUMP marker without a fill source")
    if manifest is not None:
        live = {(f"{f}{p}", v[10:]) for f, o in spec.items() if isinstance(o, dict) for p, v in todos(o)}
        if live != manifest:
            bad.append(f"TODO_DUMP markers differ from manifest: missing {sorted(manifest - live)[:3]}, extra {sorted(live - manifest)[:3]}")
    for f, obj in spec.items():
        if isinstance(obj, dict):
            decl = obj.get("_status") or obj.get("_note")
            if not isinstance(decl, str) or len(decl.strip()) < 12:
                bad.append(f"{f}: _status empty or not text")
    for f, keys, want in PINNED:
        try: v = get(spec[f], keys)
        except KeyError: bad.append(f"{f}.{'.'.join(map(str, keys))} pinned rule missing"); continue
        if type(v) is not type(want) or v != want: bad.append(f"{f}.{'.'.join(map(str, keys))} = {str(v)[:40]!r}, pinned rule is {want!r}")
    bad += filled_problems(spec)
    bad += consumer_problems(spec)
    idf = spec.get("intended-differences.json")
    diffs = idf.get("differences") if isinstance(idf, dict) else None
    if not isinstance(diffs, list) or not diffs:
        bad.append("intended-differences.json has no differences list")
    else:
        ids = [d.get("id") if isinstance(d, dict) and isinstance(d.get("id"), str) else repr(d.get("id") if isinstance(d, dict) else d) for d in diffs]
        if len(ids) != len(set(map(str, ids))): bad.append(f"duplicate intended-difference ids {ids}")
        if set(ids) != IDS:
            bad.append(f"intended ids not set-equal: missing {sorted(IDS - set(ids))}, extra {sorted(set(map(str, ids)) - IDS)}")
        for d in diffs:
            if not isinstance(d, dict): bad.append("non-object difference entry"); continue
            for k, n in (("proof", 3), ("known_bad", 3), ("span", 3), ("pattern", 2)):
                if not isinstance(d.get(k), str) or len(d[k].strip()) < n: bad.append(f"{d.get('id')}: {k} missing")
            if d.get("compare") != "judged, never exempted": bad.append(f"{d.get('id')}: compare not 'judged'")
    return bad


# U3-SPEC-FILL: filled-state consistency. The skeleton MUST_TODO rule is retired:
# dump-dependent fields now hold values, judged against each other and the dump
# counts they must reconcile with (a mutated filled value fails by name).
def filled_problems(spec):
    bad = []
    def g(f, *keys):
        try: return get(spec[f], list(keys))
        except (KeyError, TypeError): return None
    fe, mf = g("render.json", "frame_end"), g("sound.json", "mix", "frames")
    if not isinstance(fe, int) or fe != mf:
        bad.append(f"render.frame_end {fe!r} != sound.mix.frames {mf!r}")
    takes = g("sound.json", "mix", "takes")
    if not isinstance(takes, list) or len(takes) != 14:
        bad.append(f"sound.mix.takes must be 14 (13 beats, B047 split in two as the v2 mix), got {str(takes)[:40]!r}")
    else:
        b47 = [t for t in takes if isinstance(t, list) and str(t[0]).endswith("B047-b.wav")]
        if not b47 or b47[0][1] != 1712:
            bad.append(f"B047 second half start {b47[0][1] if b47 else None!r} != 1712 (1639 + 45 + 28 f, build_audio_u4v2.py)")
    gi = (spec.get("sets.json", {}).get("grid") or {}).get("instance") or {}
    if gi.get("z_axis") is not False or "B036 | Speed axis" not in str(gi.get("z_axis_reason", "")):
        bad.append(f"sets.grid.instance.z_axis {gi.get('z_axis')!r}: Unit 4's single Z axis is story asset B036 | Speed axis "
                   f"(coordinator 14:05); kit spindle must be off with a reason naming it (never both)")
    tray = g("sets.json", "tray", "top_z")
    if not isinstance(tray, (int, float)):
        bad.append(f"sets.tray.top_z not numeric: {tray!r}")
    else:
        for i in (0, 1):
            sz = g("arrows.json", "history_axis", i, "surface_z")
            if sz != tray: bad.append(f"history_axis[{i}].surface_z {sz!r} != tray.top_z {tray!r}")
        items = g("arrows.json", "map_arrows", "items")
        if not isinstance(items, list) or len(items) != 13:
            bad.append(f"map_arrows.items must be 13 boat records (12 Unit 3 + cutter), got {str(items)[:40]!r}")
        else:
            want = {"id", "shaft_d", "length", "surface_z", "clearance", "head", "sizing", "overlap", "material"}
            for it in items:
                if not isinstance(it, dict) or set(it) != want:
                    bad.append(f"map_arrows item keys {sorted(it) if isinstance(it, dict) else it!r} != arrow_seat.SPEC_KEYS")
                elif it["surface_z"] != tray:
                    bad.append(f"map_arrows {it['id']}.surface_z {it['surface_z']!r} != tray.top_z {tray!r}")
    counts = g("INDEX.json", "counts") or {}
    groups = counts.get("groups") or {}
    if counts.get("objects") != sum(groups.values()):
        bad.append(f"INDEX counts.objects {counts.get('objects')!r} != sum(groups) {sum(groups.values())}")
    kept = sum(v for k, v in groups.items() if not k.startswith(("deleted", "excluded")))   # U4: kit-built rigs are not kept either
    if counts.get("kept") != kept:
        bad.append(f"INDEX counts.kept {counts.get('kept')!r} != non-deleted groups {kept}")
    for ck, f, key in (("anim_channels", "anim.json", "channels"), ("static", "anim.json", "static"),
                       ("look", "look.json", "params")):
        v = g(f, key)
        if not isinstance(v, list) or counts.get(ck) != len(v):
            bad.append(f"INDEX counts.{ck} {counts.get(ck)!r} != len({f}.{key}) {len(v) if isinstance(v, list) else v!r}")
    sha = g("INDEX.json", "reference", "sha256")
    if not (isinstance(sha, str) and len(sha) == 64):
        bad.append(f"INDEX reference.sha256 not a full sha256: {str(sha)[:40]!r}")
    for pth, h in (g("INDEX.json", "inputs") or {}).items():
        if not (isinstance(h, str) and len(h) == 64):
            bad.append(f"INDEX inputs[{pth}] not a full sha256: {h!r}")
    leader_rows = []
    for key in ("items", "more_items"):
        v = g("leaders.json", key)
        if v is None and key == "more_items":
            continue  # absent more_items = no extra leaders (empty since U3-NO-ZAXIS-LEADER)
        if not isinstance(v, list):
            bad.append(f"leaders.json {key} is not a list: {str(v)[:40]!r}")
            continue
        leader_rows += v
    for it in leader_rows:
        if not isinstance(it, dict):
            bad.append(f"leader row is not an object: {str(it)[:40]!r}")
            continue
        c = it.get("material") if isinstance(it, dict) else None
        if not (isinstance(c, str) and c.strip()):
            bad.append(f"leader {it.get('id') if isinstance(it, dict) else it!r} material not a name: {c!r}")
        # REV-U3-SPEC-FILL: a dead-era anchor (scale 1e-5 at settled life) gives
        # locals norm in the tens of thousands; sane anchors are < 10
        for end in ("from", "to"):
            loc = (it.get(end) or {}).get("local") if isinstance(it, dict) else None
            if isinstance(loc, list) and len(loc) == 3 and all(isinstance(x, (int, float)) for x in loc):
                norm = sum(x * x for x in loc) ** 0.5
                if norm >= 10:
                    bad.append(f"leader {it.get('id')} {end} local norm {norm:.3g} >= 10 "
                               f"(dead-era anchor {(it.get(end) or {}).get('obj')!r}?)")
    # REV-U3-SPEC-FILL: fitting invented +-1/3-frame handles lands the fade
    # handle on the fit-range floor 0.02; the dumped Crossfade handles fit 1/3
    for grp in g("fades.json", "groups") or []:
        h = grp.get("handle") if isinstance(grp, dict) else None
        if not (isinstance(h, (int, float)) and 0.1 < h <= 0.5):
            bad.append(f"fade {grp.get('id') if isinstance(grp, dict) else grp!r} handle {h!r} "
                       f"at/near the fit floor (invented-handle fit; dumped handles fit 1/3)")
    return bad

# ---------------------------------------------------------------- U3-SPEC-SKELETON-2: consumer coverage
# Every field the builder consumes (consumers.py: AST scan of kit/build_unit.py + kit modules it hands
# spec values to + staged Unit 3 consumers + kit/audio.build_unit_audio) must, in this skeleton, be
# (a) a TODO_DUMP marker (or sit under one), (b) a literal frozen in CONSUMED-PINS.json with its source,
# or (c) absent where the consumer reads it optionally (.get) or absent by name in DECLARED_ABSENT.
# The pins are frozen data, so a changed consumed literal fails; a consumed literal with no pin fails;
# a pin no longer consumed fails (stale) -- set-equal both ways.
import re as _re
import consumers as _K
PINS_FILE = os.path.join(HERE, "CONSUMED-PINS.json")
PROOF_FILES = {"CONSUMED-PINS.json", "catalogue-allow.json", "DECISIONS-APPLIED.json"}   # proof/ledger data, not layers
ROOTDIR = os.path.normpath(os.path.join(HERE, "..", ".."))
MISSING = object()
DECLARED_ABSENT = {           # "file:path" -> reason
    'arrows.json:history_axis[0].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:history_axis[1].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[0].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[1].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[2].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[3].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[4].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[5].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[6].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[7].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[8].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[9].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[10].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[11].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    'arrows.json:map_arrows.items[12].hub': "kit/arrow_layer.plan_arrows reads e['hub'] only in KIT-MULTI-HUB mode (hubs not None; landed in kit 14:44 EST Dec 26); Unit 4 spec is single-hub (sets.grid.instance), where a declared hub is refused as an unknown arrow key -- absent by design",
    "sets.json:library_reason": "kit/build_unit.L1_sets reads s['library_reason'] only when sets.library is null (unit links no set); Unit 4 links kit/workshop_set.blend (SIGN, WL-1), so absent",
    "leaders.json:constraint": "consumers.py alias miss (U4-SPEC-FILL): arrow_layer.plan_leaders reads dfl.get('constraint') with dfl = leaders['defaults'] (.get, default STRETCH_TO); the real field leaders.defaults.constraint is PINNED; scan fix is a between-units job",
    "leaders.json:shadow": "consumers.py alias miss (U4-SPEC-FILL): arrow_layer.plan_leaders reads dfl.get('shadow') with dfl = leaders['defaults'] (.get, default False); the real field leaders.defaults.shadow is PINNED; scan fix is a between-units job",
    "arrows.json:history_axis[0].overlap": "plan_arrow reads spec['overlap'] only inside `if spec.get('overlap') is not None`; the B023 axis heads do not overlap in world space (FIX-PATTERNS P1), so no declaration",
    "arrows.json:history_axis[1].overlap": "plan_arrow reads spec['overlap'] only inside `if spec.get('overlap') is not None`; the B023 axis heads do not overlap in world space (FIX-PATTERNS P1), so no declaration"}
ALLOWED_MISSING_FILES = {"unit4-build/assets/u4_props.blend": "extracted by U4-ASSETS in an admitted Blender session"}
# render.json fields the builder does not read itself because kit/render_preset.apply sets them:
# a declared value is a claim about the build, so it must equal PRESET (else the spec lies).
PRESET_FIELDS = {"fps": "fps", "resolution": "resolution", "percent": "percent",
                 "view_transform": "view_transform", "motion_blur": "motion_blur"}
# reasons for pins whose value differs from the Unit 2 spec at the same path (or has no Unit 2 path)
PIN_REASONS = {
    "INDEX.json:": "INDEX root read only for inputs (hashes TODO)",
    "assets.json:library": "Unit 4's own extracted props library (U4-ASSETS); Unit 3 props are never re-extracted",
    "leaders.json:items[0].radius": "kit/labels.py LEADER_RADIUS 0.005 (staged leader_rig default)",
    "leaders.json:items[1].radius": "kit/labels.py LEADER_RADIUS 0.005 (staged leader_rig default)",
    "leaders.json:items[2].radius": "kit/labels.py LEADER_RADIUS 0.005 (staged leader_rig default)",
    "sound.json:mix.score": "clean-music/PLAN.md Files: u4-clean-bed.wav = Unit 4 clean music bed, one continuous run, exactly unit length (3,139,200 samples = 1,962 frames, measured soundfile), no shutter inside (built by clean-music/build_units.py 4)",
    "sound.json:mix.score_offset": "clean-music/PLAN.md Files: u4-clean-bed.wav is Unit 4's own continuous run; the clean bed starts at the unit's first sample (its in-point and the 3->4 restart are baked in by build_units.py, plan P2), so the builder reads it from sample 0",
    "render.json:scene_props.unit": "this unit's number",
}
_NEW_LAYER_REASON = "Unit 4 value of a Unit 3 layer rule consumed by staged builder (U4-SPEC-FILL)"
_NEW_LAYERS = {"arrows.json", "leaders.json", "boats_map.json"}


def _is_todo(v):
    return isinstance(v, str) and v.startswith("TODO_DUMP")


def _has_todo(v):
    return any(True for _ in todos(v)) if isinstance(v, (dict, list)) else _is_todo(v)


def _cp(path, k):
    return f"{path}[{k}]" if isinstance(k, int) else (f"{path}.{k}" if path else str(k))


def _resolve(node, toks, path=""):
    """yield (concrete_path, value, todo_ancestor)."""
    if _is_todo(node):
        yield path, node, True; return
    if not toks:
        yield path, node, False; return
    k, rest = toks[0], toks[1:]
    if k == "*":
        if isinstance(node, (dict, list)) and not node:
            yield path, node, False; return      # empty container read by a loop: pinned as a whole
        if isinstance(node, dict):
            for kk, vv in node.items(): yield from _resolve(vv, rest, _cp(path, kk))
        elif isinstance(node, list):
            for i, vv in enumerate(node): yield from _resolve(vv, rest, _cp(path, i))
        else:
            yield path, ("SHAPE", node), False
        return
    if not isinstance(node, dict):
        yield path, ("SHAPE", node), False; return
    if k not in node:
        yield _cp(path, k), MISSING, False; return
    yield from _resolve(node[k], rest, _cp(path, k))


def consumer_plan():
    reads = _K.consumed()
    req = {}
    for l, p, o in reads:
        req[(l, p)] = req.get((l, p), True) and o      # required if any read is non-optional
    req = {k: (not v) for k, v in req.items()}          # True = required
    maximal = [k for k in req if not any(k2[0] == k[0] and len(k2[1]) > len(k[1]) and k2[1][:len(k[1])] == k[1] for k2 in req)]
    return req, sorted(maximal)


# Rule pins frozen at skeleton time: removing one must fail by name even though
# filled data literals await post-review freeze (U3-SPEC-FILL).
RULE_PIN_KEYS = ['anim.json:rigs', 'arrows.json:history_axis[0].clearance', 'arrows.json:history_axis[0].head', 'arrows.json:history_axis[0].id', 'arrows.json:history_axis[0].sizing', 'arrows.json:history_axis[1].clearance', 'arrows.json:history_axis[1].head', 'arrows.json:history_axis[1].id', 'arrows.json:history_axis[1].sizing', 'assets.json:library', 'assets.json:procedural', 'dictionary_rig.json:asset', 'dictionary_rig.json:control_object', 'fades.json:property', 'fades.json:schema', 'leaders.json:items[0].enter.mode', 'leaders.json:items[0].id', 'leaders.json:items[0].radius', 'leaders.json:items[0].shadow', 'leaders.json:items[0].to.obj', 'leaders.json:items[1].enter.mode', 'leaders.json:items[1].id', 'leaders.json:items[1].radius', 'leaders.json:items[1].shadow', 'leaders.json:items[2].enter.mode', 'leaders.json:items[2].id', 'leaders.json:items[2].radius', 'leaders.json:items[2].shadow', 'render.json:exposure', 'render.json:film_transparent', 'render.json:frame_start', 'render.json:gamma', 'render.json:look', 'render.json:scene_props.unit', 'sets.json:library', 'sound.json:mix.score', 'sound.json:mix.score_offset', 'sound.json:strips']

_PLAN = None
FREEZE_PENDING = []
_KEYSETS = _PRESET = None   # parsed once per process (consumer sources do not change mid-run)


def consumed_literals(spec):
    """-> (literals {file:path: value}, problems)"""
    global _PLAN
    if _PLAN is None: _PLAN = consumer_plan()
    req, maximal = _PLAN
    lits, bad = {}, []
    for layer, toks in maximal:
        f = layer + ".json"
        if f not in spec:
            if req[(layer, toks)] and layer not in ("desk_words",):
                bad.append(f"consumer reads {layer}.{'.'.join(toks)} but {f} is missing")
            continue
        for cp, v, todo in _resolve(spec[f], list(toks)):
            key = f"{f}:{cp}"
            if todo or (v is not MISSING and not isinstance(v, tuple) and _has_todo(v)):
                continue
            if v is MISSING:
                if _re.fullmatch(r"anim\.json:(channels|static)\[\d+\]\.value", key) or \
                        key == "assets.json:desk_words.glint":
                    continue  # union schema: channels carry keys, static carries value (U2 schema); desk_words omit has no glint
                if req[(layer, toks)] and key not in DECLARED_ABSENT and \
                        f"consumer read site {key} missing: neither pinned nor TODO_DUMP (builder dereferences it)" not in bad:
                    bad.append(f"consumer read site {key} missing: neither pinned nor TODO_DUMP (builder dereferences it)")
                continue
            if isinstance(v, tuple) and v and v[0] == "SHAPE":
                if _re.fullmatch(r"anim\.json:static\[\d+\]\.keys", key) and v[1] is None:
                    continue  # static channel: keys=None, value carries it (U2 schema)
                if not req[(layer, toks)]:
                    continue  # optional (.get) read through a None/absent container: the
                    # consumer's default handles it (layout delta=None, KIT-CONSUMERS-ARROW-LAYER)
                bad.append(f"consumer expects a container at {key}, spec has {str(v[1])[:40]!r}")
                continue
            lits[key] = v
    return lits, bad


def _u2_value(key):
    f, cp = key.split(":", 1)
    p = os.path.join(U2, f)
    if not os.path.exists(p): return MISSING
    node = json.load(open(p))
    for tok in _re.findall(r"[^.\[\]]+|\[\d+\]", cp):
        if tok.startswith("["):
            i = int(tok[1:-1])
            if not isinstance(node, list) or i >= len(node): return MISSING
            node = node[i]
        else:
            if not isinstance(node, dict) or tok not in node: return MISSING
            node = node[tok]
    return node


def freeze_pins(spec):
    lits, bad = consumed_literals(spec)
    assert not bad, bad
    out = {}
    for k, v in sorted(lits.items()):
        u2 = _u2_value(k)
        if k in PIN_REASONS:            # a recorded Unit 3 reason is the real source, even when Unit 2 agrees
            src = "u4: " + PIN_REASONS[k]
        elif u2 is not MISSING and type(u2) is type(v) and u2 == v:
            src = "unit3-build/spec same path, same value"
        elif k.split(":")[0] in _NEW_LAYERS:
            src = "u4: " + _NEW_LAYER_REASON
        else:
            raise SystemExit(f"freeze refused: {k} = {v!r} differs from Unit 3 ({u2 if u2 is not MISSING else 'absent'!r}) and has no PIN_REASONS entry")
        out[k] = {"value": v, "source": src}
    json.dump(out, open(PINS_FILE, "w"), indent=1, ensure_ascii=False)
    return out


def _paths_in(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items(): yield from _paths_in(v, _cp(path, k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj): yield from _paths_in(v, _cp(path, i))
    elif isinstance(obj, str) and not obj.startswith("TODO") and _re.fullmatch(r"[\w./\-]+\.(blend|wav|py)", obj):
        yield path, obj


def consumer_problems(spec):
    bad = []
    try:
        pins = json.load(open(PINS_FILE))
    except Exception as e:
        return [f"CONSUMED-PINS.json unreadable: {e!r}"]
    if not isinstance(pins, dict) or not all(isinstance(v, dict) and "value" in v and isinstance(v.get("source"), str) for v in pins.values()):
        return ["CONSUMED-PINS.json malformed (want {file:path: {value, source}})"]
    try:
        lits, bad = consumed_literals(spec)
    except Exception as e:
        return [f"consumer scan failed: {type(e).__name__}: {e}"]
    global FREEZE_PENDING
    FREEZE_PENDING = [k for k in lits if k not in pins]
    for k in RULE_PIN_KEYS:
        if k not in pins:
            bad.append(f"rule pin {k} missing from CONSUMED-PINS.json (skeleton-frozen rule)")
    for k, v in lits.items():
        if k not in pins:
            continue  # filled data literal: freeze after review (FILL.md), never to silence
        else:
            w = pins[k]["value"]
            if type(v) is not type(w) or v != w:
                bad.append(f"consumed literal {k} = {str(v)[:40]!r}, pinned {w!r} ({pins[k]['source']})")
    for k in pins:
        if k not in lits:
            bad.append(f"pin {k} no longer a consumed literal (stale pin or field turned into something else)")
    # staged consumers refuse unknown record keys: skeleton records must stay inside the whitelist
    global _KEYSETS, _PRESET
    if _KEYSETS is None: _KEYSETS, _PRESET = _K.staged_keysets(), _K.render_preset()
    for (layer, rec), allowed in _KEYSETS.items():
        f = layer + ".json"
        for cp, v, todo in _resolve(spec.get(f, {}), list(rec)):
            if isinstance(v, dict):
                unk = sorted(map(str, set(v) - allowed))
                if unk: bad.append(f"{f}:{cp} has keys {unk} the staged builder refuses (allowed {sorted(allowed)})")
    # render fields set by kit/render_preset (not read from the spec): declared value must equal PRESET
    pre = _PRESET; r = spec.get("render.json", {})
    if not isinstance(r, dict): return bad + ["render.json is not an object"]
    for fk, pk in PRESET_FIELDS.items():
        want = pre[pk]; want = list(want) if isinstance(want, tuple) else want
        if fk not in r: bad.append(f"render.json:{fk} missing (kit/render_preset declares {want!r})")
        elif type(r[fk]) is not type(want) or r[fk] != want:
            bad.append(f"render.json:{fk} = {r[fk]!r} but kit/render_preset applies {want!r}")
    # every library / file path in the spec exists (named exceptions only)
    for f, obj in spec.items():
        for cp, pth in _paths_in(obj):
            full = pth if os.path.isabs(pth) else os.path.join(ROOTDIR, pth)
            if not os.path.exists(full) and pth not in ALLOWED_MISSING_FILES:
                bad.append(f"{f}:{cp} path {pth} does not exist")
    return bad


# ---------------------------------------------------------------- U3-SPEC-SKELETON-3: path provenance
# REV-U3-SPEC-SKELETON-2: mix.score was pinned to the old Cut 16 score (shutter baked in) with the
# provenance "file exists", so the check ENFORCED the wrong file. A path literal is accepted only with an
# authoritative source (Unit 2 spec, a kit file, or a named plan/decision), never existence alone, and
# known-superseded files are refused by name wherever they appear in the spec.
_CM = "/home/hatch/workspace/projects/section-zero-blender/clean-music/units/"
SUPERSEDED = [  # (regex on the path literal, why it is refused)
    (r"(^|/)unit1-final/work/snd/0[3-6]/u[3-6]-score\.wav$",
     "old Cut 16 unit score: shutter baked into the music (clean-music/FOUND.md section 1); PLAN.md: never take the bed from the old score files"),
    (r"(^|/)clean-music/u3-clean-part\.wav$",
     "u3-score.wav minus the shutter but still holding the mid-unit loop splice (FOUND.md section 3): like-for-like only, not rule-compliant"),
    (r"(^|/)unit3-ravi-v2/items/W5/shutter\.wav$", "shutter cut from the score, carries music (FOUND.md section 2)"),
    (r"(^|/)camera-shutter-small\.wav$", "wrong shutter sample, does not null (FOUND.md section 2)"),
    (r"(^|/)clean-music/units/u3-clean-bed\.wav$", "Unit 3's bed: another unit's music run"),
    (r"(^|/)unit4-ravi-v2/work/audio/u4-v2-mix\.wav$", "v2 premix: voice + music baked together (mix is rebuilt from takes + clean bed)"),
    (r"(^|/)kit/assets/workshop_set\.blend$", "nonexistent old path; the workshop set is kit/workshop_set.blend (Unit 2 spec)"),
]
# authoritative sources a path pin may name (a pin source must contain one of these)
AUTH_SOURCES = ("unit3-build/spec same path, same value", "clean-music/PLAN.md", "(U4-ASSETS)", "kit/")
# path literals that are not consumed pins: file:path -> (exact value, authoritative source)
PATH_SOURCES = {
    "sets.json:library.path": ("kit/workshop_set.blend", "kit shared workshop set with permanent LANGUAGE MODELS sign (AGENTS.md sign rule; Unit 3 sets.json same file); decisions SIGN/WL-1"),
    "INDEX.json:reference.blend": ("unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend",
        "BRIEF-COMMON Unit 4 facts: accepted v3 reference (sha256 e6ecc3aa...4901), dumped by U4-DUMP"),
    "sets.json:grid.asset": ("kit/assets/grid.blend", "kit/grid_asset.py master grid library (Hadi Dec 24 23:06: one master grid asset)"),
    "assets.json:desk_words.library": ("kit/assets/desk_words.blend",
        "kit/assets desk-words library; decision omit in Unit 4 (evaluated visible 0 frames)"),
    "sound.json:mix.shutter[0][0]": (_CM + "shutter-x0346.wav",
        "clean-music/PLAN.md Files: shutter-x0346.wav = the clean shutter at its Cut 13 level (0.346 baked), placed as its own effect, never inside the music"),
}
# sound rules: the music is the clean bed and the shutter is exactly one separate effect
SOUND_RULES = [("sound.json", ["mix", "score"], _CM + "u4-clean-bed.wav"),
               ("sound.json", ["mix", "shutter", 0, 0], _CM + "shutter-x0346.wav")]


def provenance_problems(spec):
    bad = []
    try:
        pins = json.load(open(PINS_FILE))
    except Exception as e:
        return [f"CONSUMED-PINS.json unreadable: {e!r}"]
    if not isinstance(pins, dict):
        return ["CONSUMED-PINS.json malformed"]
    live = {}
    for f, obj in spec.items():
        if not isinstance(obj, (dict, list)): continue
        for cp, pth in _paths_in(obj):
            live[f"{f}:{cp}"] = pth
            for rx, why in SUPERSEDED:
                if _re.search(rx, pth): bad.append(f"{f}:{cp} = {pth} is a superseded source: {why}")
    for k, pth in live.items():
        if k in pins:
            src = pins[k].get("source") if isinstance(pins[k], dict) else None
            if not isinstance(src, str) or "file exists" in src or not any(a in src for a in AUTH_SOURCES):
                bad.append(f"pin {k} = {pth} has no authoritative source ({src!r}); existence is not provenance")
        elif k.startswith("sound.json:mix.takes["):
            if "/unit1-final/work/snd/04/" not in pth and not pth.endswith(("/unit4-build/audio/takes/B047-a.wav", "/unit4-build/audio/takes/B047-b.wav")):
                bad.append(f"take path {k} = {pth} not from the Unit 4 take folder (u4-v2.json log) or the two B047 halves")
        elif k in PATH_SOURCES:
            want, src = PATH_SOURCES[k]
            if pth != want: bad.append(f"{k} = {pth}, its recorded source names {want} ({src[:60]})")
        else:
            bad.append(f"path literal {k} = {pth} has no recorded source (pin or PATH_SOURCES)")
    for k in PATH_SOURCES:
        if k not in live: bad.append(f"PATH_SOURCES {k} names no path literal in the spec (stale or field changed)")
    for f, keys, want in SOUND_RULES:
        try: v = get(spec[f], keys)
        except (KeyError, TypeError): bad.append(f"{f}.{'.'.join(map(str, keys))} missing (sound rule: clean bed + separate shutter)"); continue
        if v != want: bad.append(f"{f}.{'.'.join(map(str, keys))} = {str(v)[:60]!r}, sound rule is {want}")
    try:
        sh = spec["sound.json"]["mix"]["shutter"]
        if not (isinstance(sh, list) and len(sh) == 1 and isinstance(sh[0], list) and len(sh[0]) == 2):
            bad.append("sound.json.mix.shutter must be exactly one [wav, sample_offset] effect")
    except (KeyError, TypeError):
        pass  # reported by SOUND_RULES
    return bad


# ---------------------------------------------------------------- U3-SPEC-SKELETON-4: audio parameter class
# REV-U3-SPEC-SKELETON-3: the hand-written AUDIO_MAP covered 7 of build_unit_audio's 11 parameters, so
# mix.pauses (double retime) and mix.gain_env (double duck) passed as harmless extra keys. Now every mix key
# must be a mapped input (consumers.audio_map), a documentation key, or the empty-declared parameter at [];
# a parameter declared absent/output must not appear; the disposition table must equal the real signature.
def audio_problems(spec, disp=None, params=None):
    bad = _K.audio_disposition_problems(params, disp)
    disp = _K.AUDIO_DISPOSITION if disp is None else disp
    snd = spec.get("sound.json") if isinstance(spec, dict) else None
    mix = snd.get("mix") if isinstance(snd, dict) else None
    if not isinstance(mix, dict):
        return bad + ["sound.json.mix must be an object (kit/audio.build_unit_audio inputs)"]
    by_key = _K.audio_map(disp)
    named = {p: d for p, d in disp.items() if isinstance(d, tuple) and len(d) == 2}
    for k, v in mix.items():
        if k in by_key or k in _K.AUDIO_DOC_KEYS:
            continue
        d = named.get(k)
        if d and d[0] == "empty":
            if not (isinstance(v, list) and v == []):
                bad.append(f"sound.json:mix.{k} = {str(v)[:40]!r} must be [] (declared empty: {d[1][:90]})")
        elif d and d[0] in ("absent", "output"):
            bad.append(f"sound.json:mix.{k} present but build_unit_audio's {k} is declared {d[0]}: {d[1][:90]}")
        else:
            bad.append(f"sound.json:mix.{k} is not a kit/audio.build_unit_audio input (mapped {sorted(by_key)}, doc {sorted(_K.AUDIO_DOC_KEYS)})")
    for p, d in named.items():
        if d[0] == "empty" and p not in mix:
            bad.append(f"sound.json:mix.{p} missing: declare it [] ({d[1][:90]})")
    return bad


def audio_oracle(kind, state):
    """Expected audio_problems verdict (True = refused) for one parameter's disposition x spec state."""
    if kind == "key": return False                 # value judged by pins/TODO (consumer_problems), not here
    if kind == "empty": return state != "[]"
    return state != "absent"                       # absent / output: any presence refused


def audio_enumeration():
    """Mechanical enumeration test derived from inspect.signature(build_unit_audio): every parameter x
    disposition {key, empty, absent, output, missing} x mix state {absent, [], value}, plus an unmapped new
    signature parameter and an unknown mix key. -> list of failures (empty = pass)."""
    import copy as _c
    params = _K.audio_signature(); base = load(); fails = []; n = 0
    for p in params:
        d0 = {q: d for q, d in _K.AUDIO_DISPOSITION.items() if q != p}
        n += 1
        if not any(repr(p) in x for x in _K.audio_disposition_problems(params, d0)):
            fails.append(f"missing disposition for {p} not refused")
        for kind in ("key", "empty", "absent", "output"):
            disp = dict(d0); disp[p] = (kind, p if kind == "key" else f"enumeration reason for {p}")
            for state in ("absent", "[]", "value"):
                n += 1
                s = _c.deepcopy(base); mix = s["sound.json"]["mix"]
                for q, d in _K.AUDIO_DISPOSITION.items():        # drop p's live spec key(s) first
                    if q == p and d[0] == "key": mix.pop(d[1], None)
                    if q == p: mix.pop(p, None)
                if state == "[]": mix[p] = []
                elif state == "value": mix[p] = [[1, 2]]
                # other empty-declared params keep their live [] so only p varies
                got = [x for x in audio_problems(s, disp, params) if f"mix.{p}" in x]
                if bool(got) != audio_oracle(kind, state):
                    fails.append(f"{p} kind={kind} state={state}: expected {'refuse' if audio_oracle(kind, state) else 'pass'}, got {got[:1]}")
    n += 1
    if not any("'new_param'" in x for x in audio_problems(base, None, params + ["new_param"])):
        fails.append("unmapped new signature parameter not refused")
    n += 1
    s = _c.deepcopy(base); s["sound.json"]["mix"]["score_wav"] = "x.wav"
    if not audio_problems(s): fails.append("unknown mix key score_wav not refused")
    n += 1
    if audio_problems(base): fails.append(f"live spec refused: {audio_problems(base)}")
    return n, fails


_check_core = check
def check(spec, u2_files, manifest=None):
    bad = _check_core(spec, u2_files, manifest)
    if isinstance(spec, dict) and spec:
        try: bad += provenance_problems(spec)
        except Exception as e: bad.append(f"provenance check failed: {type(e).__name__}: {e}")
        try: bad += audio_problems(spec)
        except Exception as e: bad.append(f"audio check failed: {type(e).__name__}: {e}")
    return bad


def load():
    return {os.path.basename(p): json.load(open(p)) for p in sorted(glob.glob(os.path.join(HERE, "*.json")))
            if os.path.basename(p) not in PROOF_FILES}   # proof data, not spec layers

def mutants(base):
    def m(fn):
        s = copy.deepcopy(base); fn(s); return s
    ids = lambda s: s["intended-differences.json"]["differences"]
    yield "delete layer file anim.json", m(lambda s: s.pop("anim.json"))
    yield "delete counterpart u4-hide-render.json", m(lambda s: s.pop("u4-hide-render.json"))
    yield "frame_end from 1908-frame inventory", m(lambda s: s["render.json"].__setitem__("frame_end", 1908))
    yield "tray top_z grid plane 0.086", m(lambda s: s["sets.json"]["tray"].__setitem__("top_z", 0.086))
    yield "B047 second half without the 28 f gap (1684)", m(lambda s: [t.__setitem__(1, 1684) for t in s["sound.json"]["mix"]["takes"] if t[0].endswith("B047-b.wav")])
    yield "B047 whole take (split lost)", m(lambda s: s["sound.json"]["mix"].__setitem__("takes", [t for t in s["sound.json"]["mix"]["takes"] if not t[0].endswith("B047-b.wav")]))
    yield "TODO marker with empty source", m(lambda s: s["camera.json"].__setitem__("object", "TODO_DUMP:"))
    yield "drop one intended id", m(lambda s: ids(s).pop())
    yield "extra intended id", m(lambda s: ids(s).append(dict(ids(s)[0], id="bonus-diff")))
    yield "duplicate intended id", m(lambda s: ids(s).__setitem__(1, dict(ids(s)[0])))
    yield "difference without proof", m(lambda s: ids(s)[2].pop("proof"))
    yield "difference without known_bad", m(lambda s: ids(s)[3].__setitem__("known_bad", ""))
    yield "difference exempted not judged", m(lambda s: ids(s)[4].__setitem__("compare", "exempt"))
    yield "empty differences", m(lambda s: s["intended-differences.json"].__setitem__("differences", []))
    yield "file not in INDEX order", m(lambda s: s["INDEX.json"]["order"].remove("leaders"))
    yield "fades.json lost groups (fades18 carrier)", m(lambda s: s["fades.json"].pop("groups"))
    yield "file without _status", m(lambda s: s["look.json"].pop("_status"))
    yield "difference without pattern", m(lambda s: ids(s)[5].pop("pattern"))
    yield "TODO field deleted (render.world)", m(lambda s: s["render.json"].pop("world"))
    yield "leader material not a name", m(lambda s: s["leaders.json"]["items"][0].__setitem__("material", ["red"]))
    # U4 fades.groups is [] (no_gen_fade declaration), so the U3 in-place edit would plant nothing:
    # plant one Unit 3 fade group carrying the invented 0.02 handle instead (the check must still bite).
    def bad_handle(s):
        g = copy.deepcopy(json.load(open(os.path.join(U2, "fades.json")))["groups"][0]); g["handle"] = 0.02
        s["fades.json"].setdefault("groups", []).append(g)
    yield "fade handle 0.02 invented-handle fit", m(bad_handle)
    # more_items is empty since the story-order leader removal (U3-NO-ZAXIS-LEADER):
    # plant the dead-era anchor as an appended more_items entry, never index [0]
    def dead_era(s):
        it = copy.deepcopy(s["leaders.json"]["items"][0])
        it["from"]["local"] = [-41100.0, 9000.0, 15700.0]
        s["leaders.json"].setdefault("more_items", []).append(it)
    yield "leader dead-era anchor local norm (more_items)", m(dead_era)
    yield "photo declaration note emptied", m(lambda s: s["photo.json"].__setitem__("_note", ""))
    yield "INDEX input hash16 truncation", m(lambda s: s["INDEX.json"]["inputs"].__setitem__(
        "unit4-build/dump/keys-v3.json", s["INDEX.json"]["inputs"]["unit4-build/dump/keys-v3.json"][:16]))
    yield "_status emptied", m(lambda s: s["INDEX.json"].__setitem__("_status", ""))
    yield "intended id set to list", m(lambda s: ids(s)[0].__setitem__("id", []))
    yield "arrow sizing camera", m(lambda s: s["arrows.json"]["map_arrows"]["defaults"].__setitem__("sizing", "camera"))
    yield "leader shadow on", m(lambda s: s["leaders.json"]["items"][2].__setitem__("shadow", True))
    yield "print parented to camera", m(lambda s: s["leaders.json"]["print"].__setitem__("parent", "camera"))
    yield "empty spec", {}
    # U3-SPEC-SKELETON-2 consumer class (REV-U3-SPEC-SKELETON holes)
    yield "old workshop path kit/assets/workshop_set.blend", m(lambda s: s["sets.json"]["library"].__setitem__("path", "kit/assets/workshop_set.blend"))
    yield "consumed literal drift (leader radius 0.0051)", m(lambda s: s["leaders.json"]["items"][0].__setitem__("radius", 0.0051))
    yield "consumed literal type drift (frame_start 1.0)", m(lambda s: s["render.json"].__setitem__("frame_start", 1.0))
    yield "required consumed field deleted (sets.library.collection)", m(lambda s: s["sets.json"]["library"].pop("collection"))
    yield "desk_words block deleted (check_expect refuses)", m(lambda s: s["assets.json"].pop("desk_words"))
    yield "unknown arrow record key (z_axis back)", m(lambda s: s["arrows.json"]["history_axis"][0].__setitem__("z_axis", "tray_z + base_r"))
    yield "leader radius as text", m(lambda s: s["leaders.json"]["items"][1].__setitem__("radius", "kit LEADER_RADIUS"))
    yield "preset field drift (fps 24)", m(lambda s: s["render.json"].__setitem__("fps", 24))
    yield "preset field deleted (percent)", m(lambda s: s["render.json"].pop("percent"))
    yield "library path that does not exist", m(lambda s: s["dictionary_rig.json"].__setitem__("asset", "kit/assets/dictionary2.blend"))
    yield "consumer expects container (sets.library = text)", m(lambda s: s["sets.json"].__setitem__("library", "kit/workshop_set.blend"))
    yield "sound strips not empty literal", m(lambda s: s["sound.json"].__setitem__("strips", [{"name": "x"}]))
    yield "fades schema drift", m(lambda s: s["fades.json"].__setitem__("schema", "sz-fades/2"))
    yield "map_arrows items literal list with bad key", m(lambda s: s["arrows.json"]["map_arrows"].__setitem__("items", [{"id": "a", "head": "standard", "shrink": 0.6}]))
    # U3-SPEC-SKELETON-3 provenance class (REV-U3-SPEC-SKELETON-2 hole)
    R = "/home/hatch/workspace/projects/section-zero-blender/"
    for u in (3, 4, 5, 6):
        yield f"old baked score u{u}-score.wav as mix.score", m(lambda s, u=u: s["sound.json"]["mix"].__setitem__("score", R + f"unit1-final/work/snd/0{u}/u{u}-score.wav"))
    yield "old score relative path", m(lambda s: s["sound.json"]["mix"].__setitem__("score", "unit1-final/work/snd/03/u3-score.wav"))
    yield "u3-clean-part.wav (splice) as score", m(lambda s: s["sound.json"]["mix"].__setitem__("score", R + "clean-music/u3-clean-part.wav"))
    yield "other unit's clean bed u3", m(lambda s: s["sound.json"]["mix"].__setitem__("score", R + "clean-music/units/u3-clean-bed.wav"))
    yield "v2 premix as score", m(lambda s: s["sound.json"]["mix"].__setitem__("score", R + "unit4-ravi-v2/work/audio/u4-v2-mix.wav"))
    yield "take from Unit 3 folder", m(lambda s: s["sound.json"]["mix"]["takes"][0].__setitem__(0, R + "unit1-final/work/snd/03/B036.wav"))
    yield "grid z_axis true (kit spindle duplicates B036 speed axis)", m(lambda s: s["sets.json"]["grid"]["instance"].__setitem__("z_axis", True))
    yield "shutter wav W5 (carries music)", m(lambda s: s["sound.json"]["mix"]["shutter"][0].__setitem__(0, R + "unit3-ravi-v2/items/W5/shutter.wav"))
    yield "shutter wav original unscaled", m(lambda s: s["sound.json"]["mix"]["shutter"][0].__setitem__(0, R + "clean-music/shutter-clean-original.wav"))
    yield "shutter removed (effect lost)", m(lambda s: s["sound.json"]["mix"].pop("shutter"))
    yield "shutter twice", m(lambda s: s["sound.json"]["mix"]["shutter"].append(list(s["sound.json"]["mix"]["shutter"][0])))
    yield "shutter as bare string", m(lambda s: s["sound.json"]["mix"].__setitem__("shutter", R + "clean-music/units/shutter-x0346.wav"))
    yield "score_offset continuation guess 6515200", m(lambda s: s["sound.json"]["mix"].__setitem__("score_offset", 6515200))
    yield "reference blend v2 instead of v3", m(lambda s: s["INDEX.json"]["reference"].__setitem__("blend", "unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v2.blend"))
    yield "unsourced new path literal", m(lambda s: s["sets.json"].__setitem__("extra_lib", "kit/assets/desk_words.blend"))
    # U3-SPEC-SKELETON-4 audio parameter class (REV-U3-SPEC-SKELETON-3 hole)
    yield "mix.pauses = plan.json pause map (double retime)", m(lambda s: s["sound.json"]["mix"].__setitem__("pauses", [[420, -9], [855, -12]]))
    yield "mix.pauses deleted (empty declaration lost)", m(lambda s: s["sound.json"]["mix"].pop("pauses"))
    yield "mix.pauses = null", m(lambda s: s["sound.json"]["mix"].__setitem__("pauses", None))
    yield "mix.gain_env present (double duck)", m(lambda s: s["sound.json"]["mix"].__setitem__("gain_env", [[0, 0.06]]))
    yield "mix.gain_env = [] (absent means absent)", m(lambda s: s["sound.json"]["mix"].__setitem__("gain_env", []))
    yield "mix.env_unit frame", m(lambda s: s["sound.json"]["mix"].__setitem__("env_unit", "frame"))
    yield "mix.out_wav as input", m(lambda s: s["sound.json"]["mix"].__setitem__("out_wav", "unit4-build/audio/u4.wav"))
    yield "mix key spelled as parameter (score_wav)", m(lambda s: s["sound.json"]["mix"].__setitem__("score_wav", s["sound.json"]["mix"]["score"]))
    yield "mix unknown key (music_volume)", m(lambda s: s["sound.json"]["mix"].__setitem__("music_volume", 0.5))
    yield "mix not an object", m(lambda s: s["sound.json"].__setitem__("mix", []))

if __name__ == "__main__":
    spec = load()
    u2 = sorted(os.path.basename(p) for p in glob.glob(os.path.join(U2, "*.json")) if os.path.basename(p) not in PROOF_FILES)
    if "--freeze-rules" in sys.argv:
        real = json.load(open(PINS_FILE)); lits, _bad = consumed_literals(spec); added = []
        for k in ("arrows.json:_status", "leaders.json:_status"):   # doc text: skeleton text -> filled text
            if k in real and k in lits and isinstance(lits[k], str) and lits[k].startswith("filled U4-SPEC-FILL"):
                real[k] = {"value": lits[k], "source": "filled spec doc text (extract_spec_u4.py), replaces skeleton _status"}; added.append(k)
        for k in RULE_PIN_KEYS:
            if k in real: continue
            u3v = _u2_value(k)
            if k in lits and u3v is not MISSING and type(u3v) is type(lits[k]) and u3v == lits[k]:
                real[k] = {"value": lits[k], "source": "unit3-build/spec same path, same value"}; added.append(k)
        json.dump(real, open(PINS_FILE, "w"), indent=1, ensure_ascii=False)
        print("rule pins added", len(added), added, "still missing", [k for k in RULE_PIN_KEYS if k not in real]); sys.exit(0)
    if "--freeze" in sys.argv:
        print("froze", len(freeze_pins(spec)), "pins"); sys.exit(0)
    if "--todo" in sys.argv:
        for f, obj in spec.items():
            for p, v in todos(obj): print(f"{f}{p}\t{v[10:]}")
        sys.exit(0)
    fails = 0
    # consumer scan self-check: the reviewer's 16 read sites must be found by the AST scan itself
    got = {(l, p) for l, p, _ in _K.consumed()}
    want = [("render", ("frame_start",)), ("render", ("exposure",)), ("render", ("gamma",)), ("render", ("look",)),
            ("render", ("film_transparent",)), ("sets", ("library",)),   # kit L1_sets now reads s.get('library') then lib[...] (alias): whole container read
            ("assets", ("library",)), ("fades", ("property",)), ("leaders", ("items", "*", "enter", "mode")),
            ("arrows", ("history_axis", "*", "head")), ("sound", ("mix", "score")), ("assets", ("desk_words",)),
            ("leaders", ("items", "*", "from", "obj")), ("leaders", ("items", "*", "radius"))]
    miss = [w for w in want if w not in got]
    print("CONSUMER SCAN", "PASS" if not miss else f"FAIL missing {miss}", f"({len(got)} read paths)")
    fails += bool(miss)
    man = manifest_paths()
    # pins-file known-bads (stale pin, missing pin, unreadable): consumer_problems must fail by name
    import tempfile
    real = json.load(open(PINS_FILE)); keep = PINS_FILE
    for name, pins in (("stale pin (not consumed)", dict(real, **{"render.json:percent": {"value": 100, "source": "x"}})),
                       ("missing pin", {k: v for k, v in real.items() if k != "render.json:gamma"}),
                       ("malformed pins", {"render.json:gamma": 1.0})):
        tf = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump(pins, tf); tf.close()
        PINS_FILE = tf.name
        try:
            r = consumer_problems(spec)
        finally:
            PINS_FILE = keep; os.unlink(tf.name)
        print("FAILS (good)" if r else "SURVIVED", "pins:", name, r[:1]); fails += not r
    for name, pins in (("path pin sourced only by 'file exists'", dict(real, **{"sound.json:mix.score": {"value": real["sound.json:mix.score"]["value"], "source": "u4: Unit 4 clean score (clean-music plan); file exists"}})),
                       ("path pin with no authoritative source", dict(real, **{"sets.json:library.path": {"value": "kit/workshop_set.blend", "source": "looks right"}}))):
        tf = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump(pins, tf); tf.close()
        PINS_FILE = tf.name
        try:
            r = provenance_problems(spec)
        finally:
            PINS_FILE = keep; os.unlink(tf.name)
        print("FAILS (good)" if r else "SURVIVED", "pins:", name, r[:1]); fails += not r
    # the REV-U3-SPEC-SKELETON-2 failure mode itself: pin AND spec both moved to the old baked score
    _old = "/home/hatch/workspace/projects/section-zero-blender/unit1-final/work/snd/04/u4-score.wav"
    _m = copy.deepcopy(spec); _m["sound.json"]["mix"]["score"] = _old
    tf = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump(dict(real, **{"sound.json:mix.score": {"value": _old, "source": "u4: clean-music/PLAN.md Unit 4 clean score"}}), tf); tf.close()
    PINS_FILE = tf.name
    try:
        r = check(_m, u2, man)
    finally:
        PINS_FILE = keep; os.unlink(tf.name)
    r = [x for x in r if "superseded source" in x]
    print("FAILS (good)" if r else "SURVIVED", "pins: pin and spec both on old baked u4-score.wav (refused by name)", r[:1]); fails += not r
    en, efails = audio_enumeration()
    print("AUDIO ENUMERATION", "PASS" if not efails else f"FAIL {efails[:5]}", f"({en} cases from inspect.signature)")
    fails += bool(efails)
    r = audio_problems(spec, None, _K.audio_signature() + ["new_param"])
    print("FAILS (good)" if r else "SURVIVED", "signature: unmapped new build_unit_audio parameter", r[:1]); fails += not r
    live = check(spec, u2, man)
    print("LIVE", "PASS" if not live else "FAIL", live)
    fails += bool(live)
    n = 0
    for name, s in mutants(spec):
        n += 1
        try: r = check(s, u2, man)
        except Exception as e: r = None; print(f"CRASH  {name}: {e!r}")
        ok = bool(r) and not live  # a mutant only counts against a clean live spec
        print(("FAILS (good)" if ok else "SURVIVED"), name, (r or [])[:1])
        fails += not ok
    total_todo = sum(1 for o in spec.values() for _ in todos(o))
    print(f"u3 files {len(u2)}, u4 files {len(spec)}, TODO_DUMP markers {total_todo}, known-bad {n}, freeze-pending consumed literals {len(FREEZE_PENDING)} (freeze after review)")
    print("ALL PASS" if not fails else f"{fails} FAILURES")
    sys.exit(1 if fails else 0)

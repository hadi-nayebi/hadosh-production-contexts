"""INV-U2-RECHECK-5 (gate holes only after REV-INV-U2-RECHECK-4 shortcut):
every timed source contributes BOTH interior events and non-constant
segments/spans -- camera dolly segments (value/handle constancy; aim is a
function of the dolly value, so its change is covered by the driving dolly
span), procedural reveal segments (LINEAR keys), and desk-words glint
keys+segments when declared (check_expect.desk_words_plan is the builder
oracle: 'omit' builds nothing, a malformed declaration fails by name).
Hide visibility is a step function: constant between run boundaries, so
boundaries are its events and it has no non-constant segment. Known-bads
per timed source x {interior key, bracketing segment} in the self-test,
plus constant-segment/hide-run positive controls. Presence, typed
evidence, census and globals unchanged from round 4.

INV-U2-RECHECK-4 (re-scoped after three shortcuts; round 3 text follows):
derive the picture-changing sources mechanically from the spec files
kit/build_unit.py consumes (AST spec(d, name) literals, the preflight
method, plus the computed *-hide-render layer via spec_eval.hide_layer_name):
every consumed file is classified as a timed source (anim channels, hide
boundaries, look keys, camera dolly/aim, fade spans, dictionary control
keys, procedural reveal keys) or declared static/non-picture with a reason;
an unclassified consumed file or unknown spec-dir file fails by name.
Timing holds check interior events AND non-constant segments/spans from
every timed source. Presence for every item and every layout object, with
the 3 always-hidden turning leaves as the declared exception list.
Channel evidence is typed by owner_kind (OBJECT channels evidence object
rows, MATERIAL look params evidence material rows; malformed shapes fail
by name, never crash). GEN dump re-confirmation flagged (fade-defect
rebuild owed), audio I25 flagged.

INV-U2-RECHECK-3: re-list Unit 2 against the GENERATED file
(unit2-build/Picture-02-GEN.blend), redo of INV-U2-RECHECK-2 gate holes
only after REV-INV-U2-RECHECK-2 judged round 2 a shortcut (second on this
base): identity+channel+time still mapped 131/131 while generic rows'
named objects had hide runs=[] (never visible), a named object / item
descendant group-swapped consistently in layout+assets+hide passed, U2-68
mapped via its parent's entrance key after both named objects' channels
were deleted, an exit kept only scale[0], and a hide-run ending mid-hold
passed the timing row. Round 3 adds: presence (visible in the row window,
ancestor carriers included), expected group per named object and item
descendant, ancestor channel evidence only for printed surfaces riding
their card, exit shrink pair on all three scale indices, timing holds
checking hide-run boundaries (and look keys) strictly inside.

Right way (worker_review Lessons, REV-INV-U2-RECHECK): per row, identity +
channel + time -- named objects exist with the expected group, the relevant
channel path exists with keys overlapping the row frames (material rows name
their look owner, exit rows prove scale/hide, items name member objects,
timing rows verify hold frames); census identity set equality both ways
with declared rig/static-linked exceptions (not count); libraries by
filepath; hide partition by identity; G-SCALEHIDE candidates include
static-scale sources (singular-value bound, below); every known-bad runs
the real checks on mutated inputs.

Plain Python, NO Blender session (none admitted for this job; the evaluated
GEN dump is still owed at the next admitted session -- compare/gate/bench --
and this re-list says so instead of faking it: spec + census + log is a
provisional re-list until the evaluated GEN dump re-confirms it).

Evidence anchors: (1) the declarative spec kit/build_unit.py consumes
(unit2-build/spec/*.json); (2) plain-Python SDNA censuses of
Picture-02-GEN.blend and its three linked libraries (kit/blend_census.py);
(3) the GEN build log (BUILD SAVED 2026-12-25 10:35 EST: camera +
composition + hide_render verify PASS).
Outputs RECHECK-GEN.json + RECHECK-GEN.md beside this file.
Method sources: Blender 4.3 manual, Linked Libraries / Library Overrides /
Drivers / Object Visibility (hide_render); Unit 1 recheck_gen precedent
(INV-U1-RECHECK); worker_review Lessons REV-INV-U2 (identity trace),
REV-INV-U2-2 (identity + channel + time bound), U1-RECHECK-SCALEHIDE
(per-frame rule), REV-INV-U2-RECHECK (this redo).
"""
import ast
import collections
import copy
import hashlib
import json
import math
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import blend_census  # noqa: E402
import check_expect  # noqa: E402
import spec_eval  # noqa: E402

SPEC = os.path.join(ROOT, "unit2-build", "spec")
GEN = os.path.join(ROOT, "unit2-build", "Picture-02-GEN.blend")
LOG = os.path.join(ROOT, "unit2-build", "proof", "u2-gen-build.log")
FRAMES = 2748
G02 = "u2_props:02.01   /   The assignments"
G03 = "u2_props:02.02   /   Twice belongs to the numbers"
G04 = "u2_props:02.03   /   Size and era"
PRINTED = "u2_props:Printed surfaces"
# Objects in GEN census that are not layout objects: builder rig helpers.
RIG_NEW = ["Camera rig | aim", "Camera rig | aim rail",
           "Camera rig | camera rail", "Camera rig | controller",
           "DICT | controls"]
# Workshop-set objects not in layout: the sign/tray collection-instance
# subtree, linked whole, never overridden (sets.json).
SET_INSTANCE_ONLY = ["B007 | LANGUAGE MODELS", "B007 | On the back bench",
                     "Models | base", "Models | base.001", "Models | body",
                     "Models | brass pin", "Models | brass pin.001",
                     "Models | fine keyline", "Models | inset",
                     "Models | panel", "Set rest | Back bench sign",
                     "Set rest | Ceramic tray",
                     # the linked wide camera: never the render camera,
                     # Unit 2 adds its own camera rig (sets.json)
                     "Camera | Wide \u2192 Tray"]
EXPECTED_LIBRARIES = {"dictionary.blend": "//../kit/assets/dictionary.blend",
                      "u2_props.blend": "//assets/u2_props.blend",
                      "workshop_set.blend": "//../kit/workshop_set.blend"}


def J(p):
    return json.load(open(p))


def load():
    inv = J(os.path.join(ROOT, "unit2-inventory", "INVENTORY-DRAFT.json"))
    conf = J(os.path.join(ROOT, "unit2-inventory", "INV-U2-CONFIRM.json"))
    S = {f[:-5]: J(os.path.join(SPEC, f)) for f in os.listdir(SPEC)
         if f.endswith(".json")}
    census = blend_census.census(GEN)
    libs = {"workshop": blend_census.census(
                os.path.join(ROOT, "kit", "workshop_set.blend")),
            "dictionary": blend_census.census(
                os.path.join(ROOT, "kit", "assets", "dictionary.blend")),
            "u2_props": blend_census.census(
                os.path.join(ROOT, "unit2-build", "assets", "u2_props.blend"))}
    return inv, conf, S, census, libs, open(LOG).read()


def make_ctx(S, census, libs, log):
    lay = S["layout"]["objects"]
    chans, static = collections.defaultdict(list), collections.defaultdict(list)
    for c in S["anim"]["channels"]:
        chans[c["owner"]].append(c)
    for s in S["anim"]["static"]:
        static[s["owner"]].append(s)
    children = collections.defaultdict(list)
    for n, o in lay.items():
        if o["parent"]:
            children[o["parent"]].append(n)
    return dict(S=S, census=census, libs=libs, log=log, lay=lay, chans=chans,
                static=static, children=children,
                diffs={d["id"]: d for d in S["intended-differences"]["differences"]},
                look=collections.defaultdict(list))


def finish_ctx(ctx):
    for p in ctx["S"]["look"]["params"]:
        ctx["look"][p["owner"]].append(p)
    return ctx


def desc(ctx, n):
    out, stack = [], [n]
    while stack:
        x = stack.pop()
        out.append(x)
        stack += ctx["children"].get(x, [])
    return out


def chain(ctx, n):
    out, seen = [], set()
    while n:
        if n in seen:
            raise ValueError("layout parent cycle at %r" % n)
        if n not in ctx["lay"]:
            raise ValueError("dangling layout parent %r (chain of %s)"
                             % (n, out[-1] if out else n))
        seen.add(n)
        out.append(n)
        n = ctx["lay"][n]["parent"]
    return out


def visible_intervals(ctx, n):
    """Hide-partition visible runs for one object; [] if always-hidden or
    in no partition set (fail closed, never assumed visible)."""
    hide = ctx["S"]["u2-hide-render"]
    if n in hide["always_hidden"]:
        return []
    if n in hide["always_visible"]:
        return [[1, FRAMES]]
    return [list(r) for r in hide["objects"].get(n, {}).get("runs", [])]


def visible_in(ctx, n, lo, hi):
    """Visible frames of n inside [lo, hi]: intersection of its own runs
    with every ancestor carrier's runs (a hidden ancestor hides it)."""
    cur = [[lo, hi]]
    for a in chain(ctx, n):
        cur = [[max(x, u), min(y, v)] for x, y in cur
               for u, v in visible_intervals(ctx, a) if max(x, u) <= min(y, v)]
        if not cur:
            break
    return cur


def presence_problems(ctx, n, lo, hi):
    if visible_in(ctx, n, lo, hi):
        return []
    return ["%s not visible in f%d-%d (own runs %s, ancestor carriers %s)"
            % (n, lo, hi, visible_intervals(ctx, n),
               {a: visible_intervals(ctx, a) for a in chain(ctx, n)[1:]})]


# Expected group for a named object not under any ITEM_ROOTS root.
EXPECTED_GROUP_EXTRA = {"B010 | Match the lookup": G02}
# Declared assets-group sizes: a consistent layout+assets+hide group swap
# changes these counts even when every identity set still matches.
EXPECTED_GROUP_SIZES = {G02: 54, G03: 31, G04: 164, PRINTED: 297,
                        "u2_props:05  •  Terminal & keyboard": 2,
                        "u2_props:06  •  B007   /   The idea": 1,
                        "u2_props:07  •  B001–03   /   The task": 2}


def expected_groups(ctx, n):
    """Groups n may sit in, from the declared item roots containing it
    (its root's animated group, or Printed surfaces riding that root);
    None when no root/declared expectation covers it (fail closed)."""
    allowed = set()
    for roots in ITEM_ROOTS.values():
        for root, grp in roots:
            if n in desc(ctx, root):
                allowed |= {grp, PRINTED}
    if n in EXPECTED_GROUP_EXTRA:
        allowed.add(EXPECTED_GROUP_EXTRA[n])
    return allowed or None


def group_problems(ctx, n):
    allowed = expected_groups(ctx, n)
    if allowed is None:
        return ["%s has no declared expected group (not under an item root)"
                % n]
    if ctx["lay"][n]["group"] not in allowed:
        return ["%s group %r != expected %s"
                % (n, ctx["lay"][n]["group"], sorted(allowed))]
    return []


def key_frames(c):
    return [k["co"][0] for k in c["keys"]]


def chan_key_in(ctx, owner, paths, lo, hi):
    """Evidence strings for channels of owner (path in paths, or any) with a
    key frame inside [lo, hi]."""
    ev = []
    for c in ctx["chans"].get(owner, []):
        if c.get("owner_kind") != "OBJECT":
            continue  # typed evidence: a MATERIAL/other channel is not
            # object motion (REV-INV-U2-RECHECK-3); source_problems names it
        if paths and c["path"] not in paths:
            continue
        ks = [f for f in key_frames(c) if lo <= f <= hi]
        if ks:
            ev.append("%s %s[%d] keys %s" % (owner, c["path"], c["index"],
                                             [int(f) for f in ks[:6]]))
    return ev


def named_in_driver(ctx, drv):
    """Exact layout object names occurring in the driver text, longest
    first, non-overlapping spans (identity, not substring-of-a-name)."""
    cand = []
    for n in ctx["lay"]:
        i = drv.find(n)
        if i >= 0:
            cand.append((i, i + len(n), n))
    cand.sort(key=lambda t: -(t[1] - t[0]))
    kept, spans = [], []
    for i, j, n in cand:
        if any(i < jj and ii < j for ii, jj in spans):
            continue
        kept.append(n)
        spans.append((i, j))
    return kept



# ------------------------------------------------- picture-changing sources
# Declared hidden exceptions: the dictionary turning leaves are driven
# inside the rigged asset and render-hidden in Unit 2 (closed book).
HIDDEN_EXCEPTIONS = ["B002 | turning leaf 1", "B002 | turning leaf 2",
                     "B002 | turning leaf 3"]
# Every spec file build_unit.py consumes, classified. Timed sources feed
# picture_change_events(); static ones cannot change the picture over time
# for the stated reason. A consumed file missing here fails by name.
SOURCE_CLASS = {
    "anim": "timed: OBJECT channel keys/segments (rigs must be empty or "
            "declared; static values are not timed)",
    "u2-hide-render": "timed: hide_render run boundaries",
    "look": "timed: MATERIAL look param keys/segments",
    "camera": "timed: dolly keys + non-constant dolly segments (aim is a "
              "function of the dolly value, covered by the driving dolly "
              "span; aim remap keys mapped through the dolly curve for "
              "events); rails/data static geometry",
    "fades": "timed: fade group spans first..last",
    "dictionary_rig": "timed: DICT control_keys + segments (rig channels "
                      "live in the library asset, driven by the controls)",
    "assets": "timed via procedural reveal_keys + segments (empty in "
              "Unit 2) and desk-words glint keys + segments when declared "
              "('omit' in Unit 2; desk-word root motion is anim channels "
              "on the root, L3/L4 movers); groups/library static",
    "layout": "static: rest placement/parenting (motion is anim/hide)",
    "sets": "static: linked set + rigged dictionary membership; rigid "
            "movers empty in Unit 2 (non-empty fails by name here)",
    "render": "static: render settings/markers (no picture timing)",
    "sound": "non-picture: audio strips (0 in GEN, I25 flag)",
    "INDEX": "static: spec index/counts",
}
# Spec-dir files the builder does not consume, declared with reason.
UNCONSUMED_DECLARED = {
    "intended-differences": "compare/recheck declaration, not builder input",
    "compare-intended-fac": "compare evidence, not builder input",
    "fades18": "fade classification evidence; builder consumes fades.json",
}


def consumed_spec_names():
    """Mechanical: spec(d, 'name') literals in kit/build_unit.py (AST, the
    preflight method) + the computed *-hide-render layer name."""
    src = open(os.path.join(ROOT, "kit", "build_unit.py")).read()
    names, probs = set(), []
    for fn in ast.parse(src).body:
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for n in ast.walk(fn):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) \
                    and n.func.id == "spec":
                if len(n.args) == 2 and isinstance(n.args[1], ast.Constant) \
                        and isinstance(n.args[1].value, str):
                    names.add(n.args[1].value)
                elif fn.name != "hide_plan":
                    probs.append("%s: spec() with a computed name, source "
                                 "unknown" % fn.name)
    hide = spec_eval.hide_layer_name(SPEC)
    if hide:
        names.add(hide)
    return names, probs


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) \
        and math.isfinite(x)


def _key_shape_problems(label, keys):
    if not isinstance(keys, list) or not keys:
        return ["%s: keys not a non-empty list" % label]
    p = []
    for k in keys:
        co = k.get("co") if isinstance(k, dict) else None
        if not (isinstance(co, list) and len(co) == 2
                and _num(co[0]) and _num(co[1])):
            p.append("%s: malformed key %r" % (label, k))
            break
        for h in ("hl", "hr"):
            hv = k.get(h)
            if hv is not None and not (isinstance(hv, list)
                                       and len(hv) == 2
                                       and _num(hv[0]) and _num(hv[1])):
                p.append("%s: malformed %s handle %r" % (label, h, k))
                break
    return p


def _row_key_problems(label, keys):
    """List-row keys [frame, value, ipo, hlx, hly, hrx, hry] as the builder
    consumes them (build_unit.lkeys: ipo 0 CONSTANT / 1 LINEAR / 2 BEZIER;
    dictionary control_keys and desk-words glint keys)."""
    if not isinstance(keys, list) or not keys:
        return ["%s: keys not a non-empty list" % label]
    p = []
    for k in keys:
        if not (isinstance(k, list) and len(k) >= 7
                and all(_num(k[i]) for i in (0, 1, 3, 4, 5, 6))
                and isinstance(k[2], int) and not isinstance(k[2], bool)
                and k[2] in (0, 1, 2)):
            p.append("%s: malformed row key %r" % (label, k))
            break
    return p


def _row_segment_const(a, b):
    # CONSTANT interpolation holds a's value until b: no change between.
    return a[2] == 0 or max(abs(a[1] - b[1]), abs(a[6] - a[1]),
                            abs(b[4] - b[1])) <= 1e-6


def _desk_words(S):
    """(plan, problems): check_expect.desk_words_plan is the oracle for
    what L3 builds -- None for decision 'omit', the declaration when
    declared, AssertionError on a malformed declaration."""
    try:
        return check_expect.desk_words_plan(S["assets"]), []
    except Exception as ex:
        return None, ["assets desk_words declaration malformed: %s"
                      % (ex.args[0] if getattr(ex, "args", None) else ex,)]


def _procedural_strokes(entry):
    return J(os.path.join(ROOT, entry["spec"]))["strokes"]


def source_problems(ctx, consumed=None, spec_files=None):
    """Classification completeness + typed/shape validation of every timed
    source. Empty list = every picture-changing source is enumerated."""
    S = ctx["S"]
    p = []
    if consumed is None:
        consumed, probs = consumed_spec_names()
        p += probs
    for name in sorted(consumed):
        if name not in SOURCE_CLASS:
            p.append("consumed spec file %r unclassified as a picture-"
                     "changing source" % name)
        if name not in S:
            p.append("consumed spec file %r missing from spec dir" % name)
    for name in sorted(SOURCE_CLASS):
        if name not in consumed:
            p.append("classified source %r no longer consumed by builder"
                     % name)
    if spec_files is None:
        spec_files = {f[:-5] for f in os.listdir(SPEC)
                      if f.endswith(".json")}
    for name in sorted(spec_files):
        if name not in consumed and name not in UNCONSUMED_DECLARED:
            p.append("spec-dir file %r neither consumed nor declared "
                     "unconsumed" % name)
    # layout parents resolve, acyclic
    for n, o in ctx["lay"].items():
        if o.get("parent") and o["parent"] not in ctx["lay"]:
            p.append("layout object %r dangling parent %r"
                     % (n, o["parent"]))
    # anim: typed channels/static, rigs declared empty
    for c in S["anim"]["channels"]:
        if c.get("owner_kind") != "OBJECT":
            p.append("anim channel owner_kind %r != OBJECT (%s %s)"
                     % (c.get("owner_kind"), c.get("owner"), c.get("path")))
        p += _key_shape_problems("anim %s %s" % (c.get("owner"),
                                                 c.get("path")), c.get("keys"))
    for s_ in S["anim"]["static"]:
        if s_.get("owner_kind") not in ("OBJECT", "MATERIAL"):
            p.append("anim static owner_kind %r undeclared (%s)"
                     % (s_.get("owner_kind"), s_.get("owner")))
    if S["anim"].get("rigs"):
        p.append("anim rigs non-empty %r: timed source unenumerated"
                 % (S["anim"]["rigs"],))
    for q in S["look"]["params"]:
        if q.get("owner_kind") != "MATERIAL":
            p.append("look param owner_kind %r != MATERIAL (%s)"
                     % (q.get("owner_kind"), q.get("owner")))
        p += _key_shape_problems("look %s" % q.get("owner"), q.get("keys"))
    rig = S["camera"]["rig"]
    p += _key_shape_problems("camera dolly", rig.get("dolly_keys"))
    p += _key_shape_problems("camera aim_remap", rig.get("aim_remap_keys"))
    dolly = [k["co"] for k in rig.get("dolly_keys", [])
             if isinstance(k, dict) and isinstance(k.get("co"), list)]
    if any(b[1] < a[1] for a, b in zip(dolly, dolly[1:])):
        p.append("camera dolly values non-monotonic: aim remap unmappable")
    for g in S["fades"]["groups"]:
        if not (_num(g.get("first")) and _num(g.get("last"))
                and g["first"] <= g["last"]):
            p.append("fade group %r malformed span %r-%r"
                     % (g.get("id"), g.get("first"), g.get("last")))
    dr = S["dictionary_rig"]
    for prop, r in dr["rig"].items():
        p += _row_key_problems("dictionary control %s" % prop,
                               r.get("control_keys"))
        for c in r.get("channels", []):
            ow = c.get("owner")
            if not (isinstance(ow, list) and len(ow) == 2
                    and ow[0] in ("OBJECT", "SHAPEKEY")):
                p.append("dictionary rig channel owner %r untyped" % (ow,))
    for act, ow in dr.get("owners", {}).items():
        if not (isinstance(ow, list) and len(ow) == 2
                and ow[0] in ("OBJECT", "SHAPEKEY")):
            p.append("dictionary owners %r -> %r untyped" % (act, ow))
    if S["sets"]["groups"].get("rigid_movers"):
        p.append("sets rigid_movers non-empty: timed source unenumerated")
    for e in S["assets"].get("procedural", []):
        try:
            for st in _procedural_strokes(e):
                if not (isinstance(st, dict)
                        and isinstance(st.get("name"), str) and st["name"]):
                    raise ValueError("stroke %r has no name" % (st,))
                rks = st.get("reveal_keys")
                if not (isinstance(rks, list) and rks):
                    raise ValueError("stroke %r reveal_keys not a "
                                     "non-empty list" % st["name"])
                for rk in rks:
                    if not (isinstance(rk, list) and len(rk) >= 2
                            and _num(rk[0]) and _num(rk[1])):
                        raise ValueError("reveal key %r" % (rk,))
        except Exception as ex:
            p.append("assets procedural entry %r unreadable reveal spec: %s"
                     % (e, ex))
    plan, probs = _desk_words(S)
    p += probs
    if plan is not None:
        p += _row_key_problems("desk-words glint %s"
                               % plan["glint"].get("instancer"),
                               plan["glint"].get("keys"))
    return p


def _segments(keys):
    ks = sorted(keys, key=lambda k: k["co"][0])
    return list(zip(ks, ks[1:]))


def _const_segment(a, b):
    return max(abs(a["co"][1] - b["co"][1]),
               abs(a.get("hr", a["co"])[1] - a["co"][1]),
               abs(b.get("hl", b["co"])[1] - b["co"][1])) <= 1e-6


def picture_changes(ctx):
    """(events, spans): events (source, owner, frame, kind); spans
    (source, owner, first, last, why) where the picture provably changes
    across an interval (non-constant segment, fade span)."""
    S = ctx["S"]
    ev, spans = [], []
    for c in S["anim"]["channels"]:
        if c.get("owner_kind") != "OBJECT":
            continue
        for k in c["keys"]:
            ev.append(("anim", c["owner"], float(k["co"][0]), c["path"]))
        for a, b in _segments(c["keys"]):
            if not _const_segment(a, b):
                spans.append(("anim", c["owner"], float(a["co"][0]),
                              float(b["co"][0]), c["path"]))
    # hide visibility is a step function, constant between run boundaries:
    # boundaries are the events, there is no non-constant hide segment
    for n, v in S["u2-hide-render"]["objects"].items():
        for a, e in v["runs"]:
            ev.append(("hide", n, float(a), "start"))
            ev.append(("hide", n, float(e), "end"))
    for q in S["look"]["params"]:
        if q.get("owner_kind") != "MATERIAL":
            continue
        for k in q["keys"]:
            ev.append(("look", q["owner"], float(k["co"][0]), q["path"]))
        for a, b in _segments(q["keys"]):
            if not _const_segment(a, b):
                spans.append(("look", q["owner"], float(a["co"][0]),
                              float(b["co"][0]), q["path"]))
    rig = S["camera"]["rig"]
    dolly = sorted((float(k["co"][0]), float(k["co"][1]))
                   for k in rig["dolly_keys"])
    for f, _v in dolly:
        ev.append(("camera", "dolly", f, "dolly_key"))
    # dolly segments: CONSTANT extrapolation (kit/rigs), so change lives
    # between keys; aim is a function of the dolly value, so a non-constant
    # dolly segment is exactly when the aim can move too
    for a, b in _segments(rig["dolly_keys"]):
        if not _const_segment(a, b):
            spans.append(("camera", "dolly", float(a["co"][0]),
                          float(b["co"][0]), "dolly segment"))
    for k in rig["aim_remap_keys"]:
        x = float(k["co"][0])
        frame = None
        for (f0, v0), (f1, v1) in zip(dolly, dolly[1:]):
            if v0 <= x <= v1:
                frame = f0 if v1 == v0 else f0 + (f1 - f0) * (x - v0) / (v1 - v0)
                break
        if frame is None and dolly and x <= dolly[0][1]:
            frame = dolly[0][0]
        if frame is None and dolly and x >= dolly[-1][1]:
            frame = dolly[-1][0]
        ev.append(("camera", "aim_remap", float(frame), "aim_key x=%g" % x))
    for g in S["fades"]["groups"]:
        ev.append(("fades", g["control"], float(g["first"]), "fade_start"))
        ev.append(("fades", g["control"], float(g["last"]), "fade_end"))
        spans.append(("fades", g["control"], float(g["first"]),
                      float(g["last"]), "fade %s" % g.get("id")))
    for prop, r in S["dictionary_rig"]["rig"].items():
        cks = sorted((k for k in r["control_keys"]
                      if not _row_key_problems(prop, [k])),
                     key=lambda k: k[0])
        for k in cks:
            ev.append(("dictionary", prop, float(k[0]), "control_key"))
        for a, b in zip(cks, cks[1:]):
            if not _row_segment_const(a, b):
                spans.append(("dictionary", prop, float(a[0]),
                              float(b[0]), "control segment"))
    for e in S["assets"].get("procedural", []):
        try:
            strokes = _procedural_strokes(e)
        except Exception:
            continue  # source_problems names the unreadable entry
        for st in strokes:
            rks = sorted((rk for rk in st.get("reveal_keys", [])
                          if isinstance(rk, list) and len(rk) >= 2
                          and _num(rk[0]) and _num(rk[1])),
                         key=lambda rk: rk[0])
            for rk in rks:
                ev.append(("procedural", st["name"], float(rk[0]),
                           "reveal_key"))
            # ink_dash writes LINEAR reveal keys, handles at the keys
            for a, b in zip(rks, rks[1:]):
                if abs(a[1] - b[1]) > 1e-6:
                    spans.append(("procedural", st["name"], float(a[0]),
                                  float(b[0]), "reveal segment"))
    plan, _probs = _desk_words(S)
    if plan is not None:
        g = plan["glint"]
        gks = sorted((k for k in g["keys"]
                      if not _row_key_problems("glint", [k])),
                     key=lambda k: k[0])
        for k in gks:
            ev.append(("desk-words", g["instancer"], float(k[0]),
                       "glint_key"))
        for a, b in zip(gks, gks[1:]):
            if not _row_segment_const(a, b):
                spans.append(("desk-words", g["instancer"], float(a[0]),
                              float(b[0]), "glint segment"))
    return ev, spans


# ---------------------------------------------------------------- items (26)
# Member roots per prop/label item: (root, expected group). Descendants are
# the item's members; every descendant must sit in a u2_props group and the
# root must be a local (override) object in the GEN census.
ITEM_ROOTS = {
    "I06": [("B009 | Number row", G02)],
    "I07": [("Assignment | canoe", G02), ("Assignment | yacht", G02),
            ("Assignment | galleon", G02)],
    "I08": [("B010 | Carry the four", G02), ("B011 | Fit the eye", G02),
            ("Name tag | brass eye", G02), ("Name tag | linen loop", G02)],
    "I09": [("B013 | Folding rule", G03)],
    "I10": [("B013 | Interchangeable cards", G03)],
    "I11": [("B015 | Composing tip", G03)],
    "I12": [("B015 | 4 to 8", G03)],
    "I13": [("B016 | Walnut cover", G04)],
    "I14": [("B016 | Qualitative size", G04), ("B016 | Stop 1", G04),
            ("B016 | Stop 2", G04), ("B016 | Stop 3", G04),
            ("Rank | canoe", G04), ("Rank | yacht", G04),
            ("Rank | galleon", G04)],
    "I15": [("B016 | Right means larger", G04)],
    "I16": [("B017 | Era ticket", G04), ("B020 | Era bookmark", G04)],
    "I17": [("B017 | Follow the groove", G04), ("B017 | Direction left", G04),
            ("B017 | Direction right", G04), ("B018 | Carriage jaw", G04),
            ("B018 | Witness 1", G04), ("B018 | Witness 2", G04)],
    "I18": [("B019 | Recall the tag", G04)],
    "I19": [("B019 | Order register", G04)],
    "I20": [("B020 | Other words", G04), ("B020 | Keep size", G04)],
    "I21": [("B021 | first coordinate", G04)],
}


def item_problems(it, ctx):
    S, lay, census = ctx["S"], ctx["lay"], ctx["census"]
    iid, p = it["id"], []
    if iid in ITEM_ROOTS:
        members = []
        for root, grp in ITEM_ROOTS[iid]:
            if root not in lay:
                p.append("member root %r not in layout" % root)
                continue
            if lay[root]["group"] != grp:
                p.append("%r group %r != expected %r"
                         % (root, lay[root]["group"], grp))
            if root not in census["objects"]:
                p.append("member root %r not in GEN census" % root)
            for n in desc(ctx, root):
                members.append(n)
                # expected group per descendant: the root's animated group,
                # or Printed surfaces (a leaf riding a parent in the root
                # group); a consistent layout+assets+hide swap to another
                # animated group fails here, not only at the root
                if lay[n]["group"] not in (grp, PRINTED):
                    p.append("descendant %r group %r != expected %r or %r"
                             % (n, lay[n]["group"], grp, PRINTED))
                elif lay[n]["group"] == PRINTED:
                    par = lay[n]["parent"]
                    if ctx["children"].get(n):
                        p.append("printed descendant %r has children" % n)
                    if not par or lay[par]["group"] != grp:
                        p.append("printed descendant %r parent %r not in "
                                 "expected group %r" % (n, par, grp))
                else:
                    par = lay[n]["parent"]
                    if par and lay[par]["group"] != grp:
                        p.append("descendant %r parent %r group %r != %r"
                                 % (n, par, lay[par]["group"], grp))
                # presence: every member is visible somewhere (own runs
                # intersected with ancestor carriers)
                p += presence_problems(ctx, n, 1, FRAMES)
        bad = [n for n in members if not lay[n]["group"].startswith("u2_props:")]
        if bad:
            p.append("members outside u2_props groups: %s" % bad[:5])
        how = ("u2_props library, override hierarchy under animated root "
               "'U2 | props'; members %d under %s"
               % (len(members), ", ".join(r for r, _ in ITEM_ROOTS[iid])))
        return how, p
    if iid == "I01":
        static = {n for n, o in lay.items() if o["group"] == "static_set"}
        ws = set(ctx["libs"]["workshop"]["objects"])
        if static != ws - set(SET_INSTANCE_ONLY):
            p.append("static_set identity != workshop census minus declared "
                     "sign/tray instances: only-layout %s only-workshop %s"
                     % (sorted(static - ws)[:5],
                        sorted(ws - static - set(SET_INSTANCE_ONLY))[:5]))
        for n in sorted(static):
            p += presence_problems(ctx, n, 1, FRAMES)
        if S["sets"]["library"]["collection"] != "Workshop set":
            p.append("sets library collection != 'Workshop set'")
        how = ("linked workshop set whole, no override; %d static_set "
               "objects identical to workshop_set census minus the declared "
               "sign/tray instance subtree and linked wide camera" % len(static))
    elif iid == "I02":
        ws = ctx["libs"]["workshop"]["objects"]
        for n in ("B007 | LANGUAGE MODELS", "Set rest | Back bench sign"):
            if n not in ws:
                p.append("sign object %r not in workshop_set census" % n)
        if any("LANGUAGE" in n for n in ctx["chans"]):
            p.append("sign has animation channels (must never move/hide)")
        if any("LANGUAGE" in n for n in S["u2-hide-render"]["objects"]):
            p.append("sign is a hide carrier (must never be hidden)")
        how = ("sign inside linked set ('B007 | LANGUAGE MODELS' + 'Set rest "
               "| Back bench sign' instance in workshop_set census), rest "
               "pose, no channels, no hide carrier")
    elif iid == "I03":
        members = S["sets"]["groups"]["rigged_assets"]["dictionary"]["members"]
        rigged = {n for n, o in lay.items()
                  if o["group"] == "rigged_assets:dictionary"}
        if set(members) != rigged:
            p.append("dictionary members identity != rigged layout group")
        dc = set(ctx["libs"]["dictionary"]["objects"])
        if dc != rigged | {"DICT | controls"}:
            p.append("dictionary census != members + DICT | controls: %s"
                     % sorted(dc ^ (rigged | {"DICT | controls"}))[:5])
        if "DICT | controls" not in census["objects"]:
            p.append("DICT | controls not in GEN census")
        for n in sorted(rigged):
            if n in HIDDEN_EXCEPTIONS:
                if n not in S["u2-hide-render"]["always_hidden"]:
                    p.append("declared hidden exception %r not always-"
                             "hidden" % n)
            else:
                p += presence_problems(ctx, n, 1, FRAMES)
        if set(S["u2-hide-render"]["always_hidden"]) != set(HIDDEN_EXCEPTIONS):
            p.append("always_hidden %s != declared exceptions %s"
                     % (sorted(S["u2-hide-render"]["always_hidden"]),
                        HIDDEN_EXCEPTIONS))
        if S["dictionary_rig"]["control_object"] != "DICT | controls":
            p.append("dictionary_rig control_object != DICT | controls")
        how = ("linked rigged dictionary, %d members identical in layout, "
               "sets.json and dictionary census; shot keys DICT | controls "
               "only" % len(members))
    elif iid == "I04":
        d = ctx["diffs"].get("U2-DELETE-LEFTOVER", {})
        if d.get("status") != "applied" or d.get("objects") != 77:
            p.append("U2-DELETE-LEFTOVER not applied/77: %s" % d)
        if S["INDEX"]["counts"]["groups"].get("deleted:unit1-leftover") != 77:
            p.append("INDEX deleted:unit1-leftover != 77")
        for pat in ("B004", "B006"):
            hit = [n for n in list(lay) + census["objects"] if pat in n]
            if hit:
                p.append("leftover %s still present: %s" % (pat, hit[:3]))
        crt = ctx["diffs"].get("U2-CRT-TEXT", {}).get("objects", [])
        if crt != ["B001 | LLM", "B007 | Google"]:
            p.append("U2-CRT-TEXT objects != [B001 | LLM, B007 | Google]")
        for n in crt:
            if n not in lay or not lay[n]["group"].startswith("u2_props:"):
                p.append("kept CRT text %r not a static u2_props member" % n)
            if n not in ctx["libs"]["u2_props"]["objects"]:
                p.append("kept CRT text %r not in u2_props census" % n)
            if n in lay:
                p += presence_problems(ctx, n, 1, FRAMES)
        how = ("77 Unit 1 leftovers deleted (U2-DELETE-LEFTOVER applied, "
               "B004/B006 absent from layout and census); visible CRT text "
               "B001 | LLM + B007 | Google kept as static u2_props "
               "(U2-CRT-TEXT)")
    elif iid == "I05":
        for n in ("B008 | Tray • drop", "B008 | Tray • fluted stoneware"):
            if n not in lay or lay[n]["group"] != "static_set":
                p.append("tray object %r not static_set in layout" % n)
            if n not in S["u2-hide-render"]["always_visible"]:
                p.append("tray object %r not always-visible" % n)
            if n in lay:
                p += presence_problems(ctx, n, 1, FRAMES)
        if "Set rest | Ceramic tray" not in ctx["libs"]["workshop"]["objects"]:
            p.append("'Set rest | Ceramic tray' not in workshop census")
        how = ("tray inside linked set rest pose (B008 tray objects "
               "static_set, always-visible; 'Set rest | Ceramic tray' "
               "instance in workshop census)")
    elif iid == "I22":
        cam = S["camera"]["object"]
        if cam not in lay or lay[cam]["group"] != "unit_camera":
            p.append("camera %r not unit_camera in layout" % cam)
        for n in ("Camera rig | controller", "Camera rig | aim",
                  "Camera rig | camera rail", "Camera rig | aim rail", cam):
            if n not in census["objects"]:
                p.append("camera rig object %r not in GEN census" % n)
        if cam in lay:
            p += presence_problems(ctx, cam, 1, FRAMES)
        dk = [k["co"][0] for k in S["camera"]["rig"]["dolly_keys"]]
        if not dk or min(dk) > 1 or max(dk) < 59:
            p.append("dolly keys do not span f1-59: %s" % dk[:5])
        if "BUILD VERIFY camera rig" not in ctx["log"]:
            p.append("camera verify PASS not in build log")
        how = ("camera dolly rig (controller/aim/rails in GEN census, dolly "
               "keys f%d-%d, camera verify PASS in build log)"
               % (min(dk), max(dk)))
    elif iid == "I23":
        n = "Window wash"
        if n not in lay or lay[n]["group"] != "static_set" \
                or lay[n]["type"] != "LIGHT":
            p.append("Window wash not a static_set LIGHT in layout")
        if n not in S["u2-hide-render"]["always_visible"]:
            p.append("Window wash not always-visible")
        if n in lay:
            p += presence_problems(ctx, n, 1, FRAMES)
        if S["render"]["world"]["color"] != [0.0, 0.0, 0.0]:
            p.append("world colour != Atelier plain black")
        how = ("Window wash LIGHT in linked set (static_set, "
               "always-visible) + render.json world Atelier plain black")
    elif iid == "I24":
        r = S["render"]
        for k, v in (("compositor", False), ("view_layers", ["ViewLayer"]),
                     ("frame_start", 1), ("frame_end", FRAMES), ("fps", 30),
                     ("resolution", [1280, 720])):
            if r.get(k) != v:
                p.append("render %s %r != %r" % (k, r.get(k), v))
        if r["camera"] not in census["objects"]:
            p.append("render camera %r not in GEN census" % r["camera"])
        how = ("one view layer, Cycles kit/render_preset, compositor off, "
               "f1-%d 30 fps 1280x720 (render.json, camera in census)"
               % FRAMES)
    elif iid == "I25":
        if S["sound"]["strips"]:
            p.append("sound strips present in GEN spec (expected 0, separate "
                     "audio job)")
        mix = S["sound"]["mix"]
        files = [mix["score"]] + [t[0] for t in mix["takes"]]
        missing = [f for f in files if not os.path.exists(f)]
        if missing:
            p.append("audio source files missing: %s" % missing)
        if len(mix["takes"]) != 13:
            p.append("audio takes %d != 13" % len(mix["takes"]))
        how = ("FLAG: audio not in GEN (0 strips, L7 sound ok 0 strips); "
               "13 takes + score exist on disk, sample-identical mix owed "
               "at assembly (separate audio job)")
    elif iid == "I26":
        p += clear_problems(ctx)
        how = ("deleted: no Clear objects in layout or GEN census, one view "
               "layer, no compositor (U2-DELETE-CLEAR applied, 297)")
    else:
        p.append("no identity check defined for item %s" % iid)
        how = "UNCHECKED"
    return how, p


def clear_problems(ctx):
    S, lay, census = ctx["S"], ctx["lay"], ctx["census"]
    p = []
    hit = [n for n in list(lay) + census["objects"] if "Clear" in n]
    if hit:
        p.append("Clear objects present: %s" % hit[:5])
    d = ctx["diffs"].get("U2-DELETE-CLEAR", {})
    if d.get("status") != "applied" or d.get("objects") != 297:
        p.append("U2-DELETE-CLEAR not applied/297: %s" % d)
    if S["INDEX"]["counts"]["groups"].get("deleted:clear-plate") != 297:
        p.append("INDEX deleted:clear-plate != 297")
    if S["render"]["compositor"] is not False \
            or S["render"]["view_layers"] != ["ViewLayer"]:
        p.append("compositor/2nd view layer still declared")
    return p


def map_items(inv, ctx):
    rows = []
    for it in inv["items"]:
        try:
            how, p = item_problems(it, ctx)
        except Exception as ex:  # malformed shape: named fail, never crash
            how, p = "UNCHECKED", ["%s: %s" % (type(ex).__name__, ex)]
        rows.append(dict(id=it["id"], kind="item", thing=it["item"],
                         old_verdict=it["verdict"], construction=how,
                         status="mapped" if not p else "NO COUNTERPART",
                         gen="PASS" if not p else "FAIL", problems=p))
    return rows


# ---------------------------------------------------------------- rows (105)
# Abbreviated driver names expanded to the exact objects they denote.
ROW_EXPAND = {
    "U2-68": ["B016 | Rising length"],
    "U2-72": ["B017 | Direction right"],
    "U2-76": ["B016 | Stop 3", "B017 | Era ticket"],
    "U2-80": ["B016 | Stop 3", "B017 | Era ticket"],
    "U2-83": ["B016 | Stop 3", "B017 | Era ticket"],
    "U2-85": ["Name tag | linen loop.001"],
    "U2-88": ["B016 | Stop 2", "B016 | Stop 3"],
    "U2-89": ["B019 | Order key 2", "B019 | Order key 3"],
    "U2-91": ["B019 | Read 2", "B019 | Read 3"],
    "U2-93": ["Folio | key"],
}
# Material rows: look owners whose Body/Bounce params carry the switch.
MATERIAL_ROWS = {
    "U2-17": ["ID | yacht glaze", "ID | yacht lettering"],
    "U2-24": ["ID | yacht glaze", "ID | yacht lettering"],
    "U2-44": ["Trade | canoe glaze", "Trade | canoe lettering"],
    "U2-77": ["Size | smaller"],
    "U2-81": ["Size | larger"],
    "U2-86": ["Ordinal | yacht glaze", "Ordinal | yacht lettering"],
}
# Exit rows: roots whose scale shrink + hide boundary prove the exit.
# (roots, frame shift vs inventory final frames, why)
EXIT_ROWS = {
    "U2-23": (["Assignment | canoe", "Assignment | yacht",
               "Assignment | galleon"], 0, ""),
    "U2-47": (["B013 | Card canoe"], 0, ""),
    "U2-53": (["B013 | Card galleon", "B013 | Card yacht",
               "B015 | anything plaque"], 0, ""),
    "U2-57": (["B013 | Folding rule"], 0, ""),
    "U2-59": (["B009 | Number row"], 0, ""),
    "U2-69": (["B016 | Right means larger"], 16,
              "FA-J22 moved the arrow exit to f1697-1711 (inventory notes)"),
    "U2-84": (["B018 | Carriage jaw", "B018 | Witness 1", "B018 | Witness 2",
               "B017 | Direction left", "B017 | Direction right"], 0, ""),
    "U2-87": (["B019 | Recall the tag"], 0, ""),
    "U2-92": (["B016 | Qualitative size"], 0, ""),
    "U2-105": (["B009 | Number row"], 0, ""),
}
# Timing holds: picture-change events strictly inside the hold, by
# (source, owner, frame) over EVERY timed source (picture_changes).
# U2-73's hold ends as the carriage jaw entrance (U2-74) starts: its scale
# key f1902 and the jaw subtree hide-run starts f1903 are declared.
TIMING_INTERIOR = {"U2-73": [("anim", "B018 | Carriage jaw", 1902.0),
                             ("hide", "B018 | Carriage jaw", 1903.0),
                             ("hide", "Carriage | jaw", 1903.0),
                             ("hide", "Carriage | light", 1903.0),
                             ("hide", "Carriage | shoulder", 1903.0),
                             ("hide", "Carriage | stem", 1903.0),
                             ("hide", "Carriage | stem inset", 1903.0)]}
FLIGHT_OWNERS = ["ID | print canoe", "ID | print yacht", "ID | print galleon",
                 "B013 | Card galleon", "B013 | Card yacht",
                 "B013 | Card canoe", "Rank | canoe", "Rank | yacht",
                 "Rank | galleon", "B017 | Era ticket",
                 "B015 | anything plaque"]


def exit_problems(r, ctx):
    roots, shift, why = EXIT_ROWS[r["id"]]
    lo, hi = r["final"][0] + shift, r["final"][1] + shift
    p, ev = [], []
    for root in roots:
        if root not in ctx["lay"]:
            p.append("exit root %r not in layout" % root)
            continue
        p += group_problems(ctx, root)
        # a scale shrink key pair on ALL THREE indices (one axis is a
        # flatten, not a shrink exit): full size at/before the exit, ~0
        # by its end, ending inside the (shifted) row window
        for idx in range(3):
            ok = False
            for c in ctx["chans"].get(root, []):
                if c.get("owner_kind") != "OBJECT":
                    continue
                if c["path"] != "scale" or c["index"] != idx:
                    continue
                ks = [(k["co"][0], k["co"][1]) for k in c["keys"]]
                for (f0, v0), (f1, v1) in zip(ks, ks[1:]):
                    if v0 >= 0.99 and v1 <= 1e-3 and f0 <= hi and f1 >= lo \
                            and lo - 3 <= f1 <= hi + 3:
                        ok = True
                        ev.append("%s scale[%d] %g@f%d -> %g@f%d"
                                  % (root, idx, v0, f0, v1, f1))
            if not ok:
                p.append("%s: no scale[%d] shrink key pair ending in "
                         "f%d-%d" % (root, idx, lo, hi))
        # hide boundary: visible runs end at the shrink end (or the root is
        # always-visible only if a descendant carrier hides -- not here)
        runs = ctx["S"]["u2-hide-render"]["objects"].get(root, {}).get("runs")
        if not runs or not any(lo - 3 <= e <= hi + 3 for _, e in runs):
            p.append("%s: no hide_render visible-run end in f%d-%d (runs %s)"
                     % (root, lo, hi, runs))
    how = ("shrink exit + Constant hide_render presence: " + "; ".join(ev)
           + ("; " + why if why else "")
           + "; colour-alpha exits deleted (U2-DEAD-COLOUR)")
    return how, p


def material_problems(r, ctx):
    owners = MATERIAL_ROWS[r["id"]]
    lo, hi = r["final"]
    p, ev = [], []
    for owner in owners:
        params = [q for q in ctx["look"].get(owner, [])
                  if q.get("owner_kind") == "MATERIAL"]
        if not params:
            p.append("look owner %r has no look params" % owner)
            continue
        if owner not in ctx["libs"]["u2_props"]["materials"]:
            p.append("look owner %r not a material in u2_props census" % owner)
        paths = {(q["path"], q["index"]) for q in params}
        want = {('nodes["Body"].inputs[0].default_value', i) for i in range(3)} \
            | {('nodes["Bounce"].inputs[0].default_value', i) for i in range(3)}
        if paths != want:
            p.append("look owner %r param paths %s != Body/Bounce x3"
                     % (owner, sorted(paths)))
        ks = sorted({f for q in params for f in key_frames(q)})
        if not any(lo - 3 <= f <= hi + 3 for f in ks):
            p.append("look owner %r keys %s none in row f%d-%d"
                     % (owner, [int(f) for f in ks], lo, hi))
        ev.append("%s Body/Bounce keys %s" % (owner, [int(f) for f in ks]))
    # named objects in the driver (Ink | smaller/larger, glint) must exist
    # and, for the glint, carry their own channel in the window
    for n in named_in_driver(ctx, r["driver"] or ""):
        if n not in ctx["lay"]:
            p.append("named object %r not in layout" % n)
        else:
            p += group_problems(ctx, n)
            p += presence_problems(ctx, n, lo, hi)
    if r["id"] == "U2-86":
        if not chan_key_in(ctx, "Recognition | glint.002", {"scale"},
                           lo - 3, hi + 3):
            p.append("Recognition | glint.002 has no scale key in row window")
        ev.append("Recognition | glint.002 scale keys in window")
    return "look params (Attribute View Layer): " + "; ".join(ev), p


def timing_problems(r, ctx):
    lo, hi = r["final"]
    p = []
    if not (1 <= lo < hi <= FRAMES):
        p.append("hold frames f%d-%d outside 1-%d" % (lo, hi, FRAMES))
    p += ["source: " + x for x in source_problems(ctx)]
    ev, spans = picture_changes(ctx)
    interior = sorted({(src, owner, f) for src, owner, f, _k in ev
                       if lo < f < hi})
    want = sorted(TIMING_INTERIOR.get(r["id"], []))
    if interior != want:
        p.append("picture-change events inside hold f%d-%d: %s != declared "
                 "%s" % (lo, hi, interior, want))
    # non-constant segments / fade spans overlapping the hold interior: a
    # segment starting at a declared interior event (U2-73 jaw entrance)
    # is that declared change; any other overlap is motion in a still
    declared = set(want)
    bad_spans = sorted({(src, owner, a, b, why)
                        for src, owner, a, b, why in spans
                        if a < hi and b > lo
                        and (src, owner, a) not in declared
                        and not (b <= lo or a >= hi)})
    # a segment wholly before/after with only endpoint contact is fine;
    # overlap of interiors is the test above (a<hi and b>lo with a>=lo
    # undeclared, or a<lo<b bracketing)
    bad_spans = [x for x in bad_spans if x[2] < hi and x[3] > lo
                 and min(x[3], hi) > max(x[2], lo)]
    if bad_spans:
        p.append("non-constant segments/spans overlapping hold f%d-%d: %s"
                 % (lo, hi, bad_spans[:8]))
    how = ("hold under narration f%d-%d (%.2f s): no picture-change "
           "events or non-constant segments strictly inside from any "
           "timed source (anim/hide/look/camera/fades/dictionary/"
           "procedural/desk-words) except declared %s"
           % (lo, hi, (hi - lo) / 30.0, want))
    return how, p


def construction_problems(r, ctx):
    S = ctx["S"]
    p = []
    if r["id"] == "U2-99":
        d = ctx["diffs"].get("U2-HIDE-PRESENCE", {})
        if d.get("status") != "applied":
            p.append("U2-HIDE-PRESENCE not applied")
        p += hide_partition_problems(ctx)
        how = ("absence = Constant hide_render wherever world scale <=1e-3 "
               "(U2-HIDE-PRESENCE applied; hide partition by identity and "
               "G-SCALEHIDE per frame below)")
    elif r["id"] == "U2-100":
        d = ctx["diffs"].get("U2-DEAD-COLOUR", {})
        if d.get("status") != "applied" or d.get("channels") != 268:
            p.append("U2-DEAD-COLOUR not applied/268: %s" % d)
        static_color = [s for s in S["anim"]["static"] if s["path"] == "color"]
        if len(static_color) != 268:
            p.append("static colour values %d != 268 dead curves"
                     % len(static_color))
        color_ch = [c for c in S["anim"]["channels"] if c["path"] == "color"]
        members = set(S["fades"]["groups"][0]["members"]) \
            if S["fades"]["groups"] else set()
        if {c["owner"] for c in color_ch} != members:
            p.append("colour channel owners != fade members identity")
        if any(c["index"] != 3 for c in color_ch):
            p.append("colour channel index != 3 (alpha) present")
        how = ("dead alpha curves deleted as channels (268 static colour "
               "values remain); the only colour channels are the 29 walnut "
               "fade members, alpha index 3")
    elif r["id"] == "U2-101":
        p += clear_problems(ctx)
        groups = S["fades"]["groups"]
        if len(groups) != 1 or groups[0]["first"] != 1453 \
                or groups[0]["last"] != 1468 or len(groups[0]["members"]) != 29:
            p.append("fade groups != one walnut event f1453-1468, 29 members")
        how = ("deleted in spec: no Clear copies / 2nd layer / compositor / "
               "dead curves (U2-DELETE-CLEAR); one fade event remains "
               "(walnut roll f1453-1468, 29 members)")
    elif r["id"] == "U2-102":
        ev = []
        for n in FLIGHT_OWNERS:
            if n not in ctx["lay"]:
                p.append("flight owner %r not in layout" % n)
                continue
            loc = [c for c in ctx["chans"].get(n, [])
                   if c["path"] == "location"
                   and c.get("owner_kind") == "OBJECT"]
            sca = [c for c in ctx["chans"].get(n, [])
                   if c["path"] == "scale"
                   and c.get("owner_kind") == "OBJECT"]
            if not loc or not sca:
                p.append("flight owner %r lacks location/scale channels" % n)
            ev.append("%s loc keys %d" % (n, max((len(c["keys"]) for c in loc),
                                                 default=0)))
        d = ctx["diffs"].get("U2-FLIGHT-APEX", {})
        if d.get("status") != "applied" or len(d.get("flights", [])) != 7:
            p.append("U2-FLIGHT-APEX not applied with 7 declared flights")
        how = ("sparse Bezier flight keys with landing bounces on all 11 "
               "flight owners (" + ", ".join(ev) + "); U2-FLIGHT-APEX "
               "applied (7 apex-fixed flights)")
    elif r["id"] == "U2-103":
        for n in ("Rank | galleon", "Rank | yacht"):
            if n not in ctx["lay"]:
                p.append("%r not in layout" % n)
                continue
            runs = S["u2-hide-render"]["objects"].get(n, {}).get("runs", [])
            if not any(a <= 1573 <= b for a, b in runs):
                p.append("%r not visible at f1573 (runs %s)" % (n, runs))
        if not chan_key_in(ctx, "Rank | galleon", {"location", "scale"},
                           1561 - 3, 1577 + 3):
            p.append("Rank | galleon has no flight keys in f1561-1577")
        how = ("Rank | galleon flight f1561-1577 over Rank | yacht (both "
               "visible at f1573); collision flagged for the preview daily")
    elif r["id"] == "U2-104":
        d = ctx["diffs"].get("U2-LABEL-SIZES", {})
        objs = d.get("objects", [])
        if d.get("status") != "applied" or len(objs) != 12:
            p.append("U2-LABEL-SIZES not applied/12 objects")
        for n in objs:
            if n not in ctx["lay"]:
                p.append("label %r not in layout" % n)
                continue
            if ctx["lay"][n]["type"] != "FONT":
                p.append("label %r type %r != FONT" % (n, ctx["lay"][n]["type"]))
            if ctx["lay"][n].get("label_rescale") != d["label_rescale"].get(n):
                p.append("label %r layout label_rescale != declared factor" % n)
        for n in ("Ink | SIZE", "Ink | smaller", "Ink | larger"):
            if n not in objs:
                p.append("size-guide label %r not in U2-LABEL-SIZES" % n)
        how = ("style-B labels: 12 FONT labels with declared label_rescale "
               "identical in layout and U2-LABEL-SIZES (SIZE/smaller/larger "
               "CAPITALS 16 px)")
    else:
        p.append("no identity check defined for row %s" % r["id"])
        how = "UNCHECKED"
    return how, p


def generic_row_problems(r, ctx):
    drv = r["driver"] or ""
    named = named_in_driver(ctx, drv)
    for n in ROW_EXPAND.get(r["id"], []):
        if n not in named:
            named.append(n)
    p, ev = [], []
    if not named:
        return "NO COUNTERPART: driver names no layout object", \
            ["driver names no layout object: %r" % drv]
    # PACING-P1 retime: the number-row build starts 24 f earlier in GEN
    pacing = set(ctx["diffs"].get("PACING-P1", {}).get("objects", []))
    shift = ctx["diffs"].get("PACING-P1", {}).get("shift_frames", 0) \
        if named and all(n in pacing for n in named) else 0
    lo, hi = r["final"][0] + shift, r["final"][1] + shift
    paths = set()
    for word, path in (("scale", "scale"), ("location", "location"),
                       ("rotation", "rotation_euler")):
        if word in drv:
            paths.add(path)
    if r["layer"] == "camera":
        # the camera object itself is rig-driven; prove the rig instead
        dk = [k["co"][0] for k in ctx["S"]["camera"]["rig"]["dolly_keys"]]
        if not any(lo - 3 <= f <= hi + 3 for f in dk):
            p.append("camera dolly keys %s none in row f%d-%d" % (dk, lo, hi))
        if "Camera rig | controller" not in ctx["census"]["objects"]:
            p.append("Camera rig | controller not in GEN census")
        return ("camera dolly rig, dolly keys f%d-%d (U2-CAM-RIG, worst "
                "0.0076 px); camera + rig in GEN census"
                % (min(dk), max(dk))), p
    for n in named:
        if n not in ctx["lay"]:
            p.append("named object %r not in layout" % n)
            continue
        p += group_problems(ctx, n)
        # presence: visible inside the row window, ancestor carriers
        # included (runs=[] never maps, however good the channels are)
        p += presence_problems(ctx, n, lo, hi)
        # identity + channel + time: its own relevant channel key inside
        # the row window; ancestor evidence only through the declared
        # riding relation -- a printed surface riding its card/plaque.
        # Any other ancestor (e.g. U2-68's parent entrance) is a
        # different motion and must not mask deleted own channels.
        hit = chan_key_in(ctx, n, paths, lo - 3, hi + 3)
        via = n
        if not hit and ctx["lay"][n]["group"] == PRINTED:
            for a in chain(ctx, n)[1:]:
                hit = chan_key_in(ctx, a, paths, lo - 3, hi + 3)
                if hit:
                    via = a
                    break
        if not hit:
            p.append("%s [%s]: no %s channel key on it%s in f%d-%d"
                     % (n, ctx["lay"][n]["group"], sorted(paths) or "any",
                        " or a riding ancestor (printed surface)"
                        if ctx["lay"][n]["group"] == PRINTED else "",
                        lo, hi))
        else:
            ev.append("%s [%s] visible f%d-%d via %s%s"
                      % (n, ctx["lay"][n]["group"], lo, hi, hit[0],
                         "" if via == n else " (printed surface riding %s)"
                         % via))
    how = ("sparse keys on override, presence = Constant hide_render; "
           + "; ".join(ev)
           + ("; PACING-P1 shift %d f" % shift if shift else ""))
    return how, p


def map_rows(inv, ctx):
    rows = []
    for r in inv["animation_rows"]:
        try:
            how, p = _map_row(r, ctx)
        except Exception as ex:  # malformed shape: named fail, never crash
            how, p = "UNCHECKED", ["%s: %s" % (type(ex).__name__, ex)]
        rows.append(dict(id=r["id"], kind="animation", thing=r["what"][:90],
                         old_verdict=r["verdict"], construction=how,
                         status="mapped" if not p else "NO COUNTERPART",
                         gen="PASS" if not p else "FAIL", problems=p,
                         frames=r["final"]))
    return rows


def _map_row(r, ctx):
        if r["id"] in EXIT_ROWS:
            how, p = exit_problems(r, ctx)
        elif r["id"] in MATERIAL_ROWS:
            how, p = material_problems(r, ctx)
        elif r["layer"] == "timing":
            how, p = timing_problems(r, ctx)
        elif r["id"] in ("U2-99", "U2-100", "U2-101", "U2-102", "U2-103",
                         "U2-104"):
            how, p = construction_problems(r, ctx)
        else:
            how, p = generic_row_problems(r, ctx)
        return how, p


# ---------------------------------------------------------------- globals
def hide_partition_problems(ctx):
    S, lay = ctx["S"], ctx["lay"]
    hide = S["u2-hide-render"]
    carriers = set(hide["objects"])
    ah, av = set(hide["always_hidden"]), set(hide["always_visible"])
    p = []
    if carriers & ah or carriers & av or ah & av:
        p.append("hide partition sets overlap")
    if carriers | ah | av != set(lay):
        p.append("hide partition identity != layout: missing %s extra %s"
                 % (sorted(set(lay) - carriers - ah - av)[:5],
                    sorted(carriers | ah | av - set(lay))[:5]))
    for n, v in hide["objects"].items():
        if n in lay and v.get("group") != lay[n]["group"]:
            p.append("hide carrier %r group %r != layout group %r"
                     % (n, v.get("group"), lay[n]["group"]))
            break
    return p


def global_checks(ctx, sh):
    S, lay, census = ctx["S"], ctx["lay"], ctx["census"]
    g = []
    # census identity equality both ways, declared exceptions only
    animated = set(S["assets"]["animated_root"]["groups"])
    static_linked = {n for n, o in lay.items()
                     if o["group"].startswith("u2_props:")
                     and o["group"] not in animated}
    static_set = {n for n, o in lay.items() if o["group"] == "static_set"}
    expected = (set(lay) - static_set - static_linked) | set(RIG_NEW)
    got = census["objects"]
    ok = set(got) == expected and len(set(got)) == len(got)
    g.append(("G-CENSUS GEN census identity = layout minus %d static_set "
              "minus %d static-linked %s plus %d rig helpers %s; "
              "only-census %s only-expected %s, duplicates %d"
              % (len(static_set), len(static_linked), sorted(static_linked),
                 len(RIG_NEW), RIG_NEW, sorted(set(got) - expected)[:5],
                 sorted(expected - set(got))[:5], len(got) - len(set(got))),
              ok))
    # libraries by filepath, resolved files exist
    libs = {l["name"]: l["filepath"] for l in census["libraries"]}
    missing_files = [fp for fp in libs.values()
                     if not os.path.exists(os.path.normpath(
                         os.path.join(ROOT, "unit2-build", fp[2:])))]
    g.append(("G-LIBRARIES exactly %s, all files exist (missing %s)"
              % (EXPECTED_LIBRARIES, missing_files),
              libs == EXPECTED_LIBRARIES and not missing_files))
    # assets group membership identity + declared exact sizes (a swap
    # consistent across layout+assets+hide changes a size; a count-
    # preserving swap is caught per row/descendant expected group)
    p = []
    if set(S["assets"]["groups"]) != set(EXPECTED_GROUP_SIZES):
        p.append("assets groups %s != declared %s"
                 % (sorted(S["assets"]["groups"]),
                    sorted(EXPECTED_GROUP_SIZES)))
    for grp, v in S["assets"]["groups"].items():
        members = set(v["members"])
        in_layout = {n for n, o in lay.items() if o["group"] == grp}
        if members != in_layout:
            p.append("%s members != layout group" % grp)
        if len(members) != EXPECTED_GROUP_SIZES.get(grp):
            p.append("%s size %d != declared %s"
                     % (grp, len(members), EXPECTED_GROUP_SIZES.get(grp)))
        if members - set(ctx["libs"]["u2_props"]["objects"]):
            p.append("%s members not in u2_props census" % grp)
    g.append(("G-GROUPS every assets group members identity = layout group, "
              "declared exact sizes %s, subset of u2_props census (%s)"
              % (EXPECTED_GROUP_SIZES, p or "exact"), not p))
    p = hide_partition_problems(ctx)
    g.append(("G-HIDE hide partition by identity: %d carriers + %d "
              "always-hidden + %d always-visible = %d layout objects, "
              "disjoint, groups match (%s)"
              % (len(S["u2-hide-render"]["objects"]),
                 len(S["u2-hide-render"]["always_hidden"]),
                 len(S["u2-hide-render"]["always_visible"]), len(lay),
                 p or "exact"), not p))
    g.append(("G-BUILDLOG BUILD SAVED + camera/composition/hide verify PASS "
              "in GEN build log",
              all(s in ctx["log"] for s in
                  ("BUILD SAVED", "BUILD VERIFY camera rig",
                   "composition bad 0", "hide_render bad 0"))))
    maxkeys = max(len(c["keys"]) for c in S["anim"]["channels"])
    owners = {c["owner"] for c in S["anim"]["channels"]}
    g.append(("G-SPARSE no per-frame baked channel (max %d keys/channel over "
              "%d channels); every channel owner in layout (strays %s)"
              % (maxkeys, len(S["anim"]["channels"]),
                 sorted(owners - set(lay))[:5]),
              maxkeys <= 60 and owners <= set(lay)))
    groups = S["fades"]["groups"]
    g.append(("G-FADE one fade event f1453-1468, 29 members = colour "
              "channel owners (build log L5b driven 29)",
              len(groups) == 1 and groups[0]["first"] == 1453
              and groups[0]["last"] == 1468
              and len(groups[0]["members"]) == 29
              and "'driven': 29" in ctx["log"]))
    look_owners = {q["owner"] for q in S["look"]["params"]}
    g.append(("G-LOOK 48 look params, owners exactly %s, each a u2_props "
              "material" % sorted(look_owners),
              len(S["look"]["params"]) == 48
              and look_owners <= set(ctx["libs"]["u2_props"]["materials"])
              and all(len(ctx["look"][o]) == 6 for o in look_owners)))
    sp = source_problems(ctx)
    try:
        ev, spans = picture_changes(ctx)
        counts = {}
        for src, _o, _f, _k in ev:
            counts[src] = counts.get(src, 0) + 1
    except Exception as ex:
        counts, sp = {}, sp + ["picture_changes: %s: %s"
                               % (type(ex).__name__, ex)]
    g.append(("G-SOURCES consumed spec files classified mechanically "
              "(spec() literals + hide layer): %s; timed events %s, "
              "non-constant spans %d; problems %s"
              % (sorted(SOURCE_CLASS), counts, len(spans) if counts else 0,
                 sp or "none"), not sp))
    never = [n for n in lay if n not in HIDDEN_EXCEPTIONS
             and not visible_in(ctx, n, 1, FRAMES)]
    g.append(("G-PRESENCE every layout object visible somewhere except "
              "declared hidden exceptions %s (never-visible %s); "
              "always_hidden == exceptions: %s"
              % (HIDDEN_EXCEPTIONS, never[:5],
                 set(S["u2-hide-render"]["always_hidden"])
                 == set(HIDDEN_EXCEPTIONS)),
              not never and set(S["u2-hide-render"]["always_hidden"])
              == set(HIDDEN_EXCEPTIONS)))
    g.append(("G-SCALEHIDE per frame 1-%d: world scale <1e-3 => "
              "render-hidden (%d candidates evaluated, %d non-candidates "
              "proven by singular-value bound, min bound %.4f; %d ever "
              "tiny, %d tiny object-frames, visible-while-tiny %s)"
              % (FRAMES, sh["candidates"], sh["non_candidates"],
                 sh["min_non_candidate_bound"], sh["objects_ever_tiny"],
                 sh["tiny_object_frames"], sh["visible_while_tiny"] or "none"),
              not sh["visible_while_tiny"]))
    return g


# ---------------------------------------------------------------- scale-hide
def scalehide(ctx, hide_override=None):
    """Every frame 1..2748: world scale (max column norm of world matrix
    3x3) < 1e-3 => object must be hide-hidden that frame.

    Candidates are evaluated exactly. A non-candidate is proven, not
    skipped: no scale channel in its ancestry, so every scale component is
    known exactly (layout, overridden by anim.static, times label_rescale);
    max column norm >= sigma_min(world)/sqrt(3) and sigma_min of a product
    >= product of sigma_min factors (mpi matrices and scale diagonals;
    rotations are orthogonal). Static-scale sources therefore enter the
    bound: a tiny static scale drops the bound and makes the object a
    candidate. Always-visible leaves are either evaluated or proven."""
    S, lay = ctx["S"], ctx["lay"]
    hide = hide_override if hide_override is not None else S["u2-hide-render"]
    runs = {n: spec_eval._complement_runs(v["runs"], FRAMES)
            for n, v in hide["objects"].items()}
    always_hidden = set(hide["always_hidden"])
    by, st = collections.defaultdict(list), collections.defaultdict(list)
    for c in S["anim"]["channels"]:
        if c["owner_kind"] == "OBJECT":
            by[c["owner"]].append(c)
    for s in S["anim"]["static"]:
        if s["owner_kind"] == "OBJECT":
            st[s["owner"]].append(s)

    cand, bounds = [], {}
    for n in lay:
        bound, has_scale_ch = 1.0, False
        for a in chain(ctx, n)[::-1]:
            ao = lay[a]
            bound *= float(np.linalg.svd(np.array(ao["mpi"])[:3, :3],
                                         compute_uv=False)[-1])
            sca = list(ao["scale"])
            for s in st.get(a, []):
                if s["path"] == "scale":
                    sca[s["index"]] = s["value"]
            if any(c["path"] == "scale" for c in by.get(a, [])):
                has_scale_ch = True
            elif ao.get("label_rescale"):
                sca = [x * ao["label_rescale"] for x in sca]
            bound *= min(abs(x) for x in sca)
        bounds[n] = bound / math.sqrt(3)
        if has_scale_ch or bounds[n] <= 1e-3:
            cand.append(n)
    non_cand = [n for n in lay if n not in set(cand)]

    fails, tiny_frames, ever_tiny = [], 0, set()
    for f in range(1, FRAMES + 1):
        memo = {}

        def mw(n):
            if n in memo:
                return memo[n]
            o = lay[n]
            pm = (mw(o["parent"]) if o["parent"] else np.eye(4)) \
                @ np.array(o["mpi"])
            memo[n] = pm @ spec_eval.object_basis(o, by.get(n, []),
                                                  st.get(n, []), f)
            return memo[n]

        for n in cand:
            m = mw(n)[:3, :3]
            ws = max(float(np.linalg.norm(m[:, i])) for i in range(3))
            if ws < 1e-3:
                tiny_frames += 1
                ever_tiny.add(n)
                hidden = n in always_hidden or spec_eval.in_runs(
                    runs.get(n, []), f)
                if not hidden and len(fails) < 20:
                    fails.append((n, f, ws))
    return dict(candidates=len(cand), non_candidates=len(non_cand),
                min_non_candidate_bound=min((bounds[n] for n in non_cand),
                                            default=float("inf")),
                objects_ever_tiny=len(ever_tiny),
                tiny_object_frames=tiny_frames, visible_while_tiny=fails)


# ---------------------------------------------------------------- self-test
def selftest(inv, S, census, libs, log):
    """Known-bads run the real checks on mutated inputs; each must FAIL.
    Includes every REV-INV-U2-RECHECK probe."""
    mut = []

    def ctx_of(S2=None, census2=None, libs2=None):
        return finish_ctx(make_ctx(S2 if S2 is not None else S,
                                   census2 if census2 is not None else census,
                                   libs2 if libs2 is not None else libs, log))

    def row_fails(rid, ctx):
        r = next(x for x in inv["animation_rows"] if x["id"] == rid)
        return map_rows(dict(animation_rows=[r]), ctx)[0]["status"] != "mapped"

    def item_fails(iid, ctx):
        it = next(x for x in inv["items"] if x["id"] == iid)
        return map_items(dict(items=[it]), ctx)[0]["status"] != "mapped"

    # census identity swap (count unchanged)
    c2 = copy.deepcopy(census)
    c2["objects"][0] = "Fake | not in film"
    sh_dummy = dict(candidates=0, non_candidates=0,
                    min_non_candidate_bound=1.0, objects_ever_tiny=0,
                    tiny_object_frames=0, visible_while_tiny=[])
    g = dict(global_checks(ctx_of(census2=c2), sh_dummy))
    mut.append(("known-bad: census identity swap -> G-CENSUS fails",
                not [ok for t, ok in g.items() if t.startswith("G-CENSUS")][0]))
    # Clear object reappearing in the census
    c2 = copy.deepcopy(census)
    c2["objects"] = c2["objects"] + ["Clear plate | fake"]
    mut.append(("known-bad: Clear object in census -> I26 fails",
                item_fails("I26", ctx_of(census2=c2))))
    # library filepath changed
    c2 = copy.deepcopy(census)
    c2["libraries"][0]["filepath"] = "//elsewhere/dictionary.blend"
    g = dict(global_checks(ctx_of(census2=c2), sh_dummy))
    mut.append(("known-bad: library filepath changed -> G-LIBRARIES fails",
                not [ok for t, ok in g.items()
                     if t.startswith("G-LIBRARIES")][0]))
    # row object's channels deleted
    S2 = copy.deepcopy(S)
    S2["anim"]["channels"] = [c for c in S2["anim"]["channels"]
                              if c["owner"] != "Line | Datum"]
    mut.append(("known-bad: Line | Datum channels deleted -> U2-03 fails",
                row_fails("U2-03", ctx_of(S2=S2))))
    # row object's keys shifted +500 f
    S2 = copy.deepcopy(S)
    for c in S2["anim"]["channels"]:
        if c["owner"] == "Line | Datum":
            for k in c["keys"]:
                k["co"][0] += 500
    mut.append(("known-bad: Line | Datum keys +500 f -> U2-03 fails",
                row_fails("U2-03", ctx_of(S2=S2))))
    # nonsense look owners
    S2 = copy.deepcopy(S)
    for q in S2["look"]["params"]:
        if q["owner"] == "Size | smaller":
            q["owner"] = "Nonsense | owner"
    mut.append(("known-bad: nonsense look owner -> U2-77 fails",
                row_fails("U2-77", ctx_of(S2=S2))))
    # group-count-preserving swap: 10 objects' group labels swapped
    S2 = copy.deepcopy(S)
    a = [n for n, o in S2["layout"]["objects"].items()
         if o["group"] == G02][:5]
    b = [n for n, o in S2["layout"]["objects"].items()
         if o["group"] == G04][:5]
    for n in a:
        S2["layout"]["objects"][n]["group"] = G04
    for n in b:
        S2["layout"]["objects"][n]["group"] = G02
    g = dict(global_checks(ctx_of(S2=S2), sh_dummy))
    mut.append(("known-bad: group-count-preserving swap of 10 objects -> "
                "G-GROUPS fails",
                not [ok for t, ok in g.items() if t.startswith("G-GROUPS")][0]))
    # exit scale keys deleted
    S2 = copy.deepcopy(S)
    S2["anim"]["channels"] = [c for c in S2["anim"]["channels"]
                              if not (c["owner"] == "Assignment | canoe"
                                      and c["path"] == "scale")]
    mut.append(("known-bad: exit scale keys deleted -> U2-23 fails",
                row_fails("U2-23", ctx_of(S2=S2))))
    # a key shifted into a timing hold
    S2 = copy.deepcopy(S)
    for c in S2["anim"]["channels"]:
        if c["owner"] == "Registration | 8":
            c["keys"][0]["co"][0] = 550.0
    mut.append(("known-bad: key shifted into hold -> U2-28 fails",
                row_fails("U2-28", ctx_of(S2=S2))))
    # item member root renamed in layout
    S2 = copy.deepcopy(S)
    S2["layout"]["objects"]["Fake | walnut"] = \
        S2["layout"]["objects"].pop("B016 | Walnut cover")
    mut.append(("known-bad: item member root renamed -> I13 fails",
                item_fails("I13", ctx_of(S2=S2))))
    # hide carrier removed -> G-SCALEHIDE fails
    ctx = ctx_of()
    bad_hide = copy.deepcopy(S["u2-hide-render"])
    victim = next(n for n in bad_hide["objects"]
                  if bad_hide["objects"][n]["runs"] != [[1, FRAMES]])
    bad_hide["objects"][victim]["runs"] = [[1, FRAMES]]
    mut.append(("known-bad: hide carrier removed (%s) -> G-SCALEHIDE fails"
                % victim,
                bool(scalehide(ctx, bad_hide)["visible_while_tiny"])))
    # tiny static scale on an always-visible leaf -> candidate + visible tiny
    S2 = copy.deepcopy(S)
    leaf = next(n for n in S2["u2-hide-render"]["always_visible"]
                if not any(c["owner"] == n and c["path"] == "scale"
                           for c in S2["anim"]["channels"]))
    for i in range(3):
        S2["anim"]["static"].append(
            dict(action="fake", owner_kind="OBJECT", owner=leaf, data=None,
                 path="scale", index=i, extend="CONSTANT", source="fake",
                 fix=None, keys=None, value=1e-5))
    mut.append(("known-bad: tiny static scale on always-visible %s -> "
                "G-SCALEHIDE fails" % leaf,
                bool(scalehide(ctx_of(S2=S2))["visible_while_tiny"])))
    # --- REV-INV-U2-RECHECK-2 holes, each on mutated input ---
    def swap_group(S2, n, new_grp):
        """Group swap consistent across layout + assets + hide."""
        old = S2["layout"]["objects"][n]["group"]
        S2["layout"]["objects"][n]["group"] = new_grp
        S2["assets"]["groups"][old]["members"].remove(n)
        S2["assets"]["groups"][new_grp]["members"].append(n)
        if n in S2["u2-hide-render"]["objects"]:
            S2["u2-hide-render"]["objects"][n]["group"] = new_grp

    # presence: named object's runs=[] (never visible) must fail
    S2 = copy.deepcopy(S)
    S2["u2-hide-render"]["objects"]["Line | Datum"]["runs"] = []
    mut.append(("known-bad: Line | Datum runs=[] -> U2-03 fails presence",
                row_fails("U2-03", ctx_of(S2=S2))))
    # presence: ancestor carrier runs=[] hides the named object
    S2 = copy.deepcopy(S)
    S2["u2-hide-render"]["objects"]["B009 | Number row"]["runs"] = []
    mut.append(("known-bad: ancestor B009 | Number row runs=[] -> "
                "U2-03 fails presence", row_fails("U2-03", ctx_of(S2=S2))))
    # presence: material row named object runs=[]
    S2 = copy.deepcopy(S)
    S2["u2-hide-render"]["objects"]["Ink | smaller"]["runs"] = []
    mut.append(("known-bad: Ink | smaller runs=[] -> U2-77 fails presence",
                row_fails("U2-77", ctx_of(S2=S2))))
    # presence: item root runs=[] hides its members
    S2 = copy.deepcopy(S)
    S2["u2-hide-render"]["objects"]["Assignment | canoe"]["runs"] = []
    mut.append(("known-bad: Assignment | canoe runs=[] -> I07 fails "
                "presence", item_fails("I07", ctx_of(S2=S2))))
    # expected group: named object swapped consistently G02 -> G04
    S2 = copy.deepcopy(S)
    swap_group(S2, "Line | Datum", G04)
    mut.append(("known-bad: Line | Datum group G02->G04 consistent in "
                "layout+assets+hide -> U2-03 fails expected group",
                row_fails("U2-03", ctx_of(S2=S2))))
    # expected group: item descendant (printed) swapped consistently
    ctx0 = ctx_of()
    printed_desc = next(n for n in desc(ctx0, "B016 | Walnut cover")
                        if ctx0["lay"][n]["group"] == PRINTED)
    S2 = copy.deepcopy(S)
    swap_group(S2, printed_desc, G02)
    mut.append(("known-bad: item descendant %s group Printed->G02 "
                "consistent in layout+assets+hide -> I13 fails expected "
                "group" % printed_desc, item_fails("I13", ctx_of(S2=S2))))
    # ancestor masking: U2-68 named channels deleted, parent entrance
    # key at f1621 must not map the row
    S2 = copy.deepcopy(S)
    S2["anim"]["channels"] = [c for c in S2["anim"]["channels"]
                              if c["owner"] not in
                              ("B016 | Growing head",
                               "B016 | Rising length")]
    mut.append(("known-bad: U2-68 named channels deleted (parent entrance "
                "masking) -> U2-68 fails", row_fails("U2-68", ctx_of(S2=S2))))
    # one-axis exit: scale[1]/[2] deleted, flatten is not a shrink
    S2 = copy.deepcopy(S)
    S2["anim"]["channels"] = [c for c in S2["anim"]["channels"]
                              if not (c["owner"] == "Assignment | canoe"
                                      and c["path"] == "scale"
                                      and c["index"] in (1, 2))]
    mut.append(("known-bad: exit scale[1]/[2] deleted -> U2-23 fails",
                row_fails("U2-23", ctx_of(S2=S2))))
    # hide-run ending strictly inside a timing hold
    S2 = copy.deepcopy(S)
    victim = next(n for n in sorted(S2["u2-hide-render"]["objects"])
                  if any(a <= 520 and e >= 602
                         for a, e in
                         S2["u2-hide-render"]["objects"][n]["runs"]))
    runs = S2["u2-hide-render"]["objects"][victim]["runs"]
    S2["u2-hide-render"]["objects"][victim]["runs"] = \
        [[a, 550] if a <= 520 and e >= 602 else [a, e] for a, e in runs]
    mut.append(("known-bad: hide run of %s ends f550 inside hold -> "
                "U2-28 fails" % victim, row_fails("U2-28", ctx_of(S2=S2))))
    # --- REV-INV-U2-RECHECK-3 holes (re-scope), each on mutated input ---
    # camera dolly key inside a timing hold
    S2 = copy.deepcopy(S)
    S2["camera"]["rig"]["dolly_keys"].append(
        dict(co=[550.0, 1.0], hl=[549.0, 1.0], hr=[551.0, 1.0],
             ipo="BEZIER", h1="FREE", h2="FREE"))
    mut.append(("known-bad: camera dolly key f550 inside hold -> U2-28 "
                "fails", row_fails("U2-28", ctx_of(S2=S2))))
    # fade event moved into a timing hold
    S2 = copy.deepcopy(S)
    S2["fades"]["groups"][0]["first"] = 540
    S2["fades"]["groups"][0]["last"] = 555
    mut.append(("known-bad: fade span f540-555 inside hold -> U2-28 fails",
                row_fails("U2-28", ctx_of(S2=S2))))
    # dictionary control key inside a timing hold
    S2 = copy.deepcopy(S)
    S2["dictionary_rig"]["rig"]["leaf_1"]["control_keys"].append(
        [550.0, 0.5, 1, 550.0, 0.5, 550.0, 0.5])
    mut.append(("known-bad: dictionary control key f550 inside hold -> "
                "U2-28 fails", row_fails("U2-28", ctx_of(S2=S2))))
    # non-constant anim segment bracketing a hold, no interior key
    S2 = copy.deepcopy(S)
    S2["anim"]["channels"].append(
        dict(action="fake", owner_kind="OBJECT", owner="Line | Datum",
             data=None, path="location", index=0, extend="CONSTANT",
             source="fake", fix=None,
             keys=[dict(co=[500.0, 0.0], hl=[499.0, 0.0], hr=[501.0, 0.0],
                        ipo="BEZIER", h1="FREE", h2="FREE"),
                   dict(co=[700.0, 1.0], hl=[699.0, 1.0], hr=[701.0, 1.0],
                        ipo="BEZIER", h1="FREE", h2="FREE")]))
    mut.append(("known-bad: non-constant anim segment f500-700 bracketing "
                "hold -> U2-28 fails", row_fails("U2-28", ctx_of(S2=S2))))
    # --- REV-INV-U2-RECHECK-4 holes: every timed source x {interior key,
    # bracketing segment}. Interior already above: anim key, hide
    # boundary, camera dolly key, fade span, dictionary key. Bracketing
    # already above: anim segment. The rest of the enumeration follows;
    # hide bracketing is a positive control (step function, constant
    # between boundaries).
    def _k(f, v):
        return dict(co=[float(f), float(v)], hl=[f - 1.0, float(v)],
                    hr=[f + 1.0, float(v)], ipo="BEZIER", h1="FREE",
                    h2="FREE")

    def _desk_words(keys):
        return dict(library="kit/assets/desk_words.blend",
                    words={"w": dict(collection="DW", instancer="DW | w",
                                     root="DW | root")},
                    glint=dict(instancer="DW | w", prop="glint",
                               keys=keys))

    # look: interior key / bracketing segment
    S2 = copy.deepcopy(S)
    S2["look"]["params"].append(
        dict(owner="Size | smaller", owner_kind="MATERIAL",
             path='nodes["Body"].inputs[0].default_value', index=0,
             keys=[_k(550, 0.5)]))
    mut.append(("known-bad: look key f550 inside hold -> U2-28 fails",
                row_fails("U2-28", ctx_of(S2=S2))))
    S2 = copy.deepcopy(S)
    S2["look"]["params"].append(
        dict(owner="Size | smaller", owner_kind="MATERIAL",
             path='nodes["Body"].inputs[0].default_value', index=0,
             keys=[_k(500, 0.0), _k(700, 1.0)]))
    mut.append(("known-bad: look segment f500-700 bracketing hold -> "
                "U2-28 fails", row_fails("U2-28", ctx_of(S2=S2))))
    # camera: bracketing dolly segment, no interior key (aim remap pinned
    # to one key at the segment start so only the segment can fail it)
    S2 = copy.deepcopy(S)
    S2["camera"]["rig"]["dolly_keys"] = [_k(500, 0.0), _k(700, 1.0)]
    S2["camera"]["rig"]["aim_remap_keys"] = [_k(0.0, 0.0)]
    mut.append(("known-bad: camera dolly segment f500-700 bracketing hold "
                "-> U2-28 fails", row_fails("U2-28", ctx_of(S2=S2))))
    S2 = copy.deepcopy(S)
    S2["camera"]["rig"]["dolly_keys"] = [_k(500, 0.5), _k(700, 0.5)]
    S2["camera"]["rig"]["aim_remap_keys"] = [_k(0.5, 0.0)]
    mut.append(("control: constant camera dolly segment f500-700 "
                "bracketing hold -> U2-28 still maps",
                not row_fails("U2-28", ctx_of(S2=S2))))
    # fades: bracketing span
    S2 = copy.deepcopy(S)
    S2["fades"]["groups"][0]["first"] = 500
    S2["fades"]["groups"][0]["last"] = 700
    mut.append(("known-bad: fade span f500-700 bracketing hold -> U2-28 "
                "fails", row_fails("U2-28", ctx_of(S2=S2))))
    # dictionary: bracketing control segment, no interior key
    S2 = copy.deepcopy(S)
    S2["dictionary_rig"]["rig"]["leaf_1"]["control_keys"] = [
        [500.0, 0.0, 2, 499.0, 0.0, 501.0, 0.0],
        [700.0, 1.0, 2, 699.0, 1.0, 701.0, 1.0]]
    mut.append(("known-bad: dictionary control segment f500-700 "
                "bracketing hold -> U2-28 fails",
                row_fails("U2-28", ctx_of(S2=S2))))
    # procedural: interior reveal key / bracketing reveal segment /
    # constant control / malformed reveal value (mutated spec file, the
    # builder-consumed input)
    fd, proc_path = tempfile.mkstemp(dir=HERE, suffix=".json")
    os.close(fd)
    proc_rel = os.path.relpath(proc_path, ROOT)

    def _proc_S2(reveal_keys):
        with open(proc_path, "w") as fh:
            json.dump(dict(strokes=[dict(name="Fake | stroke",
                                         reveal_keys=reveal_keys)]), fh)
        S2 = copy.deepcopy(S)
        S2["assets"]["procedural"] = [dict(spec=proc_rel)]
        return S2

    mut.append(("known-bad: procedural reveal key f550 inside hold -> "
                "U2-28 fails",
                row_fails("U2-28", ctx_of(S2=_proc_S2([[550, 0.0],
                                                       [560, 1.0]])))))
    mut.append(("known-bad: procedural reveal segment f500-700 bracketing "
                "hold -> U2-28 fails",
                row_fails("U2-28", ctx_of(S2=_proc_S2([[500, 0.0],
                                                       [700, 1.0]])))))
    mut.append(("control: constant procedural reveal segment f500-700 "
                "bracketing hold -> U2-28 still maps",
                not row_fails("U2-28", ctx_of(S2=_proc_S2([[500, 0.5],
                                                           [700, 0.5]])))))
    mut.append(("known-bad: procedural reveal value malformed -> U2-28 "
                "fails by name",
                row_fails("U2-28", ctx_of(S2=_proc_S2([[500, "x"],
                                                       [700, 1.0]])))))
    os.unlink(proc_path)
    # desk-words glint: interior key / bracketing segment / CONSTANT
    # segment control / malformed declarations refused by name
    S2 = copy.deepcopy(S)
    S2["assets"]["desk_words"] = _desk_words(
        [[550.0, 1.0, 2, 549.0, 1.0, 551.0, 1.0]])
    mut.append(("known-bad: desk-words glint key f550 inside hold -> "
                "U2-28 fails", row_fails("U2-28", ctx_of(S2=S2))))
    S2 = copy.deepcopy(S)
    S2["assets"]["desk_words"] = _desk_words(
        [[500.0, 0.0, 2, 499.0, 0.0, 501.0, 0.0],
         [700.0, 1.0, 2, 699.0, 1.0, 701.0, 1.0]])
    mut.append(("known-bad: desk-words glint segment f500-700 bracketing "
                "hold -> U2-28 fails", row_fails("U2-28", ctx_of(S2=S2))))
    S2 = copy.deepcopy(S)
    S2["assets"]["desk_words"] = _desk_words(
        [[500.0, 0.0, 0, 499.0, 0.0, 501.0, 0.0],
         [700.0, 1.0, 0, 699.0, 1.0, 701.0, 1.0]])
    mut.append(("control: CONSTANT desk-words glint segment f500-700 "
                "bracketing hold -> U2-28 still maps",
                not row_fails("U2-28", ctx_of(S2=S2))))
    S2 = copy.deepcopy(S)
    S2["assets"]["desk_words"] = dict(
        decision="omit", words={},
        glint=dict(instancer="DW | w", prop="glint",
                   keys=[[550.0, 1.0, 2, 549.0, 1.0, 551.0, 1.0]]))
    mut.append(("known-bad: desk_words omit carrying glint -> U2-28 fails "
                "by name", row_fails("U2-28", ctx_of(S2=S2))))
    S2 = copy.deepcopy(S)
    S2["assets"]["desk_words"] = _desk_words(
        [[550.0, 1.0, 2, 549.0, 1.0, 551.0, 1.0]])
    del S2["assets"]["desk_words"]["glint"]
    mut.append(("known-bad: declared desk_words without glint -> U2-28 "
                "fails by name", row_fails("U2-28", ctx_of(S2=S2))))
    # hide: run bracketing the hold is constant visibility inside it
    S2 = copy.deepcopy(S)
    victim = next(n for n in sorted(S2["u2-hide-render"]["objects"])
                  if any(a <= 520 and e >= 602
                         for a, e in
                         S2["u2-hide-render"]["objects"][n]["runs"]))
    runs = S2["u2-hide-render"]["objects"][victim]["runs"]
    S2["u2-hide-render"]["objects"][victim]["runs"] = \
        [[500, 700] if a <= 520 and e >= 602 else [a, e] for a, e in runs]
    mut.append(("control: hide run f500-700 bracketing hold (constant "
                "visibility) -> U2-28 still maps",
                not row_fails("U2-28", ctx_of(S2=S2))))
    # dictionary member always_hidden (partition exact) -> I03 presence
    S2 = copy.deepcopy(S)
    S2["u2-hide-render"]["always_visible"].remove("B008 | closing hinge")
    S2["u2-hide-render"]["always_hidden"].append("B008 | closing hinge")
    mut.append(("known-bad: B008 | closing hinge always_hidden -> I03 "
                "fails presence", item_fails("I03", ctx_of(S2=S2))))
    # static-set member always_hidden -> I01 presence
    S2 = copy.deepcopy(S)
    victim = next(n for n, o in S2["layout"]["objects"].items()
                  if o["group"] == "static_set")
    S2["u2-hide-render"]["always_visible"].remove(victim)
    S2["u2-hide-render"]["always_hidden"].append(victim)
    mut.append(("known-bad: static_set %s always_hidden -> I01 fails "
                "presence" % victim, item_fails("I01", ctx_of(S2=S2))))
    # MATERIAL-kind channel as the only evidence for an object row
    S2 = copy.deepcopy(S)
    keep = [c for c in S2["anim"]["channels"]
            if c["owner"] == "Line | Datum"]
    S2["anim"]["channels"] = [c for c in S2["anim"]["channels"]
                              if c["owner"] != "Line | Datum"]
    for c in keep:
        c["owner_kind"] = "MATERIAL"
        S2["anim"]["channels"].append(c)
    mut.append(("known-bad: MATERIAL-kind channels only for Line | Datum "
                "-> U2-03 fails typed evidence",
                row_fails("U2-03", ctx_of(S2=S2))))
    # look param owner_kind wrong -> material row fails
    S2 = copy.deepcopy(S)
    for q in S2["look"]["params"]:
        if q["owner"] == "Size | smaller":
            q["owner_kind"] = "OBJECT"
    mut.append(("known-bad: look owner_kind OBJECT -> U2-77 fails",
                row_fails("U2-77", ctx_of(S2=S2))))
    # dangling parent: named fail, not a crash
    S2 = copy.deepcopy(S)
    S2["layout"]["objects"]["Line | Datum"]["parent"] = "Fake | parent"
    mut.append(("known-bad: dangling parent of Line | Datum -> U2-03 "
                "fails by name", row_fails("U2-03", ctx_of(S2=S2))))
    # unclassified consumed spec file / unknown spec-dir file
    ctx0 = ctx_of()
    mut.append(("known-bad: unclassified consumed file -> G-SOURCES fails",
                bool(source_problems(ctx0, consumed=set(SOURCE_CLASS)
                                     | {"new_layer"}))))
    mut.append(("known-bad: unknown spec-dir file -> G-SOURCES fails",
                bool(source_problems(ctx0, spec_files=set(SOURCE_CLASS)
                                     | set(UNCONSUMED_DECLARED)
                                     | {"mystery"}))))
    # sign object removed from workshop census -> I02 fails
    libs2 = copy.deepcopy(libs)
    libs2["workshop"]["objects"] = [n for n in libs2["workshop"]["objects"]
                                   if n != "B007 | LANGUAGE MODELS"]
    mut.append(("known-bad: sign removed from workshop census -> I02 "
                "fails", item_fails("I02", ctx_of(libs2=libs2))))
    return mut


def main():
    inv, conf, S, census, libs, log = load()
    ctx = finish_ctx(make_ctx(S, census, libs, log))
    sha = hashlib.sha256(open(GEN, "rb").read()).hexdigest()
    items = map_items(inv, ctx)
    rows = map_rows(inv, ctx)
    allrows = items + rows
    sh = scalehide(ctx)
    g = global_checks(ctx, sh)
    mut = selftest(inv, S, census, libs, log)
    mapped = sum(1 for r in allrows if r["status"] == "mapped")
    result = dict(
        job="INV-U2-RECHECK-5", gen_blend="unit2-build/Picture-02-GEN.blend",
        gen_sha256=sha, rows_total=len(allrows), rows_mapped=mapped,
        items=len(items), animation_rows=len(rows),
        confirm_rows_present=conf["rows_present"],
        confirm_rows_total=conf["rows_total"],
        global_checks=[dict(check=t, ok=bool(ok)) for t, ok in g],
        selftest=[dict(check=t, ok=bool(ok)) for t, ok in mut],
        scalehide=sh, new_objects_in_gen=RIG_NEW, rows=allrows,
        owed="evaluated GEN dump re-confirmation: a dump of the current "
             "GEN exists (unit2-build/dump/gen.*) but the fade-driver "
             "defect means GEN is rebuilt and re-dumped; this spec + "
             "census + log re-list must re-confirm against the rebuilt "
             "GEN dump. Audio I25 flagged (0 strips, separate job).")
    ok_all = (mapped == len(allrows) and all(ok for _, ok in g)
              and all(ok for _, ok in mut))
    result["verdict"] = "PASS" if ok_all else "FAIL"
    with open(os.path.join(HERE, "RECHECK-GEN.json"), "w") as fh:
        json.dump(result, fh, indent=1)
    md = ["# Section Zero · Unit 2 · re-list against the generated file", "",
          "INV-U2-RECHECK-5 · target `unit2-build/Picture-02-GEN.blend` "
          "sha256 `%s…` · spec `unit2-build/spec` · old list "
          "INVENTORY-DRAFT (26 items + 105 animation rows, INV-U2-CONFIRM "
          "%d/%d)" % (sha[:12], conf["rows_present"], conf["rows_total"]),
          "",
          "**Rows:** %d. **Mapped:** %d. **Verdict:** %s."
          % (len(allrows), mapped, result["verdict"]),
          "",
          "Re-scoped after three shortcuts (REV-INV-U2-RECHECK-3), "
          "gate holes closed round 5 (REV-INV-U2-RECHECK-4): "
          "picture-changing sources derived mechanically from the spec "
          "files build_unit.py consumes (spec() literals + hide layer), "
          "each classified timed (anim/hide/look/camera/fades/dictionary "
          "controls/procedural reveal/desk-words glint) or declared "
          "static; timing holds check interior events AND non-constant "
          "segments/spans from every timed source (camera dolly, "
          "procedural reveal and desk-words glint segments included; "
          "hide is a step function, boundaries only). Per-row identity "
          "+ channel + time + "
          "presence: named objects with expected group visible in the "
          "row window, typed channel evidence (OBJECT channels, MATERIAL "
          "look params), ancestor evidence only for printed surfaces "
          "riding their card, exit shrink on all three indices, items "
          "name members with expected group per descendant and presence "
          "for every item (declared hidden exceptions: the 3 turning "
          "leaves). Census identity both ways; libraries by filepath; "
          "hide partition by identity.",
          "",
          "No Blender session was admitted for this job; evidence is "
          "the spec, plain-Python censuses of the GEN blend and its "
          "three linked libraries, and the GEN build log (BUILD SAVED "
          "2026-12-25 10:35 EST). An evaluated dump of the current GEN "
          "exists, but the fade-driver defect means GEN is rebuilt and "
          "re-dumped; that dump must re-confirm this list "
          "(REV-U1-CHECKS lesson). Audio I25 is flagged: 0 strips in "
          "GEN, separate audio job.",
          "", "## Global checks", ""]
    md += ["- %s %s" % ("PASS" if ok else "FAIL", t) for t, ok in g]
    md += ["", "## Self-test (known-bads on mutated inputs must fail)", ""]
    md += ["- %s %s" % ("PASS" if ok else "FAIL", t) for t, ok in mut]
    md += ["", "## NEW objects in GEN (declared rig helpers)", "",
           ", ".join(RIG_NEW), "", "## Every old row → GEN construction", "",
           "| ID | Kind | Thing | Old verdict | GEN construction | Status | GEN |",
           "|---|---|---|---|---|---|---|"]
    for r in allrows:
        md.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            r["id"], r["kind"], r["thing"].replace("|", "/"), r["old_verdict"],
            r["construction"].replace("|", "/"), r["status"], r["gen"]))
        for prob in r["problems"]:
            md.append("| | | PROBLEM: %s | | | | |" % prob.replace("|", "/"))
    with open(os.path.join(HERE, "RECHECK-GEN.md"), "w") as fh:
        fh.write("\n".join(md) + "\n")
    print("rows %d mapped %d verdict %s" % (len(allrows), mapped,
                                           result["verdict"]))
    for t, ok in g + mut:
        print(("PASS " if ok else "FAIL ") + t)
    for r in allrows:
        if r["problems"]:
            print("ROW FAIL", r["id"], r["problems"])
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Curated staging->live promotion gate (ESC-LIVE-PROMO-DIVERGE, row 31722).

DECISION (plans/hq/ALLOCATION.md ALLOC-LIVE-PROMO-0151): live
(muse/section-zero-polish) and staging (muse/sz-next) diverged by design
(live bd6daae vs staging c911876, 240 ahead/17 behind, base cc698c6,
measured 2026-12-14 00:12 EST): live root includes 19 fragments
(b001-005..b036-040 + unit-04..unit-14 audio-layer compartments),
staging 24 skeleton fragments; only 8 common and those differ.
Therefore NO merge, NO rebase, NO cherry-pick of staging commits onto
live, and NO fast-forward. Canonical structure = live unit compartments.
Until staging is rebuilt from live by content migration (main-owned),
the ONLY promotion route is a curated per-change live commit by main:
one change, named files, each built from the current live blob.

This tool is the executable gate for that route. It NEVER calls GitHub
and NEVER pushes: it validates a manifest and prints the exact curated
commit main may make. Main executes the push (phone/ear check first,
per house rules) only on a PASS here.

Manifest (JSON):
  {"change_id": "...", "base_live_sha": "<live head the change was built on>",
   "full_tree_validated": true,
   "validators": ["validate_compartments", "validate_scene"],
   "files": [{"path": "section-zero/muse-polish/<rel>",
              "base_blob_sha": "<live blob sha built from>",
              "local_file": "<path to new content>"}]}
A no-op manifest has "files": [] and must still name base_live_sha.

Refusals (exit 2): missing base_live_sha; full_tree_validated not true
(root + ALL fragments fetched/validated, blob API for >1MB, never
GraphQL text/contents for large files); duplicate/traversal paths;
missing base_blob_sha (built from unknown live state); new content
identical to base (spool==base claimed as a change); fragment-structure
change (adding/removing unit-*/skeleton fragment, or editing the root
include list) without "structure_decision": "<ALLOCATION entry id>". Structure = $include values,
top-level keys, beat ids, unit ids, compared base blob vs new content (M3 2026-12-20); a pure
asset path+sha swap inside a fragment is content, not structure. Optional per-file
"base_local_file" supplies the live base bytes (else the repo mirror, else fail closed).

LOAD GATE (ESC-B005-WAV-LIVE / RAVI_MISTAKES M-18, 2026-12-14): the live
film did not load 07:40-08:29 EST because word-anchored pulses went live
while live player.js had no word-anchor resolver, and no validator loads
the player. Every non-empty manifest must now name "load_tree": the local
`section-zero/muse-polish/system` directory exactly as live will be after
the change (live files + the changed files). The gate checks each changed
system/ file is present in load_tree with identical bytes, then runs
plans/context/scene_load.js (node: the player's own resolveIncludes +
resolveSequence + Scene constructor) on load_tree/compiler/v2/player.js +
load_tree/scenes/section-zero-b001-035.final.json. Load error -> REFUSED.

VERDICT GATE (R-PASS-CITES-FAIL, 2026-12-20): the 03:37 EST live publish went out while U4-UNIT-SR2 FAIL was
the recorded unit state. Every manifest that changes system/scenes/ must name "units": ["U4", ...] (every unit
whose picture the change touches). For each unit, every beat, SCENE and UNIT verdict's latest state must be PASS,
and a PASS that follows a FAIL must cite that FAIL and list fixed findings, with no waiver language
(video_build/tools/verdict_rules.py). Any FAIL / UNCITED / missing scene or unit verdict -> REFUSED.

STRETCH SCOPE (Hadi 2026-12-20 14:03, one stretch at a time; stretch 1 = B046-B050): a scene-changing
manifest may instead name "stretch": {"beats": ["B046",...,"B050"], "scenes": ["U4-SCENE","U5-SCENE"]}
(top-level "beats"/"scenes" also accepted). The gate then judges exactly those beats and scenes by the
same rule; beats/units outside the named scope are not consulted, so uncited B051-B056 cannot block a
stretch-1 publish. When "stretch" is present it is the scope and "units" is not consulted. The
whole-unit gate is unchanged for manifests that name units.

ASSET-REF GATE (M-LIVE-MISSING-ASSET, 2026-12-20 18:12): twice a publish switched a scene to an asset path it did
not ship (04:07 B079.3 caption; 17:25 U3 publish 191a5f968df pointed b021-025 j0019-runabout at
J0019-runabout-film.png + -shadow.png, live played U3 without the boat, hot-fixed c20698e83bb). The scene_load
test never fetches pictures, so it passed. Now `check` walks the root scene + its whole $include closure in
load_tree and resolves EVERY assets{id:{src}} entry; a src present in none of (load_tree, the manifest's files,
the live tree at base_live_sha in the repo mirror) -> REFUSED. Unreadable base tree -> fail closed.
`live_promote.py assetrefs <system_dir> [<live_sha>]` runs the same audit standalone (sparse JSON-only trees ok
with a sha).

REAL-PLAYER GATE: `live_promote.py playercheck <live_sha>` (run with ~/workspace/tools/venv-capture/bin/python,
under ~/workspace/section-zero/video_build/capture.lock, the shared lock) loads the public launcher pinned to that sha in headless Chromium and exits 2 if
window.museLive reports any missing (404), notLoaded or failedFetches > 0, or the player errors. Every live
publish runs it after the push; a non-zero exit means live is broken -> fix forward immediately.

Usage: live_promote.py check <manifest.json> | assetrefs <system_dir> [<live_sha>] | assetrefs-sha <live_sha> | playercheck <live_sha> [--frame <t> <out.png>] | --selftest
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request

FRAGMENT = re.compile(r"(unit-\d+|b\d{3}[a-z]?-\d{3}[a-z]?)\.json$")
ROOT = "section-zero-b001-035.final.json"
SHA = re.compile(r"^[0-9a-f]{7,40}$")

HERE = os.path.dirname(os.path.abspath(__file__))
SCENE_LOAD = os.path.join(HERE, "scene_load.js")
SYS_PREFIX = "section-zero/muse-polish/system/"
SCENES_PREFIX = SYS_PREFIX + "scenes/"
for _d in (os.path.join(HERE, "video_build", "tools"), os.path.expanduser("~/workspace/section-zero/video_build")):
    if os.path.isfile(os.path.join(_d, "verdict_rules.py")):
        sys.path.insert(0, _d); break
try:
    import verdict_rules
except ImportError:  # gate fails closed below
    verdict_rules = None


# STRUCTURE CHECK (M3, job-timing trial 2026-12-20): every edit to a fragment/root file used to be
# called a "structure change" needing structure_decision, so a one-asset swap (one asset src+sha
# inside b051-055.json) was refused although the include list was untouched. Now the gate compares
# the STRUCTURE of the live base blob and the new content: every "$include" value (in order), the
# top-level key set, the beat id sequence and the unit id sequence. Only a difference there (or an
# added/removed fragment, or a base that cannot be read) needs structure_decision. Content edits
# (assets, nodes, cameras, words) pass this check and still face every other gate (verdicts,
# stretch scope, player load, Hadi approval). Base bytes come from "base_local_file" (git blob sha
# must equal base_blob_sha) or the local repo mirror (git cat-file <base_blob_sha>); unreadable ->
# fail closed (treated as structure change).
MIRROR = os.environ.get("LP_MIRROR") or os.path.expanduser("~/workspace/section-zero/repo")


def structure_sig(d):
    inc = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "$include": inc.append(json.dumps(v, sort_keys=True))
                else: walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(d)
    ids = lambda key: [x.get("id") for x in (d.get(key) or []) if isinstance(x, dict) and "id" in x] \
        if isinstance(d.get(key), list) else []
    return {"includes": inc, "keys": sorted(d.keys()) if isinstance(d, dict) else [],
            "beats": ids("beats"), "units": ids("units")}


def base_bytes(f):
    want = str(f.get("base_blob_sha", ""))
    lf = f.get("base_local_file")
    if lf and os.path.isfile(lf):
        d = open(lf, "rb").read()
        return d if gsha(d).startswith(want) else None
    if SHA.match(want) and os.path.isdir(MIRROR):
        try:
            r = subprocess.run(["git", "-C", MIRROR, "cat-file", "blob", want], capture_output=True, timeout=60)
            if r.returncode == 0 and gsha(r.stdout).startswith(want): return r.stdout
        except Exception:
            return None
    return None


def new_bytes(f, tree=None):
    lf = f.get("local_file")
    if lf and os.path.isfile(lf): return open(lf, "rb").read()
    p = f.get("path", "")
    if tree and p.startswith(SYS_PREFIX):
        tf = os.path.join(tree, p[len(SYS_PREFIX):])
        if os.path.isfile(tf): return open(tf, "rb").read()
    return None


def structure_change(f, tree=None):
    """None if the file's structure is unchanged vs its live base, else the reason (str)."""
    b, n = base_bytes(f), new_bytes(f, tree)
    if b is None: return "base content unreadable (give base_local_file or fetch the mirror) - treated as structure change"
    if n is None: return "new content unreadable - treated as structure change"
    try: sb, sn = structure_sig(json.loads(b)), structure_sig(json.loads(n))
    except Exception as e: return f"not parseable JSON ({e.__class__.__name__}) - treated as structure change"
    diff = [k for k in sb if sb[k] != sn[k]]
    return ("structure differs: " + ",".join(diff)) if diff else None


def verdict_errors(m, vd=None, rl=None):
    files = m.get("files", [])
    if not any(f.get("path", "").startswith(SCENES_PREFIX) for f in files):
        return []
    if verdict_rules is None:
        return ["verdict_rules.py not found; verdict gate cannot run (fail closed)"]
    kw = {k: v for k, v in (("vd", vd), ("rl", rl)) if v}
    stretch = m.get("stretch")
    if stretch is None and m.get("beats"):
        stretch = {"beats": m.get("beats"), "scenes": m.get("scenes")}
    if stretch is not None:
        if not isinstance(stretch, dict) or not isinstance(stretch.get("beats"), list) \
                or not stretch["beats"]:
            return ['stretch scope must name "beats": ["B046", ...] (non-empty list); verdict gate is mandatory']
        scenes = stretch.get("scenes") or []
        if not isinstance(scenes, list):
            return ['stretch "scenes" must be a list like ["U4-SCENE", "U5-SCENE"]']
        return ["verdict: " + x for x in verdict_rules.stretch_refusals(stretch["beats"], scenes, **kw)]
    units = m.get("units")
    if not units:
        return ['scene change without "units" or "stretch" scope (every unit/beat whose picture it touches); '
                'verdict gate is mandatory']
    errs = []
    for u in units:
        errs += ["verdict: " + x for x in verdict_rules.unit_refusals(u, **kw)]
    return errs

def asset_ref_errors(tree, exists=None, root=ROOT):
    """Every assets{id:{src}} entry in the root scene + its $include closure must resolve (relative to scenes/,
    as the player's Scene.url does with the root scene URL as base). exists(rel_under_system) -> bool.
    Returns (errors, n_refs, n_files)."""
    S = os.path.join(tree, "scenes"); exists = exists or (lambda rel: os.path.isfile(os.path.join(tree, rel)))
    seen = {}; q = [root]; errs = []
    while q:
        r = q.pop()
        if r in seen: continue
        p = os.path.normpath(os.path.join(S, r))
        if not os.path.isfile(p):
            seen[r] = None; errs.append(f"$include target missing in load_tree: {r}"); continue
        try: seen[r] = d = json.load(open(p))
        except Exception as e:
            seen[r] = None; errs.append(f"{r}: unreadable JSON ({e})"); continue
        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "$include":
                        for ref in (v if isinstance(v, list) else [v]): q.append(str(ref).split("#")[0])
                    else: walk(v)
            elif isinstance(o, list):
                for x in o: walk(x)
        walk(d)
    n = 0
    for r, d in seen.items():
        if not d: continue
        def walk(o):
            nonlocal n
            if isinstance(o, dict):
                a = o.get("assets")
                if isinstance(a, dict):
                    for aid, ent in a.items():
                        if isinstance(ent, dict) and isinstance(ent.get("src"), str):
                            src = ent["src"].split("#")[0].split("?")[0]
                            if src.startswith(("http:", "https:", "data:", "//")): continue
                            n += 1
                            rel = os.path.normpath(os.path.join("scenes", src))
                            if rel.startswith(".."): errs.append(f"asset {aid} in {r}: {ent['src']} escapes system/"); continue
                            if not exists(rel): errs.append(f"asset {aid} in {r}: {ent['src']} not in publish tree")
                for k, v in o.items():
                    if not (k == "assets" and isinstance(v, dict)): walk(v)
            elif isinstance(o, list):
                for x in o: walk(x)
        walk(d)
    return errs, n, len(seen)

def live_tree_files(sha):
    """Set of paths under system/ in the live tree at sha (repo mirror), or None if unreadable."""
    try:
        r = subprocess.run(["git", "-C", MIRROR, "ls-tree", "-r", "--name-only", sha, SYS_PREFIX.rstrip("/")],
                           capture_output=True, text=True, timeout=120)
    except Exception:
        return None
    if r.returncode != 0: return None
    return {l[len(SYS_PREFIX):] for l in r.stdout.splitlines() if l.startswith(SYS_PREFIX)}

def publish_exists(tree, m):
    """exists() over load_tree + manifest files + live tree at base_live_sha. None if base unreadable."""
    live = live_tree_files(str(m.get("base_live_sha", "")))
    if live is None: return None
    pkg = {f.get("path", "")[len(SYS_PREFIX):] for f in m.get("files", []) if f.get("path", "").startswith(SYS_PREFIX)
           and not f.get("delete")}
    gone = {f.get("path", "")[len(SYS_PREFIX):] for f in m.get("files", []) if f.get("delete")}
    def ex(rel):
        if rel in gone: return False
        return rel in pkg or os.path.isfile(os.path.join(tree, rel)) or rel in live
    return ex

def load_test(tree):
    """Run the player's scene load on a local system/ tree. Returns (ok, line)."""
    player = os.path.join(tree, "compiler/v2/player.js")
    scene = os.path.join(tree, "scenes", ROOT)
    for f in (player, scene):
        if not os.path.isfile(f): return False, f"load_tree missing {f}"
    try:
        r = subprocess.run(["node", SCENE_LOAD, player, scene], capture_output=True, text=True, timeout=120)
    except Exception as e:
        return False, f"scene_load could not run: {e}"
    first = (r.stdout.strip().splitlines() or [r.stderr.strip()[:200]])[0]
    return r.returncode == 0 and first.startswith("OK"), first

def object_gate(tree, base_sha):
    """Object continuity (Hadi E13 2026-12-20 20:37): one identity per object, no stale baked copies, no swap at some
    references only. plans/core/checks/object_continuity.py; the tree is read with the live base as fallback for
    unchanged fragments, and the live base itself is the O4 comparison. Fail closed if the check cannot run."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core", "checks"))
        import object_continuity as oc
        new = oc.resolve(ROOT, oc.reader_tree(tree, base_sha))
        base = oc.resolve(ROOT, oc.reader_sha(base_sha))
        e, w = oc.check(new, base)
    except Exception as x:
        return [f"object-continuity gate could not run ({x}) - fail closed"], ""
    return ["object-continuity: " + x for x in e], f"object continuity PASS ({len(w)} inventory warnings)"

def structure_gate(tree, base_sha):
    """Structure (Hadi 2026-12-20 23:21/23:30: one file per unit, scenes + beats, same form for every unit).
    plans/core/checks/structure_gate.py in no-regress mode: the candidate tree may not make any rule (S1-S6) worse
    than the live base for the configured units (plans/context/structure.json gate_units). Fail closed."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core", "checks"))
        import structure_gate as sg
        cfg = sg.load_cfg()
        ok, line, new = sg.tree_check(os.path.join(tree, "scenes"), base_sha, sg.parse_units(cfg.get("gate_units", "1-4")), cfg)
    except Exception as x:
        return [f"structure gate could not run ({x}) - fail closed"], ""
    return ([] if ok else ["structure: " + line] + ["structure: " + json.dumps(f) for f in new[:10]]), line

DOUBLE_LOAD = os.path.join(HERE, "double_load.js")
def double_load_test(tree):
    """Resolve the root scene twice through the tree's player.js exactly as live.js does (resolve, JSON, resolve).
    E13 21:00: a single-resolve test passed while the live page threw on the second pass."""
    player = os.path.join(tree, "compiler/v2/player.js"); scene = os.path.join(tree, "scenes", ROOT)
    try:
        r = subprocess.run(["node", DOUBLE_LOAD, player, scene], capture_output=True, text=True, timeout=180)
    except Exception as e:
        return False, f"double_load could not run: {e}"
    line = (r.stdout.strip().splitlines() or [r.stderr.strip()[:200]])[0]
    return r.returncode == 0 and line.startswith("OK"), line

def gsha(data): return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

def check(m):
    errs = []
    if not SHA.match(str(m.get("base_live_sha", ""))):
        errs.append("missing/invalid base_live_sha (live head built on)")
    if m.get("full_tree_validated") is not True:
        errs.append("full_tree_validated != true (root+all fragments, blob API >1MB)")
    if not m.get("change_id"):
        errs.append("missing change_id")
    seen = set()
    for f in m.get("files", []):
        p = f.get("path", "")
        if p in seen: errs.append(f"duplicate path {p}")
        seen.add(p)
        if ".." in p.split("/") or p.startswith("/") or not p.startswith("section-zero/muse-polish/"):
            errs.append(f"path outside live subtree: {p}")
        if not SHA.match(str(f.get("base_blob_sha", ""))):
            errs.append(f"{p}: missing base_blob_sha (unknown live base)")
        if (FRAGMENT.search(p) or p.endswith(ROOT)) and not m.get("structure_decision"):
            why = structure_change(f, m.get("load_tree"))
            if why: errs.append(f"{p}: fragment/root structure change needs structure_decision ({why})")
        lf = f.get("local_file")
        if lf:
            if not os.path.isfile(lf):
                errs.append(f"{p}: local_file not found {lf}")
            elif gsha(open(lf, "rb").read()) == f.get("base_blob_sha"):
                errs.append(f"{p}: spool==base, no-op claimed as change")
        elif f.get("new_blob_sha") and f["new_blob_sha"] == f.get("base_blob_sha"):
            errs.append(f"{p}: new==base, no-op claimed as change")
    errs += verdict_errors(m, m.get("_vd"), m.get("_rl"))
    files = m.get("files", [])
    if files and not errs:
        tree = m.get("load_tree")
        if not tree or not os.path.isdir(tree):
            errs.append("missing load_tree (local system/ dir as live will be after the change); player load test is mandatory")
        else:
            for f in files:
                p = f.get("path", "")
                if not p.startswith(SYS_PREFIX): continue
                tf = os.path.join(tree, p[len(SYS_PREFIX):])
                if not os.path.isfile(tf):
                    errs.append(f"{p}: not in load_tree"); continue
                td = open(tf, "rb").read()
                if f.get("local_file") and os.path.isfile(f["local_file"]):
                    if td != open(f["local_file"], "rb").read():
                        errs.append(f"{p}: load_tree copy differs from local_file (tested tree is not the pushed tree)")
                elif f.get("new_blob_sha") and gsha(td) != f["new_blob_sha"]:
                    errs.append(f"{p}: load_tree copy != new_blob_sha")
            if not errs:
                ex = m.get("_exists") or publish_exists(tree, m)
                if ex is None:
                    errs.append(f"asset-ref gate: live tree at base_live_sha {m.get('base_live_sha')} unreadable in mirror "
                                f"{MIRROR} (git fetch it) - fail closed")
                else:
                    aerr, an, af = asset_ref_errors(tree, ex)
                    if aerr: errs += ["asset-ref: " + e for e in aerr[:25]] + ([f"asset-ref: +{len(aerr)-25} more"] if len(aerr) > 25 else [])
                    else: m["_assetref_line"] = f"{an} asset refs in {af} scene files all present"
            if not errs:
                oerr, oline = object_gate(tree, str(m.get("base_live_sha", "")))
                if oerr: errs += oerr
                else: m["_object_line"] = oline
            if not errs:   # structure no-regress vs live base (one file per unit; plans/core/checks/structure_gate.py)
                serr, sline = (m.get("_structure") or structure_gate)(tree, str(m.get("base_live_sha", "")))
                if serr: errs += serr
                else: m["_structure_line"] = sline
            if not errs:
                ok, line = load_test(tree)
                if not ok: errs.append("player scene load FAILED: " + line)
                else: m["_load_line"] = line
            if not errs:   # both loader paths: live.js resolves, then load() resolves the resolved JSON again (E13)
                ok, line = double_load_test(tree)
                if not ok: errs.append("double-load (live.js path) FAILED: " + line)
                else: m["_double_line"] = line
            if not errs:   # HARD GATE (Hadi 2026-12-20 21:00): the real page at the candidate sha, cold + one reload
                cs = str(m.get("candidate_sha", ""))
                if not SHA.match(cs):
                    errs.append("missing candidate_sha: create the commit (no ref update), then the real-browser startup "
                                "check runs on it; publish = PATCH the ref to exactly that sha")
                else:
                    rc = (m.get("_playercheck") or playercheck)(cs)
                    if rc != 0: errs.append(f"real-browser startup check REFUSED at candidate {cs[:11]} (cold load + reload)")
                    else: m["_browser_line"] = f"real browser PASS at {cs[:11]} (cold + reload, 0 missing, no startup error)"
    return errs

def run(m):
    errs = check(m)
    if errs:
        print("REFUSED " + str(m.get("change_id")) + ": " + "; ".join(errs)); return 2
    n = len(m.get("files", []))
    print(f"PASS {m['change_id']}: curated live commit allowed for main, "
          f"{n} file(s) on base {m['base_live_sha']}, full-tree validated; "
          f"player load: {m.get('_load_line', 'n/a (no-op)')}; asset refs: {m.get('_assetref_line', 'n/a')}; {m.get('_object_line', 'object continuity n/a')}; {m.get('_structure_line', 'structure n/a')}; {m.get('_double_line', 'double-load n/a')}; {m.get('_browser_line', 'real browser n/a')}; "
          f"no merge/rebase/cherry-pick")
    return 0

def selftest():
    base = {"change_id": "t", "base_live_sha": "bd6daae", "full_tree_validated": True, "files": []}
    cases = [("noop passes", dict(base), 0)]
    with tempfile.NamedTemporaryFile("wb", delete=False) as fh:
        fh.write(b"new tool content\n"); tmp = fh.name
    fx = os.environ.get("SCENE_LOAD_FIXTURE", os.path.expanduser(
        "~/workspace/section-zero/polish/work/ag46314-live/system"))
    have_fx = os.path.isfile(os.path.join(fx, "scenes", ROOT))
    T = tempfile.mkdtemp(prefix="lp_load_")
    if have_fx:
        os.makedirs(os.path.join(T, "compiler/v2")); os.makedirs(os.path.join(T, "scenes"))
        shutil.copy(os.path.join(fx, "compiler/v2/player.js"), os.path.join(T, "compiler/v2/player.js"))
        shutil.copy(os.path.join(fx, "scenes", ROOT), os.path.join(T, "scenes", ROOT))
        shutil.copytree(os.path.join(fx, "scenes/section-zero"), os.path.join(T, "scenes/section-zero"))
    good = dict(base, load_tree=T, _exists=lambda rel: True, candidate_sha="c" * 40, _playercheck=lambda s: 0,
                _structure=lambda t, b: ([], "structure stub (own selftest: structure_gate.py --selftest)"), files=[{"path": "section-zero/muse-polish/tools/music_fill.py",
                              "base_blob_sha": "a" * 40, "local_file": tmp}])
    if have_fx:
        cases.append(("curated tool file + current live tree loads -> passes", good, 0))
        cases.append(("no load_tree -> refused", dict(good, load_tree=None), 2))
        cases.append(("no candidate_sha (real-browser gate cannot run) -> refused", dict(good, candidate_sha=""), 2))
        cases.append(("real browser refuses the candidate (startup throw / missing) -> refused", dict(good, _playercheck=lambda s: 2), 2))
        cases.append(("structure gate: a rule got worse vs live base -> refused",
                      dict(good, _structure=lambda t, b: (["structure: structure_gate no-regress FAIL S2 49->50"], "")), 2))
    bad = [
        ("no base_live_sha", dict(base, base_live_sha="")),
        ("not full-tree validated", dict(base, full_tree_validated=False)),
        ("fragment structure w/o decision", dict(base, files=[{
            "path": "section-zero/muse-polish/system/scenes/section-zero/unit-04.json",
            "base_blob_sha": "a" * 40, "new_blob_sha": "b" * 40}])),
        ("missing base_blob_sha", dict(base, files=[{
            "path": "section-zero/muse-polish/tools/x.py", "new_blob_sha": "b" * 40}])),
        ("spool==base", dict(base, files=[{
            "path": "section-zero/muse-polish/tools/x.py",
            "base_blob_sha": gsha(b"new tool content\n"), "local_file": tmp}])),
        ("traversal", dict(base, files=[{
            "path": "section-zero/muse-polish/../secret", "base_blob_sha": "a" * 40}])),
    ]
    cases += [(name, m, 2) for name, m in bad]
    if have_fx:
        # planted: unresolved word-anchor cue (pulse points at a word id not in its beat table)
        B = tempfile.mkdtemp(prefix="lp_bad_"); shutil.rmtree(B); shutil.copytree(T, B)
        frag = os.path.join(B, "scenes/section-zero/b036-040.json")
        txt = open(frag).read()
        assert '"word_id": "B038.w12"' in txt, "fixture changed: B038.w12 anchor missing"
        open(frag, "w").write(txt.replace('"word_id": "B038.w12"', '"word_id": "B038.w99"'))
        cases.append(("planted unresolved word-anchor cue -> refused", dict(good, load_tree=B), 2))
        old = os.path.expanduser("~/workspace/section-zero/polish/work/ag46274-live/system/compiler/v2/player.js")
        if os.path.isfile(old) and gsha(open(old, "rb").read()).startswith("0f3aff83"):
            C = tempfile.mkdtemp(prefix="lp_old_"); shutil.rmtree(C); shutil.copytree(T, C)
            shutil.copy(old, os.path.join(C, "compiler/v2/player.js"))
            cases.append(("planted 07:40 state: player without word-anchor resolver -> refused", dict(good, load_tree=C), 2))
        # planted asset-ref cases (M-LIVE-MISSING-ASSET 18:12): every src present -> clear; one referenced asset
        # absent from load_tree + package + live tree -> refused, naming it
        allsrc = []
        def _ex_all(rel): allsrc.append(rel); return True
        asset_ref_errors(T, _ex_all)
        drop = allsrc[len(allsrc) // 2] if allsrc else None
        cases.append(("asset-ref: all referenced assets present -> passes", dict(good, _exists=lambda rel: True), 0))
        if drop:
            ae = check(dict(good, _exists=lambda rel, d=drop: rel != drop))
            c = any("asset-ref" in e and drop.split("/")[-1] in e for e in ae)
            print(f"{'ok' if c else 'FAIL'}: planted one referenced asset removed ({drop}) -> refused naming it"); ok_ar = c
        else:
            print("FAIL: fixture has no asset refs"); ok_ar = False
        cases.append(("asset-ref: base live tree unreadable -> fail closed",
                      dict(good, _exists=None, base_live_sha="0" * 40), 2))
    else:
        ok_ar = True
        print("WARN: no scene_load fixture tree at", fx, "- load cases skipped (set SCENE_LOAD_FIXTURE)")
    # real regression (when the mirror has them): U3 publish 191a5f968df lacked the runabout PNGs; hotfix c20698e83bb
    for sha, want in (("191a5f968df", 2), ("c20698e83bb", 0)):
        res = assetrefs_sha(sha)
        if res is None:
            print(f"WARN: mirror lacks {sha}; real regression case skipped"); continue
        e, n, f = res
        c = len(e) == want and (want == 0 or all("J0019-runabout-film" in x for x in e))
        print(f"{'ok' if c else 'FAIL'}: real tree {sha}: {len(e)} missing of {n} refs (want {want}) {e[:2]}"); ok_ar &= c
    # real regression E13 (2026-12-20 21:00): live 37bc648 threw on the live.js second resolve; 8a7fa72 starts
    for sha, want in (("37bc64898b2", False), ("8a7fa7238b1", True)):
        D = tempfile.mkdtemp(prefix="lp_dl_", dir=os.path.expanduser("~/workspace/scratch"))
        try:
            ls = subprocess.run(["git", "-C", MIRROR, "ls-tree", "-r", "--name-only", sha, SYS_PREFIX + "scenes", SYS_PREFIX + "compiler/v2/player.js"],
                                capture_output=True, text=True)
            fl = [f for f in ls.stdout.split() if f.endswith((".json", ".js")) and "/assets/" not in f]
            a = subprocess.run(["git", "-C", MIRROR, "archive", sha] + fl, capture_output=True) if ls.returncode == 0 and fl else None
            if not a or a.returncode != 0:
                print(f"WARN: mirror lacks {sha}; double-load regression skipped"); continue
            subprocess.run(["tar", "-x", "-C", D], input=a.stdout, check=True)
            okd, line = double_load_test(os.path.join(D, SYS_PREFIX))
            c = okd == want and (want or "has both" in line)
            print(f"{'ok' if c else 'FAIL'}: real tree {sha} double-load (live.js path) -> {line[:120]} (want {'OK' if want else 'FAIL'})"); ok_ar &= c
        finally:
            shutil.rmtree(D, ignore_errors=True)
    # planted verdict cases (U4-UNIT-SR2, 03:37 publish): scene change for a unit whose latest UNIT verdict is FAIL
    V = tempfile.mkdtemp(prefix="lp_vd_"); R = tempfile.mkdtemp(prefix="lp_rl_")
    open(os.path.join(V, "U4-UNIT-SR2.md"), "w").write(
        "# Verdict U4-UNIT-SR2 \u2014 FAIL (U4-S3 / B043 colour only)\n- reviewed_at: 2026-12-19 22:25 EST\n")
    open(os.path.join(V, "U4-SCENE-SR3.md"), "w").write(
        "# Verdict U4-SCENE-SR3 \u2014 PASS\n- reviewed_at: 2026-12-19 23:00 EST\n")
    scn = dict(base, files=[{"path": SCENES_PREFIX + "section-zero/b041-045-tool.json", "base_blob_sha": "a" * 40,
                             "local_file": tmp}], _vd=V + "/", _rl=R + "/")
    vcases = [("scene change without units -> refused", bool(check(dict(scn)))),
              ("planted U4-UNIT-SR2 FAIL latest -> refused", any("U4-UNIT-SR2" in e and "FAIL" in e for e in check(dict(scn, units=["U4"]))))]
    open(os.path.join(V, "U4-UNIT-SR3.md"), "w").write(
        "# Verdict U4-UNIT-SR3 \u2014 PASS (2026-12-19 23:00 EST)\n- precedent: as U3 under current precedent\n")
    vcases.append(("U4-UNIT-SR3 PASS waiving under precedent -> refused", any("UNCITED" in e for e in check(dict(scn, units=["U4"])))))
    open(os.path.join(V, "U4-UNIT-SR3.md"), "w").write(
        "# Verdict U4-UNIT-SR3 \u2014 PASS\n- verdict_id: U4-UNIT-SR3 (supersedes U4-UNIT-SR2 FAIL)\n"
        "- reviewed_at: 2026-12-19 23:00 EST\n- fix reviewed: FIX-B043-HOUSEBOAT\n")
    ve = verdict_errors(dict(scn, units=["U4"]), V + "/", R + "/")
    print(f"{'ok' if not ve else 'FAIL'}: U4-UNIT-SR3 PASS citing SR2 + fix -> verdict gate clear {ve}")
    ok = not ve and ok_ar
    # planted stretch cases (Hadi 2026-12-20 14:03, stretch 1 = B046-B050): named
    # beats judged exactly; uncited unnamed B051 must not block; named FAIL /
    # uncited / missing named beat refuses. Whole-unit gate unchanged above.
    def wv(name, text):
        open(os.path.join(V, name), "w").write(text)
    wv("U4-B046-R14.md", "# Verdict U4-B046-HADI \u2014 FAIL\n- reviewed_at: 2026-12-20 13:59 EST\n")
    wv("U4-B046-R15.md", "# Verdict U4-B046-R15 \u2014 PASS\n- reviewed_at: 2026-12-20 18:00 EST\n"
       "- supersedes U4-B046-HADI FAIL\n- fixed_findings: one continuous zoom\n")
    wv("U4-B047-R14.md", "# Verdict U4-B047-HADI \u2014 FAIL\n- reviewed_at: 2026-12-20 13:59 EST\n")
    wv("U4-B048-R18.md", "# Verdict U4-B048-HADI \u2014 FAIL\n- reviewed_at: 2026-12-20 13:59 EST\n")
    wv("U4-B048-R19.md", "# Verdict U4-B048-R19 \u2014 PASS\n- reviewed_at: 2026-12-20 18:00 EST\n- looks smooth\n")
    wv("U5-B049-R3.md", "# Verdict U5-B049-R3 \u2014 PASS\n- reviewed_at: 2026-12-20 18:00 EST\n")
    wv("U5-B050-R3.md", "# Verdict U5-B050-R3 \u2014 PASS\n- reviewed_at: 2026-12-20 18:00 EST\n")
    wv("U5-B051-R2.md", "# Verdict U5-B051 \u2014 PASS\n- reviewed_at: 2026-12-19 21:33 EST\n"
       "- structural note, not a beat-picture fail\n")
    s1 = {"beats": ["B046", "B049", "B050"], "scenes": ["U4-SCENE"]}
    se = verdict_errors(dict(scn, stretch=s1), V + "/", R + "/")
    vcases += [
        ("stretch named beats PASS citing FAIL + scene PASS -> clear (uncited unnamed B051 ignored)", not se),
        ("stretch named beat latest FAIL -> refused",
         any("B047: FAIL" in e for e in verdict_errors(dict(scn, stretch={"beats": ["B046", "B047"]}), V + "/", R + "/"))),
        ("stretch named beat uncited PASS -> refused",
         any("B048: UNCITED" in e for e in verdict_errors(dict(scn, stretch={"beats": ["B048"]}), V + "/", R + "/"))),
        ("stretch named beat missing verdict -> refused",
         any("B099: NONE" in e for e in verdict_errors(dict(scn, stretch={"beats": ["B099"]}), V + "/", R + "/"))),
        ("stretch empty beats -> refused",
         bool(verdict_errors(dict(scn, stretch={"beats": []}), V + "/", R + "/"))),
        ("top-level beats/scenes stretch form -> clear",
         not verdict_errors(dict(scn, beats=["B046", "B049", "B050"], scenes=["U4-SCENE"]), V + "/", R + "/")),
    ]
    # planted structure cases (M3 2026-12-20): one-asset swap inside a fragment is content, not structure
    SD = tempfile.mkdtemp(prefix="lp_struct_")
    def wj(name, obj):
        fp = os.path.join(SD, name); open(fp, "w").write(json.dumps(obj, indent=1)); return fp
    fb = {"beats": [{"id": "B055", "visual": {"nodes": [{"id": "n1", "asset": "yacht"}]}}],
          "assets": {"yacht": {"src": "assets/u05/yacht.png", "sha256": "1" * 64}}, "nodes": {}}
    fsw = json.loads(json.dumps(fb)); fsw["assets"]["yacht"] = {"src": "assets/u05/sloop.png", "sha256": "2" * 64}
    fadd = json.loads(json.dumps(fb)); fadd["beats"].append({"id": "B055.1"})
    rb = {"beats": [{"$include": "section-zero/b051-055.json#/beats"}], "assets": {"$include": ["section-zero/b051-055.json#/assets"]}}
    rinc = {"beats": [{"$include": "section-zero/b051-055.json#/beats"}, {"$include": "section-zero/b056-060.json#/beats"}],
            "assets": {"$include": ["section-zero/b051-055.json#/assets"]}}
    pb, ps, pa = wj("b.json", fb), wj("sw.json", fsw), wj("add.json", fadd)
    prb, pri = wj("rb.json", rb), wj("ri.json", rinc)
    FP = SCENES_PREFIX + "section-zero/b051-055.json"; RP = SCENES_PREFIX + ROOT
    def fe(base_f, new_f, path=FP, bsha=None):
        return {"path": path, "base_blob_sha": bsha or gsha(open(base_f, "rb").read()),
                "base_local_file": base_f, "local_file": new_f}
    sm = lambda f: [e for e in check(dict(base, files=[f])) if "structure" in e]
    vcases += [
        ("one-asset path+sha swap inside fragment -> no structure refusal", not sm(fe(pb, ps))),
        ("beat added to fragment -> structure refusal", any("beats" in e for e in sm(fe(pb, pa)))),
        ("root include list changed -> structure refusal", any("includes" in e for e in sm(fe(prb, pri, RP)))),
        ("root edit with same includes -> no structure refusal", not sm(fe(prb, prb, RP))),
        ("base_local_file not matching base_blob_sha -> fail closed", bool(sm(fe(pb, ps, bsha="c" * 40)))),
        ("asset swap still faces verdict gate (no units/stretch -> refused)",
         any("verdict gate is mandatory" in e for e in check(dict(base, files=[fe(pb, ps)])))),
        ("structure change WITH structure_decision -> no structure refusal",
         not [e for e in check(dict(base, structure_decision="ALLOC-TEST", files=[fe(pb, pa)])) if "structure" in e]),
    ]
    for name, c in vcases:
        print(f"{'ok' if c else 'FAIL'}: {name}"); ok &= c
    for name, m, want in cases:
        got = 2 if check(m) else 0
        print(f"{'ok' if got == want else 'FAIL'}: {name} -> exit {got} (want {want})")
        ok &= got == want
    # dry-run the no-op route end to end
    ok &= run(dict(base, change_id="noop-dryrun")) == 0
    print("SELFTEST", "PASS" if ok else "FAIL", f"{len(cases)+len(vcases)+2} cases")
    return 0 if ok else 1

def assetrefs_sha(sha):
    """Asset-ref audit of the live tree at sha straight from the mirror (JSON extracted to a scratch dir, file
    existence from git ls-tree; no asset bytes copied). Returns (errs, n_refs, n_files) or None."""
    files = live_tree_files(sha)
    if files is None: return None
    D = tempfile.mkdtemp(prefix="lp_ar_", dir=os.path.expanduser("~/workspace/scratch"))
    try:
        js = [SYS_PREFIX + f for f in files if f.startswith("scenes/") and f.endswith(".json") and "/assets/" not in f]
        a = subprocess.run(["git", "-C", MIRROR, "archive", sha] + js, capture_output=True, timeout=300)
        if a.returncode != 0: return None
        subprocess.run(["tar", "-x", "-C", D], input=a.stdout, check=True)
        return asset_ref_errors(os.path.join(D, SYS_PREFIX), lambda rel: rel in files)
    finally:
        shutil.rmtree(D, ignore_errors=True)

_BLOBMAPS = {}
def _blob_key(u):
    import urllib.parse
    """raw.githubusercontent.com/<owner>/<repo>/<sha>/<path> -> 'blob-<git blob id>' from the mirror, else None."""
    try:
        m = re.match(r"https://raw\.githubusercontent\.com/[^/]+/[^/]+/([0-9a-f]{40})/([^?#]+)", u)
        if not m: return None
        sha, path = m.group(1), urllib.parse.unquote(m.group(2))
        if sha not in _BLOBMAPS:
            out = subprocess.run(["git", "-C", MIRROR, "ls-tree", "-r", sha], capture_output=True, text=True).stdout
            mp = {}
            for line in out.splitlines():
                meta, _, pth = line.partition("\t")
                parts = meta.split()
                if len(parts) == 3: mp[pth] = parts[2]
            _BLOBMAPS[sha] = mp
        b = _BLOBMAPS[sha].get(path)
        return ("blob-" + b) if b else None
    except Exception:
        return None

def fetch_retry(u, accept="*/*", tries=3, timeout=20):
    """Gate proxy fetch. 3 tries, 20 s per socket op: the egress proxy sometimes truncates a body (IncompleteRead
    06:18 on the launcher) or stalls, and one failed fetch of the 2.9 MB root scene made the gate refuse OBJ-0
    at 06:31 with its own 599. HTTP errors pass through (a real 404 must stay a 404); transport failures retry.
    Returns (body, status, content_type|None). Raises the last transport error; the caller marks it infra.
    Planted test: scratch/u1u4lock/train/test_fetch599.py"""
    for i in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Accept": accept}),
                                       timeout=timeout)
            return r.read(), r.status, r.headers.get("content-type")
        except urllib.error.HTTPError:
            raise
        except Exception:
            if i == tries - 1: raise
            time.sleep(1 + i)

LAST_INFRA = False
LAUNCHER = os.path.expanduser('~/workspace/scratch/livepub4/launcher.html')
def playercheck(sha, timeout_s=900, frame=None, reload=True):
    """Real player on the public launcher pinned to sha; 0 only if museLive.ready with 0 missing/notLoaded/failed.
    frame=(t, out.png) also captures the stage at t. Takes the shared capture lock."""
    global LAST_INFRA; LAST_INFRA = False
    import fcntl, time, urllib.request, urllib.error
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("REFUSED playercheck: playwright missing - run with ~/workspace/tools/venv-capture/bin/python"); return 2
    full = subprocess.run(["git", "-C", MIRROR, "rev-parse", sha], capture_output=True, text=True).stdout.strip()
    if SHA.match(full or ""): sha = full
    # Pass memo (gatespeed 2026-12-20 22:58): a sha-pinned load is immutable, yet after each publish 5 workers ran a full
    # cold+reload playercheck of the SAME live sha just to grab one frame each (10 x ~2400-request loads on 1.5 CPUs ->
    # load 17-30; one cached cold load measured 49 s at load 2.5 vs 250 s at load 17-30). Once a sha has PASSED cold+reload
    # (<1 h), a repeat check returns that PASS without Chromium and a frame grab does one load (no reload). Gates on a new
    # candidate sha are unchanged (no memo yet). Kill switch: LP_NO_PASSMEMO=1.
    _memo = os.path.join(os.path.expanduser("~/workspace/scratch/livepub4/pubcache"), "passed-%s.json" % sha)
    if SHA.match(sha) and len(sha) == 40 and not os.environ.get("LP_NO_PASSMEMO") and os.path.isfile(_memo) \
            and time.time() - os.path.getmtime(_memo) < 3600:
        if not frame:
            print("PASS playercheck (memo, cold+reload proven %ds ago) %s" % (time.time() - os.path.getmtime(_memo),
                  open(_memo).read().strip()[:300])); return 0
        reload = False
    # N capture slots (capture_slots.py; slot 1 = the old capture.lock path). frames_dir lets capwatch.py kill a stalled holder.
    sys.path.insert(0, os.path.expanduser("~/workspace/section-zero/video_build")); import capture_slots
    _slot = capture_slots.acquire(f"playercheck {sha[:11]}")   # no frames_dir: frames come only after load, capwatch uses the CPU rule
    lk = _slot.fd
    try:
        fails = []; errs = []; nreq = [0]; INFRA_599 = []
        CACHE = os.path.expanduser("~/workspace/scratch/livepub4/pubcache"); os.makedirs(CACHE, exist_ok=True)
        def proxy(route):  # the sandboxed Chromium has no network of its own; fetch on its behalf.
            # Sha-pinned raw URLs are immutable, so they are disk-cached: an uncached public load of ~2300
            # assets through this proxy did not finish in 23 min (2026-12-20), cached it is ~1-2 min.
            u = route.request.url; nreq[0] += 1
            _tr = os.environ.get('LP_TRACE'); _t0 = time.time()
            if _tr: print(f"route {nreq[0]} start {u[:140]}", flush=True)
            if not u.startswith("http"): return route.continue_()
            key = os.path.join(CACHE, hashlib.sha1(u.encode()).hexdigest())
            bk = _blob_key(u)   # content-addressed: a new candidate sha reuses every unchanged file (5-min edits, Hadi 21:18)
            if bk:
                key = os.path.join(CACHE, bk)
            cacheable = "raw.githubusercontent.com" in u
            launcher = u.startswith("https://hadi-nayebi.github.io/section-zero/")
            # 2026-12-21 01:16 EST: the dead starts were this launcher fetch, not the browser. Measured: route 1
            # started and never fulfilled (both pages, 3 runs) while curl got the same URL in 0.23 s and urllib in
            # 0.18 s; every fetch goes through the shared egress proxy, which intermittently stalls one CONNECT for
            # minutes. The launcher is static (the sha is in the query and only read by the page), so serve the
            # local copy and refresh it in a thread; the gate then depends on raw.githubusercontent assets only.
            lkey = os.path.join(CACHE, 'pages-' + hashlib.sha1(u.split('?')[0].encode()).hexdigest()) if launcher else None
            if launcher and os.path.isfile(lkey):
                ct = ('text/html' if '?' in u else 'application/javascript' if u.endswith('.js') else
                      'application/json' if u.endswith('.json') else 'application/octet-stream')
                route.fulfill(status=200, body=open(lkey, "rb").read(),
                              headers={"content-type": ct, "access-control-allow-origin": "*"})
                if _tr: print(f"route {nreq[0]} pages-host from local copy {time.time() - _t0:.1f}s", flush=True)
                return
            h = {"access-control-allow-origin": "*"}
            if u.split("?")[0].endswith(".json"): h["content-type"] = "application/json"
            elif u.split("?")[0].lower().endswith(".svg"): h["content-type"] = "image/svg+xml"   # cached hits carry no headers;
            # an SVG served without its type does not decode (crt-llm notLoaded on a cached reload, E13 21:30)
            try:
                if cacheable and os.path.isfile(key):
                    body, st = open(key, "rb").read(), 200
                else:
                    body, st, _ct = fetch_retry(u, route.request.headers.get("accept", "*/*"))
                    if _ct: h["content-type"] = _ct
                    if cacheable and st == 200: open(key, "wb").write(body)
                if launcher and st == 200:
                    try: open(lkey, "wb").write(body)
                    except OSError: pass
                route.fulfill(status=st, body=body, headers=h)
                if _tr: print(f"route {nreq[0]} fulfilled {st} {time.time() - _t0:.1f}s", flush=True)
            except urllib.error.HTTPError as e:
                route.fulfill(status=e.code, body=e.read() or b"", headers=h)
            except Exception as e:
                INFRA_599.append(u); route.fulfill(status=599, body=str(e))
        try:
            with sync_playwright() as pw:
                b = pw.chromium.launch(executable_path="/opt/hatch/bin/hatch-chromium-sandbox",
                                       args=["--no-sandbox", "--disable-dev-shm-usage"])
                p = b.new_context(viewport={"width": 1280, "height": 720}).new_page()
                p.route("**/*", proxy)
                p.on("response", lambda r: fails.append(f"{r.status} {r.url}") if r.status >= 400 else None)
                p.on("pageerror", lambda e: errs.append(str(e)))
                p.goto(f"https://hadi-nayebi.github.io/section-zero/?sha={sha}", timeout=300000, wait_until="commit")
                deadline = time.time() + timeout_s
                # 2026-12-21 01:05 EST: a dead first load (page committed, renderer idle, requests stuck at 1) waited the
                # full 600 s twice (04:54 U4-E10-GRID, 05:58 OBJ-0). A healthy load issues >1 request within seconds, so
                # after 60 s at <=1 request open a fresh page once; a second dead start refuses at once (rc 2, train re-queues).
                t_goto = time.time(); renav = False; nbase = [nreq[0]]
                while True:
                    st = p.evaluate("(() => { const s = window.museLive || {}; return {ready: !!s.ready,"
                                    " err: window.museError ? String(window.museError) : null, assets: s.assets}; })()")
                    print(f"playercheck poll: requests {nreq[0]} ready {st['ready']} assets {st['assets']}", flush=True)
                    if st["ready"] or st["err"]: break
                    if not renav and nreq[0] - nbase[0] <= 1 and time.time() - t_goto > 60:
                        renav = True; print("playercheck: dead start (<=1 request after 60 s), re-navigating once", flush=True)
                        try: p.close()
                        except Exception: pass
                        p = b.new_context(viewport={"width": 1280, "height": 720}).new_page()   # fresh renderer, not the hung one
                        p.route("**/*", proxy)
                        p.on("response", lambda r: fails.append(f"{r.status} {r.url}") if r.status >= 400 else None)
                        p.on("pageerror", lambda e: errs.append(str(e)))
                        p.goto(f"https://hadi-nayebi.github.io/section-zero/?sha={sha}", timeout=90000, wait_until="commit")
                        t_goto = time.time(); nbase[0] = nreq[0]; continue
                    if renav and nreq[0] - nbase[0] <= 1 and time.time() - t_goto > 60:
                        raise TimeoutError(f"dead start twice (<=1 request 60 s after each navigation)")
                    if time.time() > deadline:
                        raise TimeoutError(f"player not ready in {timeout_s}s ({nreq[0]} requests)")
                    p.wait_for_timeout(2000)
                def startup_text():
                    return p.evaluate("(() => { const t = (document.body && document.body.innerText) || ''; const m = t.match(/could not start[^\\n]*/i); return m ? m[0] : null; })()")
                st0 = startup_text()
                if st0: errs.append("startup: " + st0)
                if reload and not st["err"] and not st0:   # Hadi reloads: the second load must start too (E13 21:00)
                    p.reload(timeout=300000, wait_until="commit")
                    deadline = time.time() + timeout_s
                    while True:
                        st = p.evaluate("(() => { const s = window.museLive || {}; return {ready: !!s.ready,"
                                        " err: window.museError ? String(window.museError) : null, assets: s.assets}; })()")
                        print(f"playercheck reload poll: ready {st['ready']} assets {st['assets']}", flush=True)
                        if st["ready"] or st["err"]: break
                        if time.time() > deadline:
                            raise TimeoutError(f"player not ready after reload in {timeout_s}s")
                        p.wait_for_timeout(2000)
                    st1 = startup_text()
                    if st1: errs.append("startup after reload: " + st1)
                if frame:
                    t, out = frame
                    p.evaluate('window.museLive.dismiss && window.museLive.dismiss()'); p.wait_for_timeout(800)
                    p.evaluate(f'window.museLive.seek({t}, false)')
                    p.evaluate("(() => { const s = document.createElement('style');"
                               " s.textContent = 'body *{visibility:hidden !important} #stage, #stage *{visibility:visible !important}"
                               " #ml-ab, #ml-ab *, #ml-altc, #ml-altc *{visibility:hidden !important}'; document.head.append(s); })()")
                    p.wait_for_timeout(600)
                    p.locator('#stage').screenshot(path=out)
                    print(f'frame t={t} -> {out}', flush=True)
                info = p.evaluate("(() => { const s = window.museLive || {}; return {err: window.museError ? String(window.museError) : null,"
                                  " assets: s.assets, missing: s.missing || [], notLoaded: s.notLoaded || [], failed: s.failedFetches || 0,"
                                  " loadSeconds: s.loadSeconds}; })()")
                b.close()
        except Exception as e:
            LAST_INFRA = True   # browser never got the page going: infrastructure, not the candidate
            print(f"REFUSED playercheck {sha}: player did not load: {str(e).splitlines()[0][:300]}"); return 2
    finally:
        _slot.release()
    bad = info["err"] or info["missing"] or info["notLoaded"] or info["failed"] or errs
    a404 = [f for f in fails if f.startswith("404") and re.search(r"\.(png|webp|jpe?g|gif|svg|mp3|wav|ogg|m4a|json)(\?|$)", f)]
    line = (f"{sha}: assets {info['assets']} load {info.get('loadSeconds') or 0:.0f}s missing {len(info['missing'])} "
            f"notLoaded {len(info['notLoaded'])} failed {info['failed']} err {info['err']} asset404 {len(a404)}")
    if bad:
        print("REFUSED playercheck " + line + " :: " + json.dumps({"missing": info["missing"][:20], "notLoaded": info["notLoaded"][:20], "404": a404[:10], "pageErrors": [str(x)[:300] for x in errs[:5]]}))
        if INFRA_599:   # the proxy fetch failed (599 = our own fetch exception), not the candidate: infra refusal
            LAST_INFRA = True
            print("playercheck: infra (fetch 599) " + "; ".join(x[-80:] for x in INFRA_599[:3]))
        return 2
    if reload and len(sha) == 40:
        try: open(_memo, "w").write(json.dumps({"sha": sha, "line": line, "time": time.strftime("%FT%T%z")}))
        except OSError: pass
    print("PASS playercheck " + line); return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        sys.exit(run(json.load(open(sys.argv[2]))))
    if len(sys.argv) in (3, 4) and sys.argv[1] == "assetrefs":
        if len(sys.argv) == 4:
            files = live_tree_files(sys.argv[3])
            if files is None: print("REFUSED: sha not in mirror"); sys.exit(2)
            ex = lambda rel: rel in files or os.path.isfile(os.path.join(sys.argv[2], rel))
        else: ex = None
        e, n, f = asset_ref_errors(sys.argv[2], ex)
        print(("REFUSED" if e else "PASS") + f" assetrefs: {f} scene files, {n} asset refs, {len(e)} missing")
        for x in e: print("  " + x)
        sys.exit(2 if e else 0)
    if len(sys.argv) == 3 and sys.argv[1] == "assetrefs-sha":
        res = assetrefs_sha(sys.argv[2])
        if res is None: print("REFUSED: sha not in mirror"); sys.exit(2)
        e, n, f = res
        print(("REFUSED" if e else "PASS") + f" assetrefs {sys.argv[2]}: {f} scene files, {n} asset refs, {len(e)} missing")
        for x in e: print("  " + x)
        sys.exit(2 if e else 0)
    if len(sys.argv) in (3, 6) and sys.argv[1] == "playercheck":
        fr = (float(sys.argv[4]), sys.argv[5]) if len(sys.argv) == 6 and sys.argv[3] == "--frame" else None
        sys.exit(playercheck(sys.argv[2], frame=fr))
    print(__doc__); sys.exit(2)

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

Usage: live_promote.py check <manifest.json> | --selftest
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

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
                ok, line = load_test(tree)
                if not ok: errs.append("player scene load FAILED: " + line)
                else: m["_load_line"] = line
    return errs

def run(m):
    errs = check(m)
    if errs:
        print("REFUSED " + str(m.get("change_id")) + ": " + "; ".join(errs)); return 2
    n = len(m.get("files", []))
    print(f"PASS {m['change_id']}: curated live commit allowed for main, "
          f"{n} file(s) on base {m['base_live_sha']}, full-tree validated; "
          f"player load: {m.get('_load_line', 'n/a (no-op)')}; "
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
    good = dict(base, load_tree=T, files=[{"path": "section-zero/muse-polish/tools/music_fill.py",
                              "base_blob_sha": "a" * 40, "local_file": tmp}])
    if have_fx:
        cases.append(("curated tool file + current live tree loads -> passes", good, 0))
        cases.append(("no load_tree -> refused", dict(good, load_tree=None), 2))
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
    else:
        print("WARN: no scene_load fixture tree at", fx, "- load cases skipped (set SCENE_LOAD_FIXTURE)")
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
    ok = not ve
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

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        sys.exit(run(json.load(open(sys.argv[2]))))
    print(__doc__); sys.exit(2)

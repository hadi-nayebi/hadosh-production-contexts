#!/usr/bin/env python3
"""cal_verdict.py — CAL-VERDICT: the release writer a calibration production hold reads (DRAFT, Noema view owed).

Why: a production hold (production_holds.json) names a release condition "calibration round per type scored
against approved pages by a non-maker, both leads agree", but nothing wrote that score, so the hold could never
be released by evidence (DESIGN_LOG D60, agreed Noema n-2348). This script is the non-maker scoring step: it
re-runs the type's deterministic deliverable checks receiver-side on every DONE calibration instance and writes
one named verdict file per type that release-check (and Ravi) read. It never edits the hold file: release is
Ravi's act with recorded evidence, or a Hadi ruling recorded in the hold (Hadi 2026-12-20 00:44;
Noema stopped 2026-12-19).

Video-agnostic: types, thresholds, anchors and paths all come from instance front matter; nothing about a
particular film is hard-coded. A type is scorable only if it has a registered deterministic scorer (SCORERS).

Usage (run from the repo root that contains plans/):
  cal_verdict.py score <TYPE> [--write] [--fetch]   per-instance numbers + verdict (+ write verdict JSON)
  cal_verdict.py release-check <TYPE>              exit 0 only if verdict fresh + release_ready + hold release authorised (ravi, or hadi_ruling)
  cal_verdict.py --selftest                        planted cases on synthetic PNGs
Env overrides: CAL_ROOT (dir containing plans/), CAL_GIT_MIRROR, CAL_GIT_PREFIX, SZ_PRODUCTION_HOLDS.
"""
import os, sys, re, json, glob, hashlib, subprocess, tempfile, datetime, math

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pdf_panel_checks as ppc  # the exact functions the type's deliverable checks call
import production_holds

LEADS = ("ravi", "noema")
# Verdict rule (source: DESIGN_LOG D60 build spec, parent task 2026-12-16 23:35; the count 4 = one full approved
# page as minted for the first both-side calibration round, R1 = approved page panels P1-P4, D40/D42 pilot page):
#   deterministic axes PASS  <=> every lead side has >= MIN_PASSING_PER_SIDE distinct approved anchors passing
#                                AND no counted (DONE) calibration panel fails any deterministic check.
#   aesthetic axis           =  judgment_owed unless a SCORE-*.md naming the counted instances exists; never invented.
#   release_ready            =  deterministic PASS AND aesthetic != failed AND both-side coverage.
MIN_PASSING_PER_SIDE = 4
RULE_SOURCE = ("DESIGN_LOG D60 (Noema n-2348 agreed) build spec 2026-12-16; hold release_condition in production_holds.json; "
               "MIN_PASSING_PER_SIDE=4 = one full approved page (R1 minted P1-P4 both sides); thresholds per instance fill "
               "(comp_min/halo_max/seam_max/inset_max from injected standards); axes per plan/calibration/panel-image/STANDARD_THREE_AXES.md")


class Ctx:
    def __init__(self, root=None, mirror=None, prefix=None, holds=None, use_git=True):
        self.root = os.path.abspath(root or os.environ.get("CAL_ROOT") or os.path.join(HERE, "..", "..", ".."))
        self.plans = os.path.join(self.root, "plans")
        self.inst = os.path.join(self.plans, "job_instances")
        self.mirror = mirror or os.environ.get("CAL_GIT_MIRROR") or os.path.expanduser("~/workspace/section-zero/repo")
        self.prefix = prefix if prefix is not None else os.environ.get("CAL_GIT_PREFIX", "section-zero/jobs/")
        self.holds = holds or os.environ.get("SZ_PRODUCTION_HOLDS") or production_holds.HOLDS
        self.use_git = use_git and os.path.isdir(os.path.join(self.mirror, ".git"))
        self.head = None
        self.tmp = tempfile.mkdtemp(prefix="calv-")

    def out_path(self, type_id):
        return os.path.join(self.plans, "plan", "calibration", "C173", f"verdict-{type_id}.json")

    def score_dir(self, type_id):
        slug = type_id.lower().replace("pdf-", "", 1)
        return os.path.join(self.plans, "plan", "calibration", slug)

    def git(self, *a, binary=False):
        r = subprocess.run(["git", "-C", self.mirror, *a], capture_output=True)
        if r.returncode: return None
        return r.stdout if binary else r.stdout.decode()

    def resolve_head(self, fetch=False):
        if not self.use_git: return None
        if fetch:
            subprocess.run(["git", "-C", self.mirror, "fetch", "-q", "--depth", "1500", "origin", "muse/sz-jobs"], capture_output=True)
        h = (self.git("rev-parse", "FETCH_HEAD") or "").strip()
        self.head = h or None
        if self.head:
            self.head_time = (self.git("log", "-1", "--format=%cI", self.head) or "").strip()
        return self.head

    def bytes_of(self, rel):
        """(bytes, src) for a repo-relative 'plans/...' path: landed git blob at the resolved head first
        (receiver-side), local working tree second. None if neither has it."""
        if self.head:
            b = self.git("show", f"{self.head}:{self.prefix}{rel}", binary=True)
            if b is not None: return b, "git"
        if not isinstance(rel, str) or os.path.isabs(rel) or os.path.normpath(rel).startswith(".." + os.sep) or os.path.normpath(rel) == "..":
            return None, "missing"
        p = os.path.join(self.root, rel)
        if os.path.isfile(p): return open(p, "rb").read(), "local"
        return None, "missing"

    def materialise(self, rel):
        b, src = self.bytes_of(rel)
        if b is None: return None, src, None
        p = os.path.join(self.tmp, hashlib.sha1(rel.encode()).hexdigest() + os.path.splitext(rel)[1])
        open(p, "wb").write(b)
        return p, src, hashlib.sha256(b).hexdigest()


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def front_matter(path):
    import yaml
    try:
        t = open(path, errors="replace").read()
        m = re.match(r"^---\n(.*?)\n---", t, re.S)
        fm = yaml.safe_load(m.group(1)) if m else {}
    except Exception:
        return {"_malformed_front_matter": True}
    return fm if isinstance(fm, dict) else {"_malformed_front_matter": True}


def safe_version(v):
    if isinstance(v, bool): return None
    if isinstance(v, int): return v
    if isinstance(v, float) and v.is_integer(): return int(v)
    if isinstance(v, str) and re.fullmatch(r"\d+", v.strip()): return int(v.strip())
    return None


def norm(v):
    return v.strip().lower() if isinstance(v, str) else v


def anchor_key(panel):
    """Anchor identity is the approved bytes (sha256), never the path spelling: ./x, x//y and a copy
    of the same anchor under another name are one anchor, not distinct coverage."""
    sha = (panel.get("inputs", {}).get("composition_ref", {}) or {}).get("sha256")
    return sha or panel.get("anchor")


def provenance(text):
    out, dups = {}, set()
    for ln in (text or "").splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1); k = k.strip()
            if k in out: dups.add(k)
            out[k] = v.strip()
    out["_duplicate_keys"] = sorted(dups)
    return out


# ---------------- PDF-PANEL-IMAGE scorer (approved_panel calibration) ----------------
def panel_candidates(ctx, type_id):
    """Every instance of type_id that is a calibration round on an approved anchor, any lifecycle.
    Counted later only if DONE at the current type version. Selection: ref_kind approved_panel AND
    (id has a round suffix -R<n> or a -CAL suffix, or a `calibration:` field)."""
    out = []
    for f in sorted(glob.glob(os.path.join(ctx.inst, f"{type_id}-*.md"))):
        fm = front_matter(f)
        if fm.get("_malformed_front_matter"):
            out.append((os.path.basename(f)[:-3], f, fm)); continue
        if fm.get("type_id") != type_id or fm.get("ref_kind") != "approved_panel": continue
        iid = fm.get("instance_id") if isinstance(fm.get("instance_id"), str) and fm.get("instance_id") else os.path.basename(f)[:-3]
        if not (re.search(r"-R\d+$", iid) or iid.endswith("-CAL") or fm.get("calibration")): continue
        out.append((iid, f, fm))
    return out


def score_panel(ctx, iid, fm):
    rec = {"iid": iid, "side": norm(fm.get("side")), "lifecycle": fm.get("lifecycle"), "type_version": fm.get("type_version"),
           "panel": fm.get("panel_id"), "anchor": fm.get("composition_ref"), "inputs": {}, "fail": []}
    th = {}
    for k in ("comp_min", "halo_max", "seam_max", "inset_max"):
        v = fm.get(k)
        try:
            fv = float(v)
            if isinstance(v, bool) or not math.isfinite(fv) or fv < 0: raise ValueError
            th[k] = fv
        except (TypeError, ValueError): rec["fail"].append(f"{k} unfilled or not a finite non-negative threshold")
    rec["thresholds"] = th
    paths = {}
    for k in ("composition_ref", "plate_file", "image_file", "overlay_mask_file", "provenance_file"):
        rel = fm.get(k)
        if not isinstance(rel, str) or not rel.strip(): rec["fail"].append(f"{k} not in front matter"); continue
        p, src, sha = ctx.materialise(rel)
        rec["inputs"][k] = {"path": rel, "src": src, "sha256": sha}
        if p is None: rec["fail"].append(f"{k} missing ({rel})"); continue
        paths[k] = p
    # input integrity: the anchor is the approved bytes the instance was minted on; plate/image are what provenance claims
    want = fm.get("composition_ref_sha256")
    got = rec["inputs"].get("composition_ref", {}).get("sha256")
    if want and got and want != got: rec["fail"].append("composition_ref sha256 != composition_ref_sha256 (anchor changed)")
    if not want: rec["fail"].append("composition_ref_sha256 not recorded (anchor unpinned)")
    if "provenance_file" in paths:
        pv = provenance(open(paths["provenance_file"], errors="replace").read())
        if pv.get("_duplicate_keys"): rec["fail"].append(f"provenance duplicate keys {pv['_duplicate_keys']}")
        for pk, ik in (("composition_ref_sha", "composition_ref"), ("plate_sha", "plate_file"), ("image_sha", "image_file")):
            g = rec["inputs"].get(ik, {}).get("sha256")
            if pv.get(pk) and g and pv[pk] != g: rec["fail"].append(f"provenance {pk} != sha256({ik})")
    if all(k in paths for k in ("composition_ref", "plate_file")):
        rec["comp"] = round(ppc.comp_score(paths["plate_file"], paths["composition_ref"]), 4)
        rec["seam"] = round(ppc.seam(paths["plate_file"]), 4)
        rec["inset"] = round(ppc.inset_corner(paths["plate_file"]), 4)
    if all(k in paths for k in ("image_file", "plate_file", "composition_ref", "overlay_mask_file")):
        try: rec["halo"] = round(ppc.halo_frac(paths["image_file"], paths["plate_file"], paths["composition_ref"], paths["overlay_mask_file"]), 4)
        except SystemExit as e: rec["fail"].append(str(e))
    for m, k, op in (("comp", "comp_min", ">="), ("halo", "halo_max", "<="), ("seam", "seam_max", "<="), ("inset", "inset_max", "<=")):
        if m not in rec:
            rec["fail"].append(f"{m} not measured"); continue
        if k in th and not (rec[m] >= th[k] if op == ">=" else rec[m] <= th[k]):
            rec["fail"].append(f"{m} {rec[m]} not {op} {th[k]}")
    rec["pass"] = not rec["fail"]
    return rec


def aesthetic(ctx, type_id, counted_iids):
    """judgment axis: only a human/agent SCORE file that names counted instances counts. Verdict line:
    `verdict: PASS|FAIL` or `Type-level verdict: PASS|FAIL`. Files naming none of the counted instances are listed
    as not_applicable (e.g. a score of an earlier version's round)."""
    files, app = [], []
    for f in sorted(glob.glob(os.path.join(ctx.score_dir(type_id), "SCORE-*.md"))):
        t = open(f, errors="replace").read()
        named = sorted(i for i in counted_iids if re.search(r"(?<![A-Za-z0-9-])" + re.escape(i) + r"(?![A-Za-z0-9-])", t))
        found = {x.upper() for x in re.findall(r"(?im)^\W*(?:type-level\s+)?verdict\W*:?\W*(PASS|FAIL)", t)}
        # conflicting verdict lines in one score file are a FAIL, never first-line-wins
        verdict = "FAIL" if "FAIL" in found else ("PASS" if found else None)
        rel = os.path.relpath(f, ctx.root)
        e = {"file": rel, "sha256": sha256_file(f), "names_counted": named, "verdict": verdict}
        files.append(e)
        if named and e["verdict"]: app.append(e)
    if any(e["verdict"] == "FAIL" for e in app): status = "failed"
    elif app: status = "scored_pass"
    else: status = "judgment_owed"
    return {"status": status, "applicable": [e["file"] for e in app],
            "not_applicable": [e["file"] for e in files if e not in app], "files": files}


def candidate_hashes(ctx, type_id):
    out = {}
    for iid, f, fm in panel_candidates(ctx, type_id):
        key = iid if iid not in out else f"{iid}#{os.path.basename(f)}"
        out[key] = sha256_file(f)
    return out


def verdict_panel_image(ctx, type_id):
    cands = panel_candidates(ctx, type_id)
    versions = [v for v in (safe_version(fm.get("type_version")) for _, _, fm in cands) if v is not None]
    cur = max(versions) if versions else None
    panels, not_counted, seen = [], [], set()
    for iid, f, fm in cands:
        if fm.get("_malformed_front_matter") or norm(fm.get("lifecycle")) != "done" or safe_version(fm.get("type_version")) != cur or iid in seen:
            not_counted.append({"iid": iid, "side": norm(fm.get("side")), "lifecycle": fm.get("lifecycle"), "type_version": fm.get("type_version")})
            continue
        seen.add(iid)
        panels.append(score_panel(ctx, iid, fm))
    sides = {}
    for s in LEADS:
        mine = [p for p in panels if p["side"] == s]
        sides[s] = {"counted": len(mine), "passing_anchors": sorted({anchor_key(p) for p in mine if p["pass"] and anchor_key(p)}),
                    "failing": [p["iid"] for p in mine if not p["pass"]]}
        sides[s]["passing_n"] = len(sides[s]["passing_anchors"])
    coverage = all(sides[s]["passing_n"] >= MIN_PASSING_PER_SIDE for s in LEADS)
    no_fail = all(p["pass"] for p in panels)
    det = "PASS" if (coverage and no_fail and panels) else "FAIL"
    aes = aesthetic(ctx, type_id, [p["iid"] for p in panels])
    why = []
    for s in LEADS:
        if sides[s]["passing_n"] < MIN_PASSING_PER_SIDE:
            why.append(f"{s}: {sides[s]['passing_n']} passing approved anchors < {MIN_PASSING_PER_SIDE}")
        if sides[s]["failing"]: why.append(f"{s}: failing {sides[s]['failing']}")
    if aes["status"] == "failed": why.append(f"aesthetic failed by {aes['applicable']}")
    ready = det == "PASS" and aes["status"] != "failed" and coverage
    return {"type": type_id, "type_version": cur, "scorer": "cal_verdict.py receiver-side rerun of pdf_panel_checks comp/halo/seam/inset (maker-independent)",
            "rule_source": RULE_SOURCE, "min_passing_per_side": MIN_PASSING_PER_SIDE,
            "deterministic": det, "aesthetic": aes, "both_side_coverage": coverage, "release_ready": ready,
            "not_ready_because": why, "sides": sides, "panels": panels, "not_counted": not_counted,
            "instance_md_sha256": candidate_hashes(ctx, type_id)}


SCORERS = {"PDF-PANEL-IMAGE": verdict_panel_image}


def unscorable(ctx, type_id):
    cal = []
    for f in sorted(glob.glob(os.path.join(ctx.inst, f"{type_id}-*.md"))):
        fm = front_matter(f)
        if fm.get("type_id") == type_id and (fm.get("calibration") or (fm.get("instance_id") if isinstance(fm.get("instance_id"), str) else "").endswith("-CAL")):
            cal.append({"iid": fm.get("instance_id") if isinstance(fm.get("instance_id"), str) else os.path.basename(f)[:-3], "side": norm(fm.get("side")), "lifecycle": fm.get("lifecycle"), "type_version": fm.get("type_version")})
    return {"type": type_id, "deterministic": "no deterministic calibration round yet", "release_ready": False,
            "existing_cal_instances": cal,
            "needed": (f"a registered deterministic scorer in cal_verdict.SCORERS for {type_id} plus one DONE calibration "
                       f"instance per lead side on an approved anchor, e.g. {type_id}-<approved-scope>-<side>-CAL with the "
                       f"anchor sha256 pinned in front matter and its type's deliverable check thresholds filled"),
            "not_ready_because": ["no deterministic scorer / calibration round on approved anchors"]}


def iso_now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def cmd_score(ctx, type_id, write=False, fetch=False):
    ctx.resolve_head(fetch)
    v = SCORERS[type_id](ctx, type_id) if type_id in SCORERS else unscorable(ctx, type_id)
    v["generated_at"] = iso_now()
    v["git_head"] = ctx.head; v["git_head_time"] = getattr(ctx, "head_time", None)
    for p in v.get("panels", []):
        print(f"{'PASS' if p['pass'] else 'FAIL'} {p['iid']:40s} side={p['side']:5s} comp={p.get('comp')} halo={p.get('halo')} "
              f"seam={p.get('seam')} inset={p.get('inset')}" + (f"  [{'; '.join(p['fail'])}]" if p["fail"] else ""))
    for n in v.get("not_counted", []):
        print(f"skip {n['iid']} lifecycle={n['lifecycle']} v{n['type_version']}")
    print(f"{type_id}: deterministic={v['deterministic']} aesthetic={v.get('aesthetic', {}).get('status', 'n/a')} "
          f"release_ready={v['release_ready']}" + (f" because {v['not_ready_because']}" if v.get("not_ready_because") else ""))
    if type_id not in SCORERS: print(v["needed"])
    if write:
        out = ctx.out_path(type_id); os.makedirs(os.path.dirname(out), exist_ok=True)
        json.dump(v, open(out, "w"), indent=1); print(f"wrote {os.path.relpath(out, ctx.root)}")
    return v


def cmd_release_check(ctx, type_id):
    """0 only if: verdict file parses with the required keys, is fresh (same calibration instance set and md bytes,
    same applicable score files), release_ready true, and the hold entry carries a release authorisation:
    Ravi in release_agreed_by, or a non-empty hadi_ruling (Hadi 2026-12-20 00:44)."""
    out = ctx.out_path(type_id)
    if not os.path.exists(out): return 1, f"REFUSE {type_id}: no verdict file {os.path.relpath(out, ctx.root)} (run score --write)"
    def no_dups(pairs):
        d = {}
        for k, val in pairs:
            if k in d: raise ValueError(f"duplicate key {k}")
            d[k] = val
        return d
    try:
        v = json.load(open(out), object_pairs_hook=no_dups)
        for k in ("type", "release_ready", "generated_at", "instance_md_sha256", "deterministic", "aesthetic"):
            if k not in v: raise KeyError(k)
        if v["type"] != type_id or not isinstance(v["release_ready"], bool) or not isinstance(v["instance_md_sha256"], dict):
            raise ValueError("type/release_ready/instance_md_sha256 wrong shape")
    except Exception as e:
        return 1, f"REFUSE {type_id}: verdict malformed ({type(e).__name__}: {e})"
    now = candidate_hashes(ctx, type_id) if type_id in SCORERS else {}
    if now != v["instance_md_sha256"]:
        changed = sorted(set(now) ^ set(v["instance_md_sha256"]) | {k for k in now if v["instance_md_sha256"].get(k) not in (None, now[k])})
        return 1, f"REFUSE {type_id}: verdict stale vs instance files ({changed[:6]}); rerun score --write"
    for e in v["aesthetic"].get("files", []) if isinstance(v["aesthetic"], dict) else []:
        p = os.path.join(ctx.root, e["file"])
        if not os.path.exists(p) or sha256_file(p) != e["sha256"]:
            return 1, f"REFUSE {type_id}: verdict stale vs score file {e['file']}"
    if not v["release_ready"]:
        return 1, f"REFUSE {type_id}: release_ready false ({v.get('not_ready_because')})"
    if v.get("deterministic") != "PASS" or v.get("both_side_coverage") is not True or \
            not isinstance(v.get("aesthetic"), dict) or v["aesthetic"].get("status") not in ("scored_pass", "judgment_owed"):
        return 1, f"REFUSE {type_id}: verdict fields contradict release_ready (deterministic={v.get('deterministic')!r} coverage={v.get('both_side_coverage')!r} aesthetic={v.get('aesthetic')!r})"
    holds = production_holds.load(ctx.holds)
    if production_holds.BROKEN in holds: return 1, f"REFUSE {type_id}: {holds[production_holds.BROKEN]}"
    h = holds.get(type_id)
    if h is None: return 1, f"REFUSE {type_id}: no active hold entry (nothing to release, or already released)"
    # agreed_by on a hold records who agreed to PUT the hold on; it is not a release act. Release authorisation
    # is its own field: Ravi in release_agreed_by (evidence is checked by production_holds.load on the flip),
    # or a hadi_ruling recorded in the hold. Fail closed when neither is present.
    ruling = h.get("hadi_ruling")
    if isinstance(ruling, str) and ruling.strip():
        return 0, f"READY {type_id}: verdict fresh, release_ready, hold hadi_ruling recorded; Ravi may set status released (this script never does)"
    field = "release_agreed_by"
    if field not in h:
        return 1, (f"REFUSE {type_id}: hold has no release_agreed_by or hadi_ruling (agreed_by {h.get('agreed_by')} records the hold, not its release); "
                   f"Ravi adds release_agreed_by [ravi] with release_evidence, or records a hadi_ruling, when releasing")
    raw_who = h.get(field)
    if not isinstance(raw_who, list) or not all(isinstance(x, str) for x in raw_who):
        return 1, f"REFUSE {type_id}: hold {field} is not a list of lead names"
    who = {x.strip().lower() for x in raw_who}
    if "ravi" not in who:
        return 1, f"REFUSE {type_id}: hold {field} lacks ravi and no hadi_ruling is recorded (release is Ravi's act with evidence, or Hadi's ruling)"
    return 0, f"READY {type_id}: verdict fresh, release_ready, hold {field} {sorted(who)}; Ravi may set status released (this script never does)"


# ---------------- selftest ----------------
def selftest():
    import numpy as np
    from PIL import Image
    d = tempfile.mkdtemp(prefix="calv-st-")
    plans = os.path.join(d, "plans"); inst = os.path.join(plans, "job_instances"); os.makedirs(inst)
    refs = os.path.join(plans, "refs"); os.makedirs(refs)
    rng = np.random.default_rng(3)
    def png(path, a):
        Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(path)
        return hashlib.sha256(open(path, "rb").read()).hexdigest()
    W, H = 320, 180
    def scene(k):  # distinct smooth scenes (soft blobs, no straight edges = no planted collage) per anchor
        yy, xx = np.mgrid[0:H, 0:W].astype(float)
        a = np.tile(np.linspace(80, 170, W), (H, 1))
        for j in range(k + 1):
            cx, cy = 40 + 70 * ((j * 37 + k * 23) % 4), 40 + 35 * ((j * 11 + k) % 3)
            a = a - 70 * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * (14 + 4 * j) ** 2))
        return a[..., None].repeat(3, -1)
    def make(iid, side, k, lost=False):
        ref = os.path.join(refs, f"a{k}-ref.png")
        if not os.path.exists(ref): png(ref, scene(k))
        rsha = sha256_file(ref)
        dd = os.path.join(inst, iid); os.makedirs(dd, exist_ok=True)
        plate_a = np.asarray(Image.open(ref).convert("RGB"), float) + 4  # same composition, different pixels
        if lost: plate_a = np.tile(np.linspace(170, 80, H)[:, None], (1, W))[..., None].repeat(3, -1)  # composition lost
        psha = png(f"{dd}/plate.png", plate_a); isha = png(f"{dd}/img.png", plate_a)
        m = np.zeros((H, W)); m[5:20, 5:60] = 255; png(f"{dd}/mask.png", m)
        rel = lambda x: os.path.relpath(x, d)
        open(f"{dd}/prov.txt", "w").write(f"composition_ref_sha: {rsha}\nplate_sha: {psha}\nimage_sha: {isha}\n")
        fm = {"type_id": "T-PANEL", "instance_id": iid, "type_version": 2, "lifecycle": "DONE", "side": side, "ref_kind": "approved_panel",
              "panel_id": f"P{k}", "composition_ref": rel(ref), "composition_ref_sha256": rsha, "plate_file": rel(f"{dd}/plate.png"),
              "image_file": rel(f"{dd}/img.png"), "overlay_mask_file": rel(f"{dd}/mask.png"), "provenance_file": rel(f"{dd}/prov.txt"),
              "comp_min": 0.5, "halo_max": 0.15, "seam_max": 0.45, "inset_max": 0.75}
        import yaml
        open(os.path.join(inst, iid + ".md"), "w").write("---\n" + yaml.safe_dump(fm) + "---\n# t\n")
    SCORERS["T-PANEL"] = verdict_panel_image
    holds = os.path.join(d, "holds.json")
    def ctx(): return Ctx(root=d, holds=holds, use_git=False)
    cases = []
    def run(): return verdict_panel_image(ctx(), "T-PANEL")
    # 1 one side missing -> not ready
    for k in range(1, 5): make(f"T-PANEL-a{k}-ravi-R1", "ravi", k)
    v = run(); cases.append(("one side missing -> not ready", v["release_ready"] is False and v["sides"]["noema"]["passing_n"] == 0 and v["deterministic"] == "FAIL"))
    cases.append(("ravi panels pass deterministic checks", v["sides"]["ravi"]["passing_n"] == 4))
    # 2 all pass both sides -> PASS, release_ready (aesthetic judgment_owed is not failed)
    for k in range(1, 5): make(f"T-PANEL-a{k}-noema-R1", "noema", k)
    v = run(); cases.append(("all-pass both sides -> deterministic PASS", v["deterministic"] == "PASS" and v["release_ready"] and v["aesthetic"]["status"] == "judgment_owed"))
    # 3 composition-lost plate -> not ready
    make("T-PANEL-a1-noema-R2", "noema", 1, lost=True)
    v = run(); bad = [p for p in v["panels"] if p["iid"] == "T-PANEL-a1-noema-R2"][0]
    cases.append(("composition-lost plate -> comp below min, not ready", (not bad["pass"]) and bad["comp"] < 0.5 and not v["release_ready"]))
    os.remove(os.path.join(inst, "T-PANEL-a1-noema-R2.md"))
    # 4 anchor bytes changed after mint -> panel fails
    import yaml
    f = os.path.join(inst, "T-PANEL-a2-ravi-R1.md"); t = open(f).read()
    open(f, "w").write(t.replace("composition_ref_sha256: ", "composition_ref_sha256: 00"))
    v = run(); cases.append(("anchor sha mismatch -> fail", not [p for p in v["panels"] if p["iid"] == "T-PANEL-a2-ravi-R1"][0]["pass"]))
    open(f, "w").write(t)
    # 5 aesthetic FAIL score naming counted iids -> not ready; unrelated score file ignored
    sd = ctx().score_dir("T-PANEL"); os.makedirs(sd, exist_ok=True)
    open(os.path.join(sd, "SCORE-old.md"), "w").write("scores T-PANEL-x-ravi-CAL\nType-level verdict: FAIL\n")
    v = run(); cases.append(("score file naming no counted iid ignored", v["aesthetic"]["status"] == "judgment_owed" and v["release_ready"]))
    open(os.path.join(sd, "SCORE-new.md"), "w").write("T-PANEL-a1-ravi-R1 T-PANEL-a1-noema-R1\nverdict: FAIL\n")
    v = run(); cases.append(("aesthetic FAIL on counted iids -> not ready", v["aesthetic"]["status"] == "failed" and not v["release_ready"]))
    os.remove(os.path.join(sd, "SCORE-new.md"))
    # 6 conflicting aesthetic verdicts -> failed, never first-line-wins
    open(os.path.join(sd, "SCORE-conflict.md"), "w").write("T-PANEL-a1-ravi-R1\nverdict: PASS\nverdict: FAIL\n")
    v = run(); cases.append(("conflicting aesthetic verdicts -> failed", v["aesthetic"]["status"] == "failed" and not v["release_ready"]))
    os.remove(os.path.join(sd, "SCORE-conflict.md"))
    # 7 infinite threshold is not a threshold
    f = os.path.join(inst, "T-PANEL-a1-ravi-R1.md"); t = open(f).read()
    open(f, "w").write(t.replace("halo_max: 0.15", "halo_max: .inf"))
    v = run(); cases.append(("halo_max inf -> panel fails", not [p for p in v["panels"] if p["iid"] == "T-PANEL-a1-ravi-R1"][0]["pass"]))
    open(f, "w").write(t)
    # 8 anchor identity is bytes, not path spelling
    p1 = {"anchor": "plans/refs/a.png", "inputs": {"composition_ref": {"sha256": "aa"}}}
    p2 = {"anchor": "./plans//refs/copy.png", "inputs": {"composition_ref": {"sha256": "aa"}}}
    cases.append(("same anchor bytes under two spellings = one anchor", anchor_key(p1) == anchor_key(p2)))
    # 9 garbage version / list front matter named not-counted, never crash
    open(os.path.join(inst, "T-PANEL-z1-ravi-R1.md"), "w").write("---\ntype_id: T-PANEL\ninstance_id: T-PANEL-z1-ravi-R1\ntype_version: soon\nlifecycle: DONE\nside: ravi\nref_kind: approved_panel\n---\n")
    open(os.path.join(inst, "T-PANEL-z2-ravi-R1.md"), "w").write("---\n- a\n- b\n---\n")
    v = run(); cases.append(("garbage version + list front matter not-counted, no crash",
                              {"T-PANEL-z1-ravi-R1", "T-PANEL-z2-ravi-R1"} <= {n["iid"] for n in v["not_counted"]} and v["release_ready"]))
    os.remove(os.path.join(inst, "T-PANEL-z1-ravi-R1.md")); os.remove(os.path.join(inst, "T-PANEL-z2-ravi-R1.md"))
    # release-check cases
    c = ctx(); cmd_score(c, "T-PANEL", write=True)
    json.dump({"holds": [{"type": "T-PANEL", "status": "active", "agreed_by": ["ravi", "noema"], "release_agreed_by": ["ravi"]}]}, open(holds, "w"))
    rc, msg = cmd_release_check(ctx(), "T-PANEL"); cases.append(("release-check passes with ravi agreeing release (2026-12-20 rule)", rc == 0))
    json.dump({"holds": [{"type": "T-PANEL", "status": "active", "agreed_by": ["ravi", "noema"]}]}, open(holds, "w"))
    rc, msg = cmd_release_check(ctx(), "T-PANEL"); cases.append(("hold agreed_by both but no release_agreed_by refuses", rc == 1 and "release_agreed_by" in msg))
    json.dump({"holds": [{"type": "T-PANEL", "status": "active", "agreed_by": ["ravi", "noema"], "release_agreed_by": ["ravi", "noema"]}]}, open(holds, "w"))
    rc, msg = cmd_release_check(ctx(), "T-PANEL"); cases.append(("release-check passes: fresh, ready, both agreed release (legacy)", rc == 0))
    json.dump({"holds": [{"type": "T-PANEL", "status": "active", "agreed_by": ["ravi"],
                           "hadi_ruling": "Hadi 2026-12-20: release it"}]}, open(holds, "w"))
    rc, msg = cmd_release_check(ctx(), "T-PANEL"); cases.append(("release-check passes on recorded hadi_ruling", rc == 0))
    json.dump({"holds": [{"type": "T-PANEL", "agreed_by": ["ravi", "noema"], "release_agreed_by": ["noema"]}]}, open(holds, "w"))
    rc, msg = cmd_release_check(ctx(), "T-PANEL"); cases.append(("release_agreed_by present and partial -> refuses", rc == 1 and "ravi" in msg))
    json.dump({"holds": [{"type": "T-PANEL", "status": "active", "agreed_by": ["ravi", "noema"], "release_agreed_by": ["ravi", "noema"]}]}, open(holds, "w"))
    # verdict fields contradicting release_ready refuse even when fresh
    out = ctx().out_path("T-PANEL"); vv = json.load(open(out)); vv["deterministic"] = "FAIL"; json.dump(vv, open(out, "w"))
    rc, msg = cmd_release_check(ctx(), "T-PANEL"); cases.append(("deterministic FAIL + release_ready true refuses", rc == 1 and "contradict" in msg))
    cmd_score(ctx(), "T-PANEL", write=True)
    raw = open(out).read().replace('"release_ready": true', '"release_ready": false, "release_ready": true', 1)
    open(out, "w").write(raw)
    rc, msg = cmd_release_check(ctx(), "T-PANEL"); cases.append(("duplicate verdict key refuses", rc == 1 and "malformed" in msg))
    cmd_score(ctx(), "T-PANEL", write=True)
    open(os.path.join(inst, "T-PANEL-a3-noema-R1.md"), "a").write("\n")  # instance changed after verdict
    rc, msg = cmd_release_check(ctx(), "T-PANEL"); cases.append(("stale verdict vs instance files refuses", rc == 1 and "stale" in msg))
    out = ctx().out_path("T-PANEL")
    open(out, "w").write('{"type": "T-PANEL", "release_ready": "yes"')
    rc, msg = cmd_release_check(ctx(), "T-PANEL"); cases.append(("malformed verdict refuses", rc == 1 and "malformed" in msg))
    json.dump({"type": "T-PANEL", "release_ready": "true", "generated_at": "x", "instance_md_sha256": {}, "deterministic": "PASS", "aesthetic": {}}, open(out, "w"))
    rc, msg = cmd_release_check(ctx(), "T-PANEL"); cases.append(("string release_ready refuses", rc == 1 and "malformed" in msg))
    os.remove(out); rc, msg = cmd_release_check(ctx(), "T-PANEL"); cases.append(("missing verdict refuses", rc == 1 and "no verdict" in msg))
    # unscorable type reports no deterministic round, never a pass
    v = cmd_score(ctx(), "T-OTHER"); cases.append(("unregistered type -> no deterministic round, not ready", v["release_ready"] is False and "no deterministic" in v["deterministic"]))
    cases.append(("CLI exact: --selftest extra / unknown flag / traversal type are usage",
                  main(["--selftest", "extra"]) == 2 and main(["score", "T-OTHER", "--bogus"]) == 2 and main(["release-check", "../x"]) == 2))
    bad = [n for n, ok in cases if not ok]
    for n, ok in cases: print(("ok  " if ok else "BAD ") + n)
    print(f"cal_verdict selftest {len(cases) - len(bad)}/{len(cases)}")
    return 1 if bad else 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"): print(__doc__); return 2
    if argv == ["--selftest"]: return selftest()
    type_ok = len(argv) >= 2 and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", argv[1] or "")
    if argv[0] == "score" and type_ok and all(a in ("--write", "--fetch") for a in argv[2:]) and len(set(argv[2:])) == len(argv[2:]):
        cmd_score(Ctx(), argv[1], write="--write" in argv, fetch="--fetch" in argv); return 0
    if argv[0] == "release-check" and type_ok and len(argv) == 2:
        rc, msg = cmd_release_check(Ctx(), argv[1]); print(msg); return rc
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

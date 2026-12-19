#!/usr/bin/env python3
"""mint_queue_gate.py -- landed-tree gate for mint_queue fills (ask A-126).

Rule source: Noema n-2367 (2026-12-16 23:27), third recurrence tonight --
ASSET-ADOPT R11 fills queued sourcing a storyboard PDF absent at head with
a registry pin stale vs head, and an earlier fill existed only locally
("phantom claimable"). Enqueueing (or consuming) a fill must refuse when
its inputs are not landed in git: every source path exists at the landed
head, every pin equals the head blob, or the fill is refused with the
missing/stale path named. Never guess a repin.

PDF-ASSEMBLE plan consistency (A-138, Noema n-2384): two DONE segment
plans for one unit can coexist (U6: noema v10 S3=P6,P7 vs ravi-PROD v16
S3=P6,S4=P7-P10) and a mint pairing segments_file from one with
pages_files chained to the other passes every pin check, then fails at
panel_map. An ASSEMBLE fill is refused when (a) segments_file/pages_files
are not pinned in source, (b) a pages_file's segment->panel_ids grouping
differs from segments_file's, (c) the pages_files' producer chain
(SEG-IMAGE -> SEG-DRAFT -> ...) pins a different segments.json, or
(d) segments_file's producer instance is marked
superseded_for_production in its front matter.

Placeholder currency (A-1052, Context 2122 lane_wake exit 4): a fill
authored against an older type version can sit queued while the type
renames/adds deliverable placeholders (UNIT-PDF v10->v11/v12:
segments -> segments_file, +unit_num); every pin still passes, then
mint-on-empty fails at the lane on unresolved placeholders, wake after
wake. So when the type file exists at head, every <token> in its
deliverables/review_method must be supplied by fill/resolve/scope --
the same set jobs.resolve_placeholders substitutes at mint -- or the
fill is refused here, at enqueue/check/consume, with the tokens named.

NOT implemented here: registry re-pin at mint-on-claim (n-2359) -- that is
a separate decision; this gate only refuses, it never rewrites a pin.

Pin forms in the wild (both verified against the landed tree):
  source: [{path, sha}]        sha = git blob sha1 (40 hex, canonical)
  source: ["path @<sha256>"]   sha256 of the file bytes (64 hex)
  <x>_sha / sha fill fields    40 hex = blob sha1, 64 hex = sha256,
                               paired with the sibling path field they name

Usage:
  mint_queue_gate.py check <queue.json> [--repo DIR] [--head REF] [--prefix P]
  mint_queue_gate.py enqueue <type> <fill.json> [--queue Q] [--repo DIR]
                             [--head REF] [--prefix P]
  mint_queue_gate.py --selftest

Exit 0 pass/enqueued, 1 refused (named, fail closed), 2 usage.
Video-agnostic: repo/head/prefix are parameters; the default prefix is
auto-detected (section-zero/jobs when that tree exists at head, else root).
"""
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_QUEUE = os.path.normpath(
    os.path.join(HERE, "..", "..", "job_types", "_plan_jobs", "mint_queue.json"))
DEFAULT_REPO = os.environ.get("SZ_REPO") or os.path.expanduser(
    "~/workspace/section-zero/repo")
DEFAULT_HEAD = os.environ.get("SZ_HEAD_REF") or "FETCH_HEAD"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")

# Fill keys naming an input file that must already be landed. Outputs
# (target_files / may_create_paths) are deliberately absent: they do not
# exist yet by design.
INPUT_PATH_KEYS = (
    "asset_path", "evidence_path", "pdf_path", "pdf", "transcript",
    "unit_transcript", "video_json", "panel_list", "panel_map",
    "assemble_record", "registry_file", "unit_dir",
)
# <x>_sha -> sibling keys that may name its path, beyond x / x_path / x_file.
SHA_ALIASES = {
    "segments": ("panel_list", "segments"),
    "pdf": ("pdf_path", "asset_path", "pdf"),
    "evidence": ("evidence_path",),
    "registry": ("registry_file",),
    "asset": ("asset_path",),
    "transcript": ("transcript", "unit_transcript"),
    "video_json": ("video_json",),
    "panel_map": ("panel_map",),
    "assemble_record": ("assemble_record",),
}
# Bare `sha` pairs with the primary document path of the fill.
BARE_SHA_SIBLINGS = ("pdf", "asset_path", "pdf_path", "file", "path")

# C413 stage inputs for judges (Hadi 2026-12-16 12:53 "use your half built
# production system"; deviation round 9, agreed both leads): a judge /
# calibration instance is minted on the half-built artifact at the stage it
# consumes -- presence of that stage's inputs is required, approval/final
# status is NOT (an assembled-but-unapproved PDF is a valid FRESH-CHECK /
# LEGIBILITY input; requiring APPROVED would starve calibration). Each group
# is any-of fill/resolve keys; a fill missing a whole group is refused at
# mint/enqueue/claim-consume (lane_wake calls validate_entry), naming the
# missing stage input, instead of burning a lane run that discovers it.
JUDGE_STAGE_INPUTS = {
    "PDF-LEGIBILITY": (
        ("assembled-or-anchor PDF", ("pdf_file", "pdf", "pdf_path", "unit_pdf")),
        ("panel identity (panel_ids/record)", ("panel_ids", "record_file", "panel_list")),
    ),
    "PDF-FRESH-CHECK": (
        ("assembled PDF", ("pdf", "pdf_path", "pdf_file", "unit_pdf")),
        ("segments panel_list", ("panel_list", "segments", "segments_file")),
        ("assemble panel_map", ("panel_map",)),
        ("assemble record", ("assemble_record", "record_file")),
    ),
    "PDF-STAMP80": (
        ("candidate PDF", ("unit_pdf", "pdf", "pdf_path", "pdf_file")),
        ("legibility verdict at this sha",
         ("legibility_checklist", "legibility_note", "legibility_instance")),
        ("pdfscore file", ("pdf_score_file",)),
    ),
    "PDF-FINAL100": (
        ("candidate PDF", ("unit_pdf", "pdf", "pdf_path", "pdf_file")),
        ("segments", ("segments", "segments_file", "panel_list")),
        ("stamp80 instance", ("stamp_instance",)),
    ),
}


def _stage_input_errors(tid, iid, fill):
    """[error] for judge fills missing a consuming-stage input group."""
    groups = JUDGE_STAGE_INPUTS.get(tid)
    if not groups:
        return []
    resolve = fill.get("resolve") if isinstance(fill.get("resolve"), dict) else {}
    errs = []
    for label, keys in groups:
        def present(k):
            v = fill.get(k, resolve.get(k))
            if v in (None, "", [], {}):
                return False
            # Reservoir fills name not-yet-existing stage inputs with a
            # MISSING placeholder (live shape 2026-12-17: STAMP80 R3
            # legibility_instance "MISSING-no-DONE-..." +
            # legibility_checklist "..._MISSING.json", held_on says
            # replace at consumption). A placeholder is an absence with
            # a name, not an input: counting it present lets the fill
            # mint before its stage input exists [placeholder-is-presence].
            # Nested shapes carry the same placeholder: a list or dict
            # wrapping "MISSING-..." is still an absence with a name
            # (planted queueR383: both passed present() before this).
            def placeholder(x):
                if isinstance(x, str):
                    return "MISSING" in x
                if isinstance(x, (list, tuple)):
                    return any(placeholder(i) for i in x)
                if isinstance(x, dict):
                    return any(placeholder(i) for i in x.values())
                return False
            if placeholder(v):
                return False
            return True
        if not any(present(k) for k in keys):
            errs.append(
                f"{iid}: {tid} missing stage input '{label}' "
                f"(need one of {', '.join(keys)} in fill/resolve) -- mint it "
                f"on the half-built artifact at the stage {tid} consumes "
                f"(C413); approval/final status is not required")
    return errs


class Tree:
    """Read-only view of one landed git tree (repo + ref), cached lookups."""

    def __init__(self, repo, head, prefix=None):
        self.repo, self.head = repo, head
        self._cache = {}
        self._sha256 = {}
        self.error = None
        self.commit = None
        self.prefix = prefix
        try:
            r = self._git("rev-parse", "--verify", f"{head}^{{commit}}")
            if r.returncode != 0:
                self.error = (f"landed head {head!r} unreadable in {repo} "
                              f"({r.stderr.strip().splitlines()[-1] if r.stderr.strip() else 'git error'})")
                return
            self.commit = r.stdout.strip()
        except Exception as e:  # git missing / timeout: fail closed
            self.error = f"landed head {head!r} unreadable in {repo} ({e})"
            return
        if self.prefix is None:
            self.prefix = self._detect_prefix()

    def _git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args],
                              capture_output=True, text=True, timeout=60)

    def _detect_prefix(self):
        for cand in ("section-zero/jobs", ""):
            probe = f"{cand}/plans/job_types/_plan_jobs/mint_queue.json" if cand \
                else "plans/job_types/_plan_jobs/mint_queue.json"
            if self._lookup_raw(probe):
                return cand
        for cand in ("section-zero/jobs", ""):
            probe = f"{cand}/plans" if cand else "plans"
            if self._lookup_raw(probe):
                return cand
        return ""

    def _lookup_raw(self, treepath):
        """(type, sha) at head for an exact tree path, or None."""
        if treepath in self._cache:
            return self._cache[treepath]
        got = None
        try:
            r = self._git("ls-tree", self.commit, "--", treepath)
            line = r.stdout.strip().splitlines()[0] if r.stdout.strip() else ""
            m = re.match(r"\d+ (\w+) ([0-9a-f]{40})\t", line)
            if r.returncode == 0 and m:
                got = (m.group(1), m.group(2))
        except Exception:
            got = None
        self._cache[treepath] = got
        return got

    def lookup(self, path):
        """(type, blob_sha) for a fill path (plans/...), or None if absent."""
        p = path.strip().strip("/")
        treepath = f"{self.prefix}/{p}" if self.prefix else p
        return self._lookup_raw(treepath)

    def read(self, path):
        """Bytes of a fill path at head, or None if absent/unreadable."""
        got = self.lookup(path)
        if not got or got[0] != "blob":
            return None
        r = subprocess.run(["git", "-C", self.repo, "cat-file", "blob", got[1]],
                           capture_output=True, timeout=60)
        return r.stdout if r.returncode == 0 else None

    def type_text(self, tid):
        """Type file text at head (plans/job_types/**/<tid>.md, review/later
        folders excluded), or None when no such type file is landed."""
        if not hasattr(self, "_type_texts"):
            self._type_texts = {}
        if tid in self._type_texts:
            return self._type_texts[tid]
        text = None
        root = f"{self.prefix}/plans/job_types" if self.prefix else "plans/job_types"
        try:
            r = self._git("ls-tree", "-r", "--name-only", self.commit, "--", root)
            cands = [p for p in r.stdout.splitlines()
                     if p.endswith(f"/{tid}.md")
                     and "/_" not in p[len(root):]]
            if cands:
                p = sorted(cands, key=len)[0]
                rel = p[len(self.prefix) + 1:] if self.prefix else p
                raw = self.read(rel)
                text = raw.decode("utf-8", "replace") if raw is not None else None
        except Exception:
            text = None
        self._type_texts[tid] = text
        return text

    def sha256_of(self, blob_sha):
        if blob_sha not in self._sha256:
            r = subprocess.run(["git", "-C", self.repo, "cat-file", "blob", blob_sha],
                               capture_output=True, timeout=60)
            self._sha256[blob_sha] = (hashlib.sha256(r.stdout).hexdigest()
                                      if r.returncode == 0 else None)
        return self._sha256[blob_sha]


def _bad_path(path):
    return (not isinstance(path, str) or not path.strip()
            or path.startswith("/") or ".." in path.split("/")
            or any(c in path for c in "*? \t\n"))


def _pins_of(fill):
    """[(field, path, pin)] every pinned input the fill names, deduped.
    pin None = path named without a pin (source entries only)."""
    out, seen = [], set()

    def add(field, path, pin):
        key = (path, pin)
        if key in seen:
            return
        seen.add(key)
        out.append((field, path, pin))

    src = fill.get("source")
    if isinstance(src, list):
        for i, s in enumerate(src):
            if isinstance(s, dict):
                add(f"source[{i}]", s.get("path"), s.get("sha"))
            elif isinstance(s, str):
                if "@" in s:
                    path, _, pin = s.rpartition("@")
                    add(f"source[{i}]", path.strip(), pin.strip())
                else:
                    add(f"source[{i}]", s.strip(), None)
            else:
                add(f"source[{i}]", None, None)
    for src_dict in (fill, fill.get("resolve") or {}):
        if not isinstance(src_dict, dict):
            continue
        for k, v in src_dict.items():
            if not isinstance(v, str):
                continue
            if k == "sha":
                base, sibs = "sha", BARE_SHA_SIBLINGS
            elif k.endswith("_sha256"):
                base = k[:-7]
                sibs = SHA_ALIASES.get(base, ()) + (base, f"{base}_path", f"{base}_file")
            elif k.endswith("_sha"):
                base = k[:-4]
                sibs = SHA_ALIASES.get(base, ()) + (base, f"{base}_path", f"{base}_file")
            else:
                continue
            if not (HEX40.match(v) or HEX64.match(v)):
                continue  # not a hash pin (e.g. a label); nothing to verify
            for sib in sibs:
                p = src_dict.get(sib) or fill.get(sib)
                if isinstance(p, str) and "/" in p and not _bad_path(p):
                    add(k, p, v)
                    break
    return out


def _producer_id(path):
    """Instance id owning plans/job_instances/<id>/<file>, else None."""
    m = re.match(r"plans/job_instances/([^/]+)/[^/]+$", path or "")
    return m.group(1) if m else None


def _chain_segment_pins(tree, pages_file):
    """segments.json paths pinned by pages_file's producer chain
    (SEG-IMAGE instance -> its draft producer -> ...), BFS depth 3."""
    pins, seen, frontier = set(), set(), [_producer_id(pages_file)]
    for _ in range(3):
        nxt = []
        for pid in frontier:
            if not pid or pid in seen:
                continue
            seen.add(pid)
            raw = tree.read(f"plans/job_instances/{pid}.md")
            if raw is None:
                continue
            fm = raw.decode("utf-8", "replace").split("\n---", 1)[0]
            for src in re.findall(r"^- path:\s*(\S+)\s*$", fm, re.M):
                if src.endswith("/segments.json"):
                    pins.add(src)
                nxt.append(_producer_id(src))
        frontier = nxt
    return pins


def _assemble_plan_errors(tid, iid, fill, tree):
    """A-138: refuse an ASSEMBLE mint whose pages_files do not chain to
    the same segment plan as segments_file (see module docstring)."""
    if tid != "PDF-ASSEMBLE":
        return []
    resolve = fill.get("resolve") if isinstance(fill.get("resolve"), dict) else {}

    def field(k):
        return fill.get(k, resolve.get(k))

    seg_file, pages = field("segments_file"), field("pages_files")
    if not isinstance(seg_file, str) or _bad_path(seg_file):
        return [f"{iid}: PDF-ASSEMBLE segments_file missing/unusable ({seg_file!r}) "
                f"-- plan consistency unverifiable, refusing (A-138)"]
    if (not isinstance(pages, list) or not pages
            or any(not isinstance(p, str) or _bad_path(p) for p in pages)):
        return [f"{iid}: PDF-ASSEMBLE pages_files missing/unusable ({pages!r}) "
                f"-- plan consistency unverifiable, refusing (A-138)"]
    errs = []
    pinned = {path for _f, path, _p in _pins_of(fill)}
    for p in [seg_file] + pages:
        if p not in pinned:
            errs.append(f"{iid}: {p} not pinned in source -- an ASSEMBLE mint "
                        f"pins segments_file and every pages_file (A-138)")
    raw = tree.read(seg_file)
    try:
        doc = json.loads(raw) if raw is not None else None
        segs = doc["segments"] if isinstance(doc, dict) else doc
        plan = {s["id"]: [p["id"] if isinstance(p, dict) else p
                           for p in s["panels"]] for s in segs}
        if not plan or any(not v for v in plan.values()):
            raise ValueError("empty segment/panels")
    except Exception as e:
        return errs + [f"{iid}: segments_file {seg_file} unreadable at head "
                       f"({e}) -- refusing (A-138)"]
    seg_ids = field("segment_ids")
    if isinstance(seg_ids, list) and seg_ids != list(plan):
        errs.append(f"{iid}: segment_ids {seg_ids} != segments_file {seg_file} "
                    f"order {list(plan)} (A-138)")
    pid = _producer_id(seg_file)
    if pid:
        raw = tree.read(f"plans/job_instances/{pid}.md")
        m = re.search(r"^superseded_for_production:\s*(.+?)\s*$",
                      raw.decode("utf-8", "replace"), re.M) if raw else None
        if m and m.group(1).strip("'\"").lower() not in ("", "false", "no"):
            errs.append(f"{iid}: segments_file {seg_file} producer {pid} is "
                        f"superseded_for_production ({m.group(1)}) -- mint on "
                        f"the canonical plan (A-138)")
    seen = []
    for pf in pages:
        raw = tree.read(pf)
        try:
            page = json.loads(raw) if raw is not None else None
            seg, pids = page["segment"], list(page["panel_ids"])
        except Exception as e:
            errs.append(f"{iid}: pages_file {pf} unreadable at head ({e}) "
                        f"-- refusing (A-138)")
            continue
        seen.append(seg)
        if plan.get(seg) != pids:
            errs.append(f"{iid}: plan mismatch (A-138): {pf} segment {seg} "
                        f"panel_ids {pids} != segments_file {seg_file} "
                        f"{seg} panels {plan.get(seg)} -- pages_files chain "
                        f"to a different segment plan than segments_file")
        for pin in sorted(_chain_segment_pins(tree, pf)):
            if pin == seg_file:
                continue
            # Material only: a chain pin to another plan whose grouping
            # for this segment is identical (U6 S1: P1,P2 in both plans)
            # is provenance, not a mismatch; differing grouping refuses.
            try:
                pdoc = json.loads(tree.read(pin))
                psegs = pdoc["segments"] if isinstance(pdoc, dict) else pdoc
                pplan = {s["id"]: [p["id"] if isinstance(p, dict) else p
                                    for p in s["panels"]] for s in psegs}
                material = pplan.get(seg) != plan.get(seg)
            except Exception:
                material = True
            if material:
                errs.append(f"{iid}: plan mismatch (A-138): {pf} producer "
                            f"chain pins {pin} != segments_file {seg_file} "
                            f"and segment {seg} grouping differs between plans")
    if sorted(seen) != sorted(plan):
        errs.append(f"{iid}: pages_files segments {seen} do not cover "
                    f"segments_file {seg_file} segments {list(plan)} (A-138)")
    return errs


TOKEN_RE = re.compile(r"<([A-Za-z][A-Za-z0-9_ .-]*)>(@file)?")  # jobs.TOKEN_RE


def _placeholder_errors(tid, iid, fill, tree):
    """A-1052: refuse a queued fill that cannot resolve the CURRENT type's
    deliverable/review placeholders (stale fill vs renamed/added tokens),
    instead of letting lane mint-on-empty discover it every wake. No type
    file at head = nothing to check against (synthetic/unlanded type)."""
    text = tree.type_text(tid)
    if not text:
        return []
    fm = text.split("\n---", 1)[0]
    blocks, cur = {}, None
    for ln in fm.splitlines():
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):", ln)
        if m:
            cur = m.group(1)
            blocks[cur] = [ln]
        elif cur:
            blocks[cur].append(ln)
    required = set()
    for key in ("deliverables", "review_method"):
        for ln in blocks.get(key, []):
            required.update(m.group(1) for m in TOKEN_RE.finditer(ln))
    resolve = fill.get("resolve") if isinstance(fill.get("resolve"), dict) else {}
    scope = fill.get("scope") if isinstance(fill.get("scope"), dict) else {}
    available = (set(fill) | set(resolve) | {"instance_id"}
                 | {f"scope.{k}" for k, v in scope.items() if v not in ("", None)})
    missing = sorted(required - available)
    if not missing:
        return []
    return [f"{iid}: {tid} fill cannot resolve current-type placeholders "
            f"{missing} -- add them to fill.resolve (stale fill vs type "
            f"version at head; mint would refuse unresolved, A-1052)"]


def validate_entry(entry, tree):
    """[error, ...] for one {type, fill} entry against the landed tree.
    Empty = the fill may be enqueued / consumed."""
    if tree.error:
        return [f"gate unavailable, refusing (fail closed): {tree.error}"]
    if not isinstance(entry, dict):
        return [f"entry is not an object: {entry!r}"]
    tid, fill = entry.get("type"), entry.get("fill")
    if not tid or not isinstance(fill, dict):
        return [f"entry missing type/fill: type={tid!r}"]
    iid = fill.get("instance_id")
    if not iid or not isinstance(iid, str):
        return [f"{tid}: fill missing instance_id"]
    errs = []
    if tree.lookup(f"plans/job_instances/{iid}.md"):
        errs.append(f"{iid}: already minted at head "
                    f"(plans/job_instances/{iid}.md exists) -- stale queue entry")
    src = fill.get("source")
    if not isinstance(src, list) or not src:
        errs.append(f"{iid}: source missing/empty -- no input pins to verify")
    for field, path, pin in _pins_of(fill):
        if _bad_path(path):
            errs.append(f"{iid}: {field} names no usable path ({path!r})")
            continue
        got = tree.lookup(path)
        if got is None:
            errs.append(f"{iid}: {field} source absent at head: {path} "
                        f"(pinned {pin}) -- land it first or drop the fill")
            continue
        typ, blob = got
        if pin is None or (isinstance(pin, str) and not pin.strip()):
            errs.append(f"{iid}: {field} source unpinned: {path} -- pin it or drop it")
        elif not isinstance(pin, str) or not (HEX40.match(pin) or HEX64.match(pin)):
            errs.append(f"{iid}: {field} pin malformed for {path}: {pin!r} "
                        f"(want 40-hex blob sha or 64-hex sha256)")
        elif typ != "blob":
            errs.append(f"{iid}: {field} pin on non-file {path} (tree type {typ})")
        elif HEX40.match(pin) and pin != blob:
            errs.append(f"{iid}: {field} stale pin for {path}: "
                        f"pinned {pin} != head blob {blob} -- repin from landed head")
        elif HEX64.match(pin):
            head256 = tree.sha256_of(blob)
            if pin != head256:
                errs.append(f"{iid}: {field} stale pin for {path}: "
                            f"pinned sha256 {pin} != head sha256 {head256} "
                            f"(head blob {blob}) -- repin from landed head")
    errs += _stage_input_errors(tid, iid, fill)
    errs += _assemble_plan_errors(tid, iid, fill, tree)
    errs += _placeholder_errors(tid, iid, fill, tree)
    for k in INPUT_PATH_KEYS:
        p = fill.get(k)
        if isinstance(p, str) and "/" in p and not _bad_path(p):
            if tree.lookup(p) is None:
                errs.append(f"{iid}: {k} absent at head: {p} -- land it first or drop the fill")
    # dedupe, keep order
    return list(dict.fromkeys(errs))


def load_queue(path):
    """(doc, error): malformed queue is an error, never an empty queue."""
    try:
        doc = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        return None, f"queue {path} unreadable/malformed ({e}) -- refusing (fail closed)"
    if not isinstance(doc, dict) or not isinstance(doc.get("queue"), list):
        return None, f"queue {path} malformed (need object with queue list) -- refusing (fail closed)"
    return doc, None


def check_queue(path, tree):
    """(exit_code, [lines]) validating every queued entry."""
    doc, err = load_queue(path)
    if err:
        return 1, [f"REFUSED {err}"]
    lines, bad = [], 0
    seen = set()
    for entry in doc["queue"]:
        iid = ((entry or {}).get("fill") or {}).get("instance_id") \
            if isinstance(entry, dict) else None
        errs = validate_entry(entry, tree)
        if iid and iid in seen:
            errs.append(f"{iid}: duplicate instance_id in queue")
        if iid:
            seen.add(iid)
        if errs:
            bad += 1
            lines += [f"REFUSED {e}" for e in errs]
        else:
            lines.append(f"PASS {entry.get('type')} {iid} "
                         f"({len(_pins_of(entry['fill']))} pins at head {tree.commit[:12]})")
    lines.append(f"mint_queue_gate check: {len(doc['queue']) - bad}/{len(doc['queue'])} "
                 f"entries pass at head {tree.commit[:12] if tree.commit else '?'}")
    return (1 if bad else 0), lines


def enqueue(tid, fill, queue_path, tree):
    """Validate then append; refusal writes nothing. (exit_code, [lines])"""
    doc, err = load_queue(queue_path)
    if err:
        return 1, [f"REFUSED {err}"]
    entry = {"type": tid, "fill": fill}
    errs = validate_entry(entry, tree)
    iid = (fill or {}).get("instance_id")
    if any(((e or {}).get("fill") or {}).get("instance_id") == iid
           for e in doc["queue"] if isinstance(e, dict)):
        errs.append(f"{iid}: already in queue -- duplicate enqueue refused")
    if errs:
        return 1, [f"REFUSED {e}" for e in errs] + ["enqueue refused: queue unchanged"]
    doc["queue"].append(entry)
    tmp = queue_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    os.replace(tmp, queue_path)
    return 0, [f"enqueued {tid} {iid} ({len(_pins_of(fill))} pins verified "
               f"at head {tree.commit[:12]}); queue now {len(doc['queue'])}"]


def _opts(argv):
    """(--repo, --head, --prefix, --queue, positionals) or raises ValueError."""
    repo, head, prefix, queue, pos = DEFAULT_REPO, DEFAULT_HEAD, None, DEFAULT_QUEUE, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--repo", "--head", "--prefix", "--queue"):
            if i + 1 >= len(argv):
                raise ValueError(f"{a} needs a value")
            if a == "--repo":
                repo = argv[i + 1]
            elif a == "--head":
                head = argv[i + 1]
            elif a == "--prefix":
                prefix = argv[i + 1].strip("/")
            else:
                queue = argv[i + 1]
            i += 2
        elif a.startswith("--"):
            raise ValueError(f"unknown option {a}")
        else:
            pos.append(a)
            i += 1
    return repo, head, prefix, queue, pos


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if not argv or argv[0] not in ("check", "enqueue"):
        print(__doc__)
        return 2
    try:
        repo, head, prefix, queue, pos = _opts(argv[1:])
    except ValueError as e:
        print(f"usage: {e}")
        return 2
    tree = Tree(repo, head, prefix)
    if argv[0] == "check":
        if len(pos) != 1:
            print("usage: mint_queue_gate.py check <queue.json> [--repo DIR] [--head REF]")
            return 2
        code, lines = check_queue(pos[0], tree)
    else:
        if len(pos) != 2:
            print("usage: mint_queue_gate.py enqueue <type> <fill.json> [--queue Q] "
                  "[--repo DIR] [--head REF]")
            return 2
        tid, fill_path = pos
        try:
            fill = json.load(open(fill_path, encoding="utf-8"))
        except Exception as e:
            print(f"REFUSED fill {fill_path} unreadable/malformed ({e}) -- refusing (fail closed)")
            return 1
        if isinstance(fill, dict) and isinstance(fill.get("fill"), dict):
            if fill.get("type") and fill["type"] != tid:
                print(f"REFUSED fill file type {fill['type']!r} != enqueue type {tid!r}")
                return 1
            fill = fill["fill"]
        if not isinstance(fill, dict):
            print(f"REFUSED fill {fill_path} is not an object -- refusing (fail closed)")
            return 1
        code, lines = enqueue(tid, fill, queue, tree)
    print("\n".join(lines))
    return code


def selftest():
    import tempfile
    cases = []

    def run(name, cond, detail=""):
        cases.append((name, bool(cond), detail))

    with tempfile.TemporaryDirectory() as td:
        repo = os.path.join(td, "repo")
        base = os.path.join(repo, "section-zero", "jobs", "plans")
        env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", HOME=td)

        def git(*args, **kw):
            return subprocess.run(["git", "-C", repo, *args], capture_output=True,
                                  text=True, env=env, **kw)

        os.makedirs(os.path.join(base, "context", "units", "unit-10"))
        os.makedirs(os.path.join(base, "context", "assets"))
        os.makedirs(os.path.join(base, "job_types", "_plan_jobs"))
        os.makedirs(os.path.join(base, "job_instances"))
        files = {
            "context/units/unit-10/storyboard.pdf": b"storyboard v3 bytes",
            "context/units/unit-10/TRANSCRIPT_LOCKED.md": b"transcript\n",
            "context/assets/registry-test-noema.json": b'{"entries": []}\n',
            "job_instances/T-U9-noema-R9.md": b"already minted\n",
            "job_types/_plan_jobs/mint_queue.json": b'{"_about": "t", "queue": [], "dropped": []}\n',
            # A-1052 plant: current type names <segments_file>/<unit_num>
            "job_types/pdf/T-PH.md": (
                b"---\ntype_id: T-PH\nversion: 2\n"
                b"review_method: \"check <segments_file> for unit <unit_num>\"\n"
                b"deliverables: [{\"kind\": \"file\", \"path\": \"plans/job_instances/<instance_id>/S.md\","
                b" \"check\": \"scene-lines --expect-from <segments_file> --unit <unit>\"}]\n---\n"),
        }
        # A-138 plants: U6 two DONE plans differing at P7 (S3/S4 boundary).
        def _plan(s3, s4):
            return json.dumps({"unit": "unit-06", "segments": [
                {"id": s, "panels": [{"id": p} for p in ps]} for s, ps in
                (("S1", ["P1", "P2"]), ("S2", ["P3", "P4", "P5"]),
                 ("S3", s3), ("S4", s4))]}).encode()

        def _pages(seg, pids):
            return json.dumps({"segment": seg, "panel_ids": pids,
                               "panel_count": len(pids)}).encode()

        files.update({
            "job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json":
                _plan(["P6"], ["P7", "P8", "P9", "P10"]),
            "job_instances/PDF-SEGMENT-U6-noema/segments.json":
                _plan(["P6", "P7"], ["P8", "P9", "P10"]),
            "job_instances/PDF-SEGMENT-U6-noema.md": (
                b"---\ninstance_id: PDF-SEGMENT-U6-noema\nlifecycle: DONE\n"
                b"superseded_for_production: 'canonical U6 plan is "
                b"PDF-SEGMENT-U6-ravi-PROD (n-2384)'\n---\n"),
            "job_instances/PDF-SEG-IMAGE-U6S1-ravi-PROD/pages.json":
                _pages("S1", ["P1", "P2"]),
            "job_instances/PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json":
                _pages("S2", ["P3", "P4", "P5"]),
            "job_instances/PDF-SEG-IMAGE-U6S3-ravi-PROD/pages.json":
                _pages("S3", ["P6"]),
            "job_instances/PDF-SEG-IMAGE-U6S4-ravi-PROD/pages.json":
                _pages("S4", ["P7", "P8", "P9", "P10"]),
            "job_instances/PDF-SEG-IMAGE-U6S1-noema/pages.json":
                _pages("S1", ["P1", "P2"]),
            "job_instances/PDF-SEG-IMAGE-U6S1-noema.md": (
                b"---\ninstance_id: PDF-SEG-IMAGE-U6S1-noema\nsource:\n"
                b"- path: plans/job_instances/PDF-SEG-DRAFT-U6S1-noema/draft.json\n"
                b"  sha: " + b"0" * 40 + b"\n---\n"),
            "job_instances/PDF-SEG-DRAFT-U6S1-noema.md": (
                b"---\ninstance_id: PDF-SEG-DRAFT-U6S1-noema\nsource:\n"
                b"- path: plans/job_instances/PDF-SEGMENT-U6-noema/segments.json\n"
                b"  sha: " + b"0" * 40 + b"\n---\n"),
            "job_instances/PDF-SEG-IMAGE-U6S3-noema/pages.json":
                _pages("S3", ["P6", "P7"]),
            "job_instances/PDF-SEG-IMAGE-U6S4-noema/pages.json":
                _pages("S4", ["P8", "P9", "P10"]),
            "job_instances/PDF-SEG-IMAGE-U6S3-ravi-PROD.md": (
                b"---\ninstance_id: PDF-SEG-IMAGE-U6S3-ravi-PROD\nsource:\n"
                b"- path: plans/job_instances/PDF-SEG-DRAFT-U6S3-ravi-PROD/draft.json\n"
                b"  sha: " + b"0" * 40 + b"\n---\n"),
            "job_instances/PDF-SEG-DRAFT-U6S3-ravi-PROD.md": (
                b"---\ninstance_id: PDF-SEG-DRAFT-U6S3-ravi-PROD\nsource:\n"
                b"- path: plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json\n"
                b"  sha: " + b"0" * 40 + b"\n---\n"),
            "job_instances/PDF-SEG-IMAGE-U6S3-noema.md": (
                b"---\ninstance_id: PDF-SEG-IMAGE-U6S3-noema\nsource:\n"
                b"- path: plans/job_instances/PDF-SEG-DRAFT-U6S3-noema/draft.json\n"
                b"  sha: " + b"0" * 40 + b"\n---\n"),
            "job_instances/PDF-SEG-DRAFT-U6S3-noema.md": (
                b"---\ninstance_id: PDF-SEG-DRAFT-U6S3-noema\nsource:\n"
                b"- path: plans/job_instances/PDF-SEGMENT-U6-noema/segments.json\n"
                b"  sha: " + b"0" * 40 + b"\n---\n"),
        })
        for rel, data in files.items():
            os.makedirs(os.path.dirname(os.path.join(base, rel)), exist_ok=True)
            with open(os.path.join(base, rel), "wb") as fh:
                fh.write(data)
        subprocess.run(["git", "init", "-q", repo], capture_output=True, env=env)
        git("config", "user.email", "gate@test")
        git("config", "user.name", "gate")
        git("add", "-A")
        git("commit", "-qm", "land inputs")
        head = git("rev-parse", "HEAD").stdout.strip()
        tree = Tree(repo, head)
        run("prefix auto-detected", tree.prefix == "section-zero/jobs", tree.prefix)

        def blob(rel):
            return git("rev-parse", f"HEAD:section-zero/jobs/plans/{rel}").stdout.strip()

        pdf = "plans/context/units/unit-10/storyboard.pdf"
        reg = "plans/context/assets/registry-test-noema.json"
        tr = "plans/context/units/unit-10/TRANSCRIPT_LOCKED.md"
        tr256 = hashlib.sha256(files["context/units/unit-10/TRANSCRIPT_LOCKED.md"]).hexdigest()
        fresh = {
            "instance_id": "T-U10-noema-R11", "side": "noema", "run_kind": "test",
            "objective": "o", "target_files": ["plans/job_instances/T-U10-noema-R11.md"],
            "source": [{"path": pdf, "sha": blob("context/units/unit-10/storyboard.pdf")},
                       {"path": reg, "sha": blob("context/assets/registry-test-noema.json")},
                       f"{tr} @{tr256}"],
            "pdf_path": pdf,
            "pdf_sha": hashlib.sha256(files["context/units/unit-10/storyboard.pdf"]).hexdigest(),
            "registry_file": reg,
        }
        queue = os.path.join(base, "job_types", "_plan_jobs", "mint_queue.json")

        absent = dict(fresh, instance_id="T-U10-noema-R12",
                      source=[{"path": "plans/context/units/unit-10/absent.pdf",
                               "sha": "a" * 40}])
        errs = validate_entry({"type": "T", "fill": absent}, tree)
        run("absent-source fill refused, path named",
            errs and "absent at head" in errs[0] and "absent.pdf" in errs[0], errs)
        code, _ = enqueue("T", absent, queue, tree)
        run("absent-source enqueue refused, no write",
            code == 1 and json.load(open(queue))["queue"] == [])

        stale = dict(fresh, instance_id="T-U10-noema-R13",
                     source=[{"path": reg, "sha": "b" * 40}])
        errs = validate_entry({"type": "T", "fill": stale}, tree)
        run("stale-registry-pin fill refused, pinned vs head named",
            errs and "stale pin" in errs[0] and "b" * 40 in errs[0]
            and blob("context/assets/registry-test-noema.json") in errs[0], errs)

        stale256 = dict(fresh, instance_id="T-U10-noema-R14", pdf_sha="c" * 64)
        errs = validate_entry({"type": "T", "fill": stale256}, tree)
        run("stale *_sha (sha256) fill refused",
            any("pdf_sha" in e and "stale pin" in e for e in errs), errs)

        code, lines = enqueue("T", fresh, queue, tree)
        doc = json.load(open(queue))
        run("fresh fill passes and enqueues",
            code == 0 and len(doc["queue"]) == 1
            and doc["queue"][0]["fill"]["instance_id"] == "T-U10-noema-R11"
            and doc.get("dropped") == [], lines)
        code, lines = check_queue(queue, tree)
        run("check passes fresh queue", code == 0 and "PASS T T-U10-noema-R11" in lines[0], lines)
        code, _ = enqueue("T", fresh, queue, tree)
        run("duplicate enqueue refused", code == 1
            and len(json.load(open(queue))["queue"]) == 1)

        minted = dict(fresh, instance_id="T-U9-noema-R9")
        errs = validate_entry({"type": "T", "fill": minted}, tree)
        run("already-minted refused", any("already minted at head" in e for e in errs), errs)

        # A-1052: v1-shaped fill (segments, no unit_num) vs current type
        stale_ph = dict(fresh, instance_id="T-PH-U10-ravi-R1", unit="unit-10",
                        segments="plans/job_instances/T-U9-noema-R9/segments.json",
                        resolve={"unit": "unit-10", "segments": "x/segments.json"})
        errs = validate_entry({"type": "T-PH", "fill": stale_ph}, tree)
        run("A-1052 stale fill refused naming segments_file+unit_num",
            any("segments_file" in e and "unit_num" in e for e in errs), errs)
        fresh_ph = dict(stale_ph, segments_file="x/segments.json", unit_num=10,
                        resolve={"unit": "unit-10", "segments_file": "x/segments.json",
                                 "unit_num": 10})
        errs = validate_entry({"type": "T-PH", "fill": fresh_ph}, tree)
        run("A-1052 complete fill passes placeholder gate",
            not any("placeholders" in e for e in errs), errs)

        badq = os.path.join(td, "bad.json")
        open(badq, "w").write("{not json")
        before = open(badq).read()
        code, lines = check_queue(badq, tree)
        run("malformed queue check refuses (fail closed)",
            code == 1 and "malformed" in lines[0], lines)
        code, _ = enqueue("T", dict(fresh, instance_id="T-U10-ravi-R11"), badq, tree)
        run("malformed queue enqueue refuses, file untouched",
            code == 1 and open(badq).read() == before)

        unpinned = dict(fresh, instance_id="T-U10-ravi-R12",
                        source=[{"path": pdf}])
        errs = validate_entry({"type": "T", "fill": unpinned}, tree)
        run("unpinned source refused", any("unpinned" in e for e in errs), errs)

        # C413 planted: half-built (unapproved assembled) stage inputs pass;
        # a judge fill missing its consuming-stage input is refused by name.
        half = dict(fresh, instance_id="PDF-FRESH-CHECK-U10-ravi-CAL1",
                    panel_list=tr, panel_map=tr, assemble_record=tr)
        errs = validate_entry({"type": "PDF-FRESH-CHECK", "fill": half}, tree)
        run("C413 half-built FRESH-CHECK stage inputs accepted",
            not any("stage input" in e for e in errs), errs)
        nostage = dict(half, instance_id="PDF-FRESH-CHECK-U10-ravi-CAL2")
        del nostage["panel_map"]
        errs = validate_entry({"type": "PDF-FRESH-CHECK", "fill": nostage}, tree)
        run("C413 FRESH-CHECK without panel_map refused, stage named",
            any("missing stage input 'assemble panel_map'" in e for e in errs), errs)
        leg = dict(fresh, instance_id="PDF-LEGIBILITY-U10-ravi-CAL1",
                   panel_ids=["anchor-p2"])
        errs = validate_entry({"type": "PDF-LEGIBILITY", "fill": leg}, tree)
        run("C413 LEGIBILITY pdf+panel_ids accepted (anchor/half-built)",
            not any("stage input" in e for e in errs), errs)
        leg2 = dict(fresh, instance_id="PDF-LEGIBILITY-U10-ravi-CAL2")
        errs = validate_entry({"type": "PDF-LEGIBILITY", "fill": leg2}, tree)
        run("C413 LEGIBILITY without panel identity refused",
            any("missing stage input 'panel identity" in e for e in errs), errs)
        stamp = dict(fresh, instance_id="PDF-STAMP80-U10-ravi-R1")
        errs = validate_entry({"type": "PDF-STAMP80", "fill": stamp}, tree)
        run("C413 STAMP80 without legibility/score stage inputs refused",
            sum("missing stage input" in e for e in errs) == 2, errs)
        # Placeholder-is-presence (objquest80): reservoir STAMP80 fill
        # naming its future legibility input MISSING must refuse, not
        # pass as present; the same fill with a real legibility input
        # passes the stage check.
        ph = dict(fresh, instance_id="PDF-STAMP80-U8-noema-R3",
                  resolve={"unit_pdf": tr, "pdf_score_file": tr,
                           "legibility_instance":
                               "MISSING-no-DONE-PDF-LEGIBILITY-for-unit-08-sha",
                           "legibility_checklist":
                               "plans/context/units/unit-08/"
                               "legibility_checklist_MISSING.json"})
        errs = validate_entry({"type": "PDF-STAMP80", "fill": ph}, tree)
        run("placeholder MISSING legibility input refused, stage named",
            any("missing stage input 'legibility verdict" in e
                for e in errs), errs)
        real = dict(ph, instance_id="PDF-STAMP80-U8-noema-R3b",
                    resolve=dict(ph["resolve"],
                                 legibility_instance="PDF-LEGIBILITY-U8-noema-R6",
                                 legibility_checklist=tr))
        errs = validate_entry({"type": "PDF-STAMP80", "fill": real}, tree)
        run("real legibility input passes stage check",
            not any("stage input" in e for e in errs), errs)
        # Nested placeholder (queueR383): list/dict wrapping MISSING
        # must refuse like the bare string; real nested input passes.
        for label, legv in (("list", ["MISSING-no-DONE-legibility.json"]),
                            ("dict", {"id": "MISSING-no-DONE-legibility"})):
            nest = dict(ph, instance_id=f"PDF-STAMP80-U8-noema-R3{label}",
                        resolve=dict(ph["resolve"],
                                     legibility_instance=legv,
                                     legibility_checklist=legv))
            errs = validate_entry({"type": "PDF-STAMP80", "fill": nest}, tree)
            run(f"nested {label} MISSING legibility input refused",
                any("missing stage input 'legibility verdict" in e
                    for e in errs), errs)
        nest = dict(ph, instance_id="PDF-STAMP80-U8-noema-R3real",
                    resolve=dict(ph["resolve"],
                                 legibility_instance=["PDF-LEGIBILITY-U8-noema-R6"],
                                 legibility_checklist=tr))
        errs = validate_entry({"type": "PDF-STAMP80", "fill": nest}, tree)
        run("nested real legibility input passes stage check",
            not any("stage input" in e for e in errs), errs)

        # A-138: ASSEMBLE plan consistency (plant = U6 mismatched pairing).
        def _asm(iid, seg_file, page_files):
            pins = [seg_file] + page_files
            return {"instance_id": iid, "side": "ravi", "run_kind": "test",
                    "objective": "o", "segments_file": seg_file,
                    "pages_files": page_files,
                    "segment_ids": ["S1", "S2", "S3", "S4"],
                    "source": [{"path": p,
                                "sha": blob(p[len("plans/"):])} for p in pins]}

        seg_r = "plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json"
        seg_n = "plans/job_instances/PDF-SEGMENT-U6-noema/segments.json"
        pg_r = [f"plans/job_instances/PDF-SEG-IMAGE-U6S{k}-ravi-PROD/pages.json"
                for k in (1, 2, 3, 4)]
        pg_n = pg_r[:2] + [f"plans/job_instances/PDF-SEG-IMAGE-U6S{k}-noema/pages.json"
                           for k in (3, 4)]
        errs = validate_entry({"type": "PDF-ASSEMBLE",
                               "fill": _asm("PDF-ASSEMBLE-U6-ravi-T1", seg_r, pg_r)}, tree)
        run("A-138 clean ASSEMBLE pairing passes", errs == [], errs)
        plant = _asm("PDF-ASSEMBLE-U6-ravi-T2", seg_r, pg_n)
        errs = validate_entry({"type": "PDF-ASSEMBLE", "fill": plant}, tree)
        run("A-138 plant (ravi segments_file, noema-chained pages) refused",
            any("plan mismatch (A-138)" in e and "S3" in e for e in errs)
            and any("producer chain pins" in e and seg_n in e for e in errs), errs)
        code, _ = enqueue("PDF-ASSEMBLE", plant, queue, tree)
        run("A-138 plant enqueue exits nonzero, queue unchanged",
            code == 1 and len(json.load(open(queue))["queue"]) == 1)
        errs = validate_entry({"type": "PDF-ASSEMBLE",
                               "fill": _asm("PDF-ASSEMBLE-U6-ravi-T3", seg_n, pg_r)}, tree)
        run("A-138 reverse pairing (noema segments_file, ravi pages) refused",
            any("plan mismatch (A-138)" in e for e in errs), errs)
        errs = validate_entry({"type": "PDF-ASSEMBLE",
                               "fill": _asm("PDF-ASSEMBLE-U6-noema-T4", seg_n, pg_n)}, tree)
        run("A-138 superseded-for-production plan refused even when consistent",
            any("superseded_for_production" in e for e in errs)
            and not any("plan mismatch" in e for e in errs), errs)
        pg_s1n = ["plans/job_instances/PDF-SEG-IMAGE-U6S1-noema/pages.json"] + pg_r[1:]
        errs = validate_entry({"type": "PDF-ASSEMBLE",
                               "fill": _asm("PDF-ASSEMBLE-U6-ravi-T6", seg_r, pg_s1n)}, tree)
        run("A-138 identical-grouping chain pin (U6 S1) passes", errs == [], errs)
        unpinned_asm = _asm("PDF-ASSEMBLE-U6-ravi-T5", seg_r, pg_r)
        unpinned_asm["source"] = unpinned_asm["source"][1:]
        errs = validate_entry({"type": "PDF-ASSEMBLE", "fill": unpinned_asm}, tree)
        run("A-138 unpinned segments_file refused",
            any("not pinned in source" in e and seg_r in e for e in errs), errs)

        dead = Tree(repo, "refs/does/not/exist")
        errs = validate_entry({"type": "T", "fill": fresh}, dead)
        run("unreadable head refuses (fail closed)",
            errs and "fail closed" in errs[0], errs)

    bad = [(n, d) for n, ok, d in cases if not ok]
    for n, d in bad:
        print(f"FAIL {n}: {d}")
    print(f"mint_queue_gate selftest {len(cases) - len(bad)}/{len(cases)}"
          + (" PASS" if not bad else " FAIL"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

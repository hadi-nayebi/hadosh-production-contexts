#!/usr/bin/env python3
"""mint_queue_gate.py -- landed-tree gate for mint_queue fills (ask A-126).

Rule source: Noema n-2367 (2026-12-16 23:27), third recurrence tonight --
ASSET-ADOPT R11 fills queued sourcing a storyboard PDF absent at head with
a registry pin stale vs head, and an earlier fill existed only locally
("phantom claimable"). Enqueueing (or consuming) a fill must refuse when
its inputs are not landed in git: every source path exists at the landed
head, every pin equals the head blob, or the fill is refused with the
missing/stale path named. Never guess a repin.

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
            return v not in (None, "", [], {})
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
        }
        for rel, data in files.items():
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

#!/usr/bin/env python3
"""best_output.py -- C452/A-615: best output carries forward.

Hadi 2026-12-17 22:39 (r-2116): "Has there been any update in the PDF so
far during the previous runs weren't the minted jobs supposed to do the
same thing?" Every test round must pass its best output forward as the
unit draft; a mint that starts from an older/worse draft throws the
improvement away. Until now drafts were only versioned PDFs under
context/units/unit-NN/ plus score/stamp notes -- no best-so-far pointer
existed, so nothing could refuse a stale-draft mint.

Pointer: core/jobs/_best_drafts.json
  {"units": {"unit-08": {"path": "plans/context/units/unit-08/...pdf",
     "sha": "<git blob sha>", "version": 31, "score": 80,
     "instance_id": "...", "updated_at": "...", "evidence": "..."}}}

Gate (errors(), called at the CLAIMABLE flip): a unit-PDF job
(type_id PDF-* or UNIT-PDF) whose identifiable draft input is PROVABLY
older/worse than the recorded best for that unit is refused, named
`best-output-carries-forward`. Provably = input version < best version,
or input score < best score, or an explicitly declared base draft
(base_draft/draft_input/unit_pdf/best_draft field) whose sha is not the
best sha and whose version does not exceed the best version. Anything
not provable passes (C439: minting/approving/pickup never pause; a job
that creates a draft from segments, names no draft input, or targets a
unit with no recorded best is untouched).

Carry-forward (record_pass()): a passing round (review verdict yes in
jobs.review) whose deliverable/target is a unit draft PDF updates the
pointer when it is not provably worse (higher version, or score >= best
score, or first record); a worse output never moves the pointer back.
The registry write rides the same landing as the DONE flip (the pusher
batches the working tree), so the next mint reads the new best.

Hooks: jobs.readiness + jobs.reactivate refuse the CLAIMABLE flip while
errors() is non-empty; jobs.review(yes) calls record_pass; batch_gate
rule 44 refuses landing an instance entering CLAIMABLE with errors and
refuses a _best_drafts.json landing that moves a pointer backward
(covers hand/batch flips that bypass jobs.py).

Usage: best_output.py --selftest | check <instance.md> |
       record <unit> <path> [score] [instance_id]
Exit 0 = ok, 3 = refused (reasons on stderr), 2 = usage.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTRY_NAME = "_best_drafts.json"
PDF_TYPE_RX = re.compile(r"^(PDF-|UNIT-PDF$)")
UNIT_RX = re.compile(r"unit[-_ ]?0*(\d{1,2})\b", re.I)
INSTANCE_UNIT_RX = re.compile(r"-U0*(\d{1,2})(?:S\d+)?(?:-|$)")
VERSION_RX = re.compile(r"[-_]v0*(\d{1,3})(?:[-_.]|$)", re.I)
DRAFT_FIELDS = ("base_draft", "draft_input", "unit_pdf", "best_draft",
                "input_draft")


def _registry_paths():
    roots = [HERE, os.path.join(HERE, "..", ".."), os.getcwd(),
             os.path.join(os.getcwd(), "plans"),
             os.path.expanduser("~/workspace/section-zero/polish/plans")]
    out = [os.path.join(HERE, REGISTRY_NAME)]
    for r in roots:
        out.append(os.path.normpath(os.path.join(r, "core", "jobs",
                                                 REGISTRY_NAME)))
        out.append(os.path.normpath(os.path.join(r, "plans", "core",
                                                 "jobs", REGISTRY_NAME)))
    return out


def load_registry(text=None):
    """{unit: {path, sha, version, score, ...}}; {} when unreadable.

    text: registry JSON supplied by the caller (batch_gate passes the
    manifest copy so a pointer update binds in the same landing)."""
    if text is None:
        for p in _registry_paths():
            if os.path.isfile(p):
                try:
                    text = open(p).read()
                    break
                except OSError:
                    continue
    if not text:
        return {}
    try:
        d = json.loads(text)
    except Exception:
        return {}
    units = d.get("units") if isinstance(d, dict) else None
    return units if isinstance(units, dict) else {}


def registry_path():
    for p in _registry_paths():
        if os.path.isfile(p):
            return p
    return os.path.join(HERE, REGISTRY_NAME)


def unit_of(fm):
    """'unit-08' for a unit-PDF instance, else None."""
    if not PDF_TYPE_RX.search(str(fm.get("type_id") or "")):
        return None
    cands = []
    scope = fm.get("scope") if isinstance(fm.get("scope"), dict) else {}
    cands += [scope.get("unit"), fm.get("unit"), fm.get("unit_dir")]
    resolve = fm.get("resolve") if isinstance(fm.get("resolve"), dict) else {}
    cands.append(resolve.get("unit_dir"))
    for c in cands:
        m = UNIT_RX.search(str(c or ""))
        if m:
            return "unit-%02d" % int(m.group(1))
    m = INSTANCE_UNIT_RX.search(str(fm.get("instance_id") or ""))
    if m:
        return "unit-%02d" % int(m.group(1))
    for s in fm.get("source") or []:
        if isinstance(s, dict):
            m = UNIT_RX.search(str(s.get("path") or ""))
            if m:
                return "unit-%02d" % int(m.group(1))
    return None


def _version(path):
    m = VERSION_RX.search(os.path.basename(str(path or "")))
    return int(m.group(1)) if m else None


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def draft_inputs(fm):
    """[(path, sha, score, explicit)] draft inputs this job consumes.

    Explicit: a declared base-draft field. Implicit: a source entry that
    is a unit draft PDF (context/units/unit-NN/*.pdf or a versioned
    unit-*.pdf). Other sources (transcripts, segments, feedback) are not
    drafts and never gate."""
    out = []
    for f in DRAFT_FIELDS:
        v = fm.get(f)
        if isinstance(v, dict) and v.get("path"):
            out.append((str(v["path"]), str(v.get("sha") or ""),
                        _num(v.get("score")), True))
        elif isinstance(v, str) and v.strip():
            out.append((v.strip(), "", _num(fm.get("draft_score")), True))
    resolve = fm.get("resolve") if isinstance(fm.get("resolve"), dict) else {}
    if isinstance(resolve.get("unit_pdf"), str) and resolve["unit_pdf"]:
        out.append((resolve["unit_pdf"], "", None, True))
    for s in fm.get("source") or []:
        if not isinstance(s, dict) or not s.get("path"):
            continue
        p = str(s["path"])
        base = os.path.basename(p)
        if not base.lower().endswith(".pdf"):
            continue
        if ("context/units/unit-" in p or
                re.search(r"unit[-_]?0*\d+.*[-_]v\d+", base, re.I)):
            out.append((p, str(s.get("sha") or ""),
                        _num(s.get("score")), False))
    seen, dedup = set(), []
    for row in out:
        if row[0] not in seen:
            seen.add(row[0]); dedup.append(row)
    return dedup


def _stale_reason(path, sha, score, explicit, best):
    """Why this draft input is provably older/worse than best, or None."""
    bv, bs = best.get("version"), _num(best.get("score"))
    iv = _version(path)
    if bv is not None and iv is not None and iv < int(bv):
        return f"draft v{iv} is older than best-so-far v{int(bv)}"
    if bs is not None and score is not None and score < bs:
        return f"draft score {score:g} is worse than best-so-far {bs:g}"
    if explicit and best.get("sha") and sha and sha != best["sha"] \
            and not (iv is not None and bv is not None and iv > int(bv)):
        return "declared base draft is not the best-so-far draft"
    if explicit and best.get("path") and not sha \
            and os.path.basename(path) != os.path.basename(best["path"]) \
            and not (iv is not None and bv is not None and iv > int(bv)):
        return "declared base draft is not the best-so-far draft"
    return None


def errors(fm, registry=None):
    """Best-output refusals for fm entering CLAIMABLE ([] = pass)."""
    unit = unit_of(fm)
    if not unit:
        return []
    reg = load_registry() if registry is None else registry
    best = reg.get(unit)
    if not isinstance(best, dict) or not best.get("path"):
        return []  # no recorded best: nothing provable, never block
    iid = fm.get("instance_id") or fm.get("type_id") or "instance"
    errs = []
    for path, sha, score, explicit in draft_inputs(fm):
        why = _stale_reason(path, sha, score, explicit, best)
        if why:
            errs.append(
                f"best-output-carries-forward: {iid} input draft {path} "
                f"is stale for {unit} ({why}; best-so-far is "
                f"{best['path']}"
                + (f" v{int(best['version'])}" if best.get("version")
                   is not None else "")
                + (f" score {_num(best['score']):g}"
                   if _num(best.get("score")) is not None else "")
                + "); remint on the best-so-far draft so the round "
                  "improves the PDF Hadi will approve (C452/A-615)")
    return errs


def _better(new, best):
    """True when new may replace best as the pointer (never backward)."""
    if not isinstance(best, dict) or not best.get("path"):
        return True
    nv, bv = new.get("version"), best.get("version")
    ns, bs = _num(new.get("score")), _num(best.get("score"))
    if ns is not None and bs is not None and ns < bs:
        return False
    if nv is not None and bv is not None and int(nv) < int(bv):
        return False
    if nv is not None and bv is not None and int(nv) > int(bv):
        return True
    if ns is not None and (bs is None or ns >= bs):
        return True
    # Same/unknown version and no score proof: only an explicit passing
    # round output reaches here, and it carries forward by definition.
    return nv is None and bv is None


def record_pass(fm, output_path=None, sha="", score=None, registry=None,
                write=True, at=""):
    """Passing round -> update the unit's best-so-far pointer.

    Returns (unit, row) when the pointer moved, else None. Output is
    the explicit output_path or the first unit-draft-PDF deliverable /
    target_file. A provably worse output never moves the pointer."""
    unit = unit_of(fm)
    if not unit:
        return None
    out = output_path
    if not out:
        cands = [d.get("path") for d in fm.get("deliverables") or []
                 if isinstance(d, dict)]
        cands += [t for t in fm.get("target_files") or []
                  if isinstance(t, str)]
        for c in cands:
            if c and str(c).lower().endswith(".pdf") and \
                    ("context/units/unit-" in str(c) or
                     re.search(r"unit[-_]?0*\d+", os.path.basename(str(c)),
                               re.I)):
                out = str(c); break
    if not out:
        return None
    if score is None:
        score = _num(fm.get("score")) or _num(
            (fm.get("review") or {}).get("score")
            if isinstance(fm.get("review"), dict) else None)
    row = {"path": out, "sha": sha or "",
           "version": _version(out), "score": score,
           "instance_id": fm.get("instance_id") or "",
           "updated_at": at,
           "evidence": "passing round carries forward (C452/A-615)"}
    reg = load_registry() if registry is None else dict(registry)
    if not _better(row, reg.get(unit)):
        return None
    reg[unit] = row
    if write:
        p = registry_path()
        with open(p, "w") as f:
            json.dump({"units": reg}, f, indent=1, sort_keys=True)
            f.write("\n")
    return unit, row


def pointer_regressions(old_text, new_text):
    """Units whose pointer moved backward between two registry texts."""
    old, new = load_registry(old_text), load_registry(new_text)
    out = []
    for unit, best in old.items():
        row = new.get(unit)
        if not isinstance(row, dict) or not row.get("path"):
            out.append(f"{unit} best-so-far pointer deleted")
        elif row.get("path") != best.get("path") and not _better(row, best):
            out.append(f"{unit} best-so-far pointer moved backward "
                       f"({best.get('path')} -> {row.get('path')})")
    return out


def selftest():
    ok = 0
    reg = {"unit-08": {"path": "plans/context/units/unit-08/"
                                "unit-08-ravi-v31.pdf",
                       "sha": "8d334c8f", "version": 31, "score": 80}}
    base = {"instance_id": "PDF-RAISE10-U8-ravi-R9",
            "type_id": "PDF-RAISE10", "scope": {"unit": "unit-08"}}
    stale = dict(base, source=[{"path": "plans/context/units/unit-08/"
                                        "unit-08-ravi-v29.pdf",
                                "sha": "aa"}])
    assert any("best-output-carries-forward" in e and "v29" in e
               for e in errors(stale, reg)); ok += 1  # stale refused
    best = dict(base, source=[{"path": "plans/context/units/unit-08/"
                                       "unit-08-ravi-v31.pdf",
                               "sha": "8d334c8f"}])
    assert errors(best, reg) == []; ok += 1  # best draft passes
    newer = dict(base, source=[{"path": "plans/context/units/unit-08/"
                                        "unit-08-ravi-v33.pdf",
                                "sha": "bb"}])
    assert errors(newer, reg) == []; ok += 1  # newer draft passes
    worse = dict(base, source=[{"path": "plans/context/units/unit-08/"
                                        "unit-08-ravi-v33.pdf",
                                "sha": "bb", "score": 71}])
    assert any("score 71" in e for e in errors(worse, reg)); ok += 1
    declared = dict(base, base_draft="plans/context/units/unit-08/"
                                     "unit-08-raise10-ravi-r30.pdf")
    assert any("not the best-so-far" in e
               for e in errors(declared, reg)); ok += 1  # declared stale
    nodraft = dict(base, source=[{"path": "plans/context/units/unit-08/"
                                          "TRANSCRIPT_LOCKED.md",
                                  "sha": "cc"}])
    assert errors(nodraft, reg) == []; ok += 1  # creates, not consumes
    assert errors(stale, {}) == []; ok += 1  # no pointer, never block
    assert errors(dict(stale, type_id="JSON-BEAT"), reg) == []; ok += 1
    # pointer update on a passing round, proven in-memory + on disk shape
    fm = dict(base, instance_id="PDF-RAISE10-U8-ravi-R10",
              deliverables=[{"kind": "pdf", "path":
                             "plans/context/units/unit-08/"
                             "unit-08-ravi-v34.pdf", "check": "x"}])
    moved = record_pass(fm, sha="dd", score=84, registry=dict(reg),
                        write=False, at="2026-12-19T18:49")
    assert moved and moved[0] == "unit-08" \
        and moved[1]["version"] == 34 and moved[1]["score"] == 84; ok += 1
    reg2 = dict(reg); reg2[moved[0]] = moved[1]
    assert errors(dict(base, source=[{"path": "plans/context/units/"
                                              "unit-08/unit-08-ravi-v31.pdf",
                                      "sha": "8d334c8f"}]), reg2), \
        "old best must be stale after carry-forward"; ok += 1
    worse_out = dict(fm, deliverables=[{"kind": "pdf", "path":
                                        "plans/context/units/unit-08/"
                                        "unit-08-ravi-v35.pdf",
                                        "check": "x"}])
    assert record_pass(worse_out, score=70, registry=dict(reg),
                       write=False) is None; ok += 1  # worse never moves
    old_t = json.dumps({"units": reg})
    back_t = json.dumps({"units": {"unit-08": {
        "path": "plans/context/units/unit-08/unit-08-ravi-v29.pdf",
        "version": 29, "score": 79}}})
    assert pointer_regressions(old_t, back_t); ok += 1  # backward refused
    fwd_t = json.dumps({"units": reg2})
    assert pointer_regressions(old_t, fwd_t) == []; ok += 1
    print(f"best_output selftest {ok}/{ok} ok")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        import yaml
        text = open(sys.argv[2]).read()
        fm = yaml.safe_load(text.split("---", 2)[1]) or {}
        errs = errors(fm)
        for e in errs:
            print(e, file=sys.stderr)
        sys.exit(3 if errs else 0)
    if len(sys.argv) >= 4 and sys.argv[1] == "record":
        fm = {"type_id": "UNIT-PDF", "scope": {"unit": sys.argv[2]},
              "instance_id": sys.argv[5] if len(sys.argv) > 5 else ""}
        moved = record_pass(
            fm, output_path=sys.argv[3],
            score=_num(sys.argv[4]) if len(sys.argv) > 4 else None)
        print(f"best-so-far {moved}" if moved
              else "pointer unchanged (not better than best-so-far)")
        sys.exit(0)
    print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
    sys.exit(2)

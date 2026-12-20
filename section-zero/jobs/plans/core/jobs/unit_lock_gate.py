#!/usr/bin/env python3
"""unit_lock_gate — C475 lock enforcement (Hadi 2026-12-19 16:18).

A unit locks only when PDF, JSON (every beat/scene/unit review-passed) and
assets (real needs table, every asset pinned + reviewed) are all 100%
together, with Hadi's lock stamp; after lock it changes only via an A/B
variant record. A unit Hadi scores 95 on live is NOT locked (2026-12-19
21:11, U1/U2 A/B era): drafts stay drafts, this gate never fakes a stamp.

Records: plans/context/locks/unit-NN.LOCK.json (schema unit-lock/1).
Completeness is computed from the record's real evidence fields (pdf
path+sha256+approved, beats gate/verdicts, assets pinned+reviewed,
asset_table), never from a self-declared percent alone.

Usage (exit 0 ok, 3 refused, 2 usage/unreadable):
  unit_lock_gate.py completeness LOCK.json   per-layer % + exact blockers
  unit_lock_gate.py check LOCK.json          refuse a LOCKED record that
                                             is not 100% x3 + Hadi stamp
  unit_lock_gate.py check-edit --locks-dir DIR [--ab-record FILE] PATH...
                                             refuse direct edits to a
                                             locked unit's files unless an
                                             A/B record naming the unit is
                                             supplied (ab_regions / AB record)
  unit_lock_gate.py --selftest               planted refusals + clean pass

Wired into batch_gate.validate (rule 45), which jobcommit.py imports, so a
sz-jobs landing carrying a LOCK record or a locked unit's files is refused
at enqueue; mint/approve/pickup paths are untouched.
"""
import glob, json, os, re, sys

HEX64 = re.compile(r"^[0-9a-f]{64}$")
LOCK_RX = re.compile(r"(^|/)context/locks/(unit-\d+)\.LOCK\.json$")
UNIT_PATH_RX = re.compile(r"(?:^|/)(?:context/units/(unit-\d+)/|context/locks/(unit-\d+)\.|"
                          r"(unit-\d+)\.json$|units/(unit-\d+)/)")
AB_PATH_RX = re.compile(r"(ab_regions|/ab/|(^|/)AB[-_]|ab[-_]record)", re.I)


def _pass(v):
    return v is True or (isinstance(v, str) and v.strip().upper() == "PASS")


def completeness(rec):
    """{layer: {ok, pct, evidence, blockers}} computed from real fields."""
    out = {}
    pdf = rec.get("pdf") or {}
    b = []
    if not pdf.get("path"):
        b.append("pdf.path missing")
    if not HEX64.match(str(pdf.get("sha256") or "")):
        b.append("pdf.sha256 not a sha256 pin")
    if "100" not in str(pdf.get("approved") or ""):
        b.append(f"pdf not Hadi-approved 100% (approved={pdf.get('approved')!r})")
    out["pdf"] = {"ok": not b, "pct": 100 if not b else 0,
                  "evidence": [pdf.get("path")] if pdf.get("path") else [],
                  "blockers": b}

    beats = rec.get("beats") or []
    verdicts = rec.get("verdicts") or rec.get("noema_verdicts") or []
    b = []
    if not beats:
        b.append("no beat records")
    bad = [str(x.get("id") or x.get("beat")) for x in beats
           if not (_pass((x.get("gate") or {}).get("pass"))
                   or _pass(x.get("verdict")) or _pass(x.get("result")))]
    if bad:
        b.append(f"beats not review-passed: {', '.join(bad[:8])}"
                 + (f" (+{len(bad)-8} more)" if len(bad) > 8 else ""))
    kinds = {("scene" if "SCENE" in str(v.get("id", "")).upper() else
              "unit" if "UNIT" in str(v.get("id", "")).upper() else "beat")
             for v in verdicts if _pass(v.get("result") or v.get("verdict"))}
    for need in ("scene", "unit"):
        if need not in kinds:
            b.append(f"no {need}-level PASS verdict record")
    failed = [str(v.get("id")) for v in verdicts
              if str(v.get("result") or v.get("verdict") or "").upper() == "FAIL"]
    if failed:
        b.append(f"FAIL verdicts present: {', '.join(failed[:8])}")
    good = len(beats) - len(bad)
    out["json"] = {"ok": not b,
                   "pct": round(100 * good / len(beats)) if beats else 0,
                   "evidence": [v.get("path") for v in verdicts if v.get("path")],
                   "blockers": b}

    assets = rec.get("assets") or []
    table = rec.get("asset_table") or {}
    b = []
    if not table.get("single_table"):
        b.append("no real asset needs table (asset_table.single_table missing)")
    if not assets:
        b.append("no asset rows")
    unpinned = [str(a.get("id")) for a in assets
                if not HEX64.match(str(a.get("sha256") or ""))
                or not (a.get("exists_sha_ok_now") or a.get("sha_matches_declared"))]
    if unpinned:
        b.append(f"assets not pinned+sha-verified: {len(unpinned)}/{len(assets)}"
                 f" (e.g. {', '.join(unpinned[:5])})")
    unreviewed = [str(a.get("id")) for a in assets
                  if str(a.get("status") or "").lower()
                  not in ("review-pass", "pass", "reviewed", "approved")]
    if unreviewed:
        b.append(f"assets not reviewed: {len(unreviewed)}/{len(assets)}"
                 f" (e.g. {', '.join(unreviewed[:5])})")
    undef = rec.get("undefined_references") or table.get("undefined_clip_ids") or []
    if undef:
        b.append(f"undefined asset references: {len(undef)} (e.g. "
                 f"{', '.join(str(x.get('id') if isinstance(x, dict) else x) for x in undef[:5])})")
    counts = table.get("counts") or {}
    if counts and counts.get("registry_rows") not in (None, len(assets)):
        b.append(f"asset count mismatch: registry_rows={counts.get('registry_rows')}"
                 f" vs {len(assets)} rows")
    ok_rows = len(assets) - len(set(unpinned) | set(unreviewed))
    out["assets"] = {"ok": not b,
                     "pct": round(100 * ok_rows / len(assets)) if assets else 0,
                     "evidence": [str(table.get("single_table"))] if table.get("single_table") else [],
                     "blockers": b}
    return out


def is_locked(rec):
    return str(rec.get("status") or "").strip().lower() == "locked" \
        and bool(rec.get("hadi_stamp"))


def lock_record_errs(rec):
    """Refusals for a LOCK record. Drafts are allowed (they prove nothing);
    a LOCKED record must be 100% x3 with evidence + Hadi stamp, no blockers."""
    status = str(rec.get("status") or "").strip().lower()
    if status.startswith("draft"):
        return []
    if status != "locked":
        return [f"unit lock: unknown status {rec.get('status')!r} "
                f"(draft* or locked only): {rec.get('unit')}"]
    errs = []
    comp = completeness(rec)
    for layer in ("pdf", "json", "assets"):
        if not comp[layer]["ok"]:
            errs.append(f"unit lock refused: {rec.get('unit')} {layer} not 100% "
                        f"({comp[layer]['pct']}%): " + "; ".join(comp[layer]["blockers"]))
        elif not comp[layer]["evidence"]:
            errs.append(f"unit lock refused: {rec.get('unit')} {layer} has no evidence path")
    if not rec.get("hadi_stamp"):
        errs.append(f"unit lock refused: {rec.get('unit')} has no hadi_stamp "
                    f"(only Hadi locks a unit; a 95/A-B-era unit is not locked)")
    leftovers = [x for x in (rec.get("missing_for_lock") or []) + (rec.get("blockers") or [])
                 if "hadi" not in str(x).lower() or "stamp" not in str(x).lower()]
    if leftovers:
        errs.append(f"unit lock refused: {rec.get('unit')} still lists blockers: "
                    + "; ".join(map(str, leftovers[:3])))
    return errs


def unit_of_path(path):
    m = UNIT_PATH_RX.search(path or "")
    if not m:
        return None
    return next(g for g in m.groups() if g)


def edit_errs(paths, locks, ab_texts=()):
    """locks: {unit: record}. Refuse direct edits to a locked unit's files
    unless an A/B record naming that unit rides along (ab_texts) or the
    path itself is an A/B variant path."""
    errs = []
    for p in paths:
        unit = unit_of_path(p)
        if not unit or unit not in locks or not is_locked(locks[unit]):
            continue
        if AB_PATH_RX.search(p):
            continue
        if any(unit in t or unit.replace("unit-0", "unit ") in t
               or unit.replace("unit-", "U") in t for t in ab_texts):
            continue
        errs.append(f"unit lock: direct edit to locked {unit} refused: {p} "
                    f"(locked units change only via an A/B variant record "
                    f"naming {unit}: ab_regions / AB record in the same change)")
    return errs


def load_record(text, where=""):
    rec = json.loads(text)
    if not isinstance(rec, dict) or not rec.get("unit"):
        raise ValueError(f"{where}: not a unit-lock record (no unit field)")
    return rec


def selftest():
    ok = 0
    full = {"unit": "unit-99", "status": "locked", "hadi_stamp": "msg-1",
            "pdf": {"path": "plans/context/units/unit-99/unit-99-APPROVED-v1.pdf",
                    "sha256": "a" * 64, "approved": "Hadi 100%"},
            "beats": [{"id": "B001", "gate": {"pass": True}}],
            "verdicts": [{"id": "U99-B001-R1", "result": "PASS", "path": "v/b.md"},
                         {"id": "U99-SCENE-R1", "result": "PASS", "path": "v/s.md"},
                         {"id": "U99-UNIT-R1", "result": "PASS", "path": "v/u.md"}],
            "asset_table": {"single_table": "ASSET_NEEDS_U99.md"},
            "assets": [{"id": "a1", "sha256": "b" * 64,
                        "exists_sha_ok_now": True, "status": "review-pass"}]}
    assert lock_record_errs(full) == []; ok += 1                      # clean pass
    for mutate, why in [
            (lambda r: r.update(hadi_stamp=None), "no stamp"),
            (lambda r: r["pdf"].update(approved="Hadi 95"), "pdf 95"),
            (lambda r: r["beats"][0]["gate"].update(**{"pass": False}), "beat unpassed"),
            (lambda r: r.update(verdicts=r["verdicts"][:1]), "no scene/unit verdict"),
            (lambda r: r["assets"][0].update(status="built"), "asset unreviewed"),
            (lambda r: r["assets"][0].update(sha256=""), "asset unpinned"),
            (lambda r: r.update(blockers=["B001 owed"]), "blockers listed")]:
        import copy
        r = copy.deepcopy(full); mutate(r)
        assert lock_record_errs(r), why; ok += 1
    draft = dict(full, status="DRAFT-awaiting-hadi-lock", hadi_stamp=None)
    assert lock_record_errs(draft) == []; ok += 1                     # draft allowed
    locks = {"unit-99": full}
    assert edit_errs(["plans/context/units/unit-99/unit-99.json"], locks); ok += 1
    assert edit_errs(["plans/context/units/unit-99/unit-99.json"], locks,
                     ['{"ab_regions": [{"unit": "unit-99", "region": "s1"}]}']) == []; ok += 1
    assert edit_errs(["plans/context/units/unit-99/ab/variant.json"], locks) == []; ok += 1
    assert edit_errs(["plans/context/units/unit-99/unit-99.json"],
                     {"unit-99": draft}) == []; ok += 1               # draft unit editable
    comp = completeness(dict(full, assets=[{"id": "x"}]))
    assert not comp["assets"]["ok"] and comp["assets"]["blockers"]; ok += 1
    print(f"unit_lock_gate selftest {ok}/{ok} PASS")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if len(argv) >= 3 and argv[1] in ("check", "completeness"):
        try:
            rec = load_record(open(argv[2]).read(), argv[2])
        except Exception as e:
            print(f"REFUSED: {e}"); return 2
        comp = completeness(rec)
        for layer in ("pdf", "json", "assets"):
            c = comp[layer]
            print(f"{rec['unit']} {layer}: {c['pct']}% "
                  f"{'OK' if c['ok'] else 'BLOCKED: ' + '; '.join(c['blockers'])}")
        print(f"{rec['unit']} status={rec.get('status')} "
              f"hadi_stamp={'yes' if rec.get('hadi_stamp') else 'MISSING'} "
              f"locked={is_locked(rec)}")
        if argv[1] == "completeness":
            return 0
        errs = lock_record_errs(rec)
        for e in errs:
            print(f"REFUSED: {e}")
        return 3 if errs else 0
    if len(argv) >= 4 and argv[1] == "check-edit":
        locks_dir, ab_texts, paths, i = None, [], [], 2
        while i < len(argv):
            if argv[i] == "--locks-dir":
                locks_dir = argv[i + 1]; i += 2
            elif argv[i] == "--ab-record":
                ab_texts.append(open(argv[i + 1]).read()); i += 2
            else:
                paths.append(argv[i]); i += 1
        locks = {}
        for f in glob.glob(os.path.join(locks_dir or "", "unit-*.LOCK.json")):
            try:
                rec = load_record(open(f).read(), f)
                locks[rec["unit"]] = rec
            except Exception as e:
                print(f"REFUSED: {e}"); return 2
        errs = edit_errs(paths, locks, ab_texts)
        for e in errs:
            print(f"REFUSED: {e}")
        return 3 if errs else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""blind_ledger_check — same-sha refusal gate for plans/hq/blind_scores.jsonl.

Agreed r-2406 (2026-12-19): one row per blind score
{unit, version, pdf_path, pdf_sha256 (full 64-hex), head, score, scorer,
date, review_file}; the checker refuses prefix-only or mismatched sha and
refuses appending a row whose pdf_sha256 already exists in the ledger
(D100 same-sha refusal: identical bytes are never blind-scored twice).

Usage:
  python3 plans/core/checks/blind_ledger_check.py check LEDGER [--root DIR]
      Validate every row. With --root, recompute sha256 of
      <root>/<pdf_path> for each row and refuse mismatch (root = repo
      checkout at the row's head; paths are repo-relative).
  python3 plans/core/checks/blind_ledger_check.py append LEDGER '<json row>'
      Validate the row, refuse if its pdf_sha256 is already in LEDGER,
      else append it.
  python3 plans/core/checks/blind_ledger_check.py --selftest
      Planted cases: clean append passes, same-sha append refuses
      (nonzero), prefix-only sha refuses, byte mismatch refuses.

Exit: 0 ok · 1 refusal/finding · 2 usage/unreadable.
"""
import datetime
import fcntl
import hashlib
import json
import os
import re
import sys
import tempfile

FIELDS = {"unit", "version", "pdf_path", "pdf_sha256", "head", "score",
          "scorer", "date", "review_file"}
# fullmatch everywhere: re "$" also matches before a trailing newline,
# so "a"*64+"\n" passed as a sha (planted 2026-12-19). ASCII digits
# only: \d also matches e.g. Arabic-Indic digits in a date.
SHA256_RE = re.compile(r"[0-9a-f]{64}")
HEAD_RE = re.compile(r"[0-9a-f]{7,40}")
DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# Canonical identity spellings only: planted v08 (alias of v8),
# unit-8 / unit-008 (aliases of unit-08), v0, fullwidth-digit and
# whitespace-padded unit/version all appended exit 0, each bypassing
# the duplicate unit+version gate under a second spelling.
UNIT_RE = re.compile(r"unit-(?!00)[0-9]{2}")
VERSION_RE = re.compile(r"v[1-9][0-9]*")
# Basename must itself carry the unit and version it claims: planted
# foo/bar.pdf labelled unit-99, a .txt, and unit-08 filename without a
# version token under a unit-09 label all appended exit 0 because the
# label check only fired when the old pattern happened to match.
PDF_NAME_RE = re.compile(r"(unit-[0-9]{2})(?:-.+)?-(v[1-9][0-9]*)\.pdf")


def _no_dup_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("duplicate JSON key: %r" % k)
        obj[k] = v
    return obj


def _strict_loads(text):
    # Duplicate keys: last-wins hid a duplicate pdf_sha256 behind a
    # second key (planted). NaN/Infinity are not strict JSON either.
    def reject(name):
        raise ValueError("non-strict JSON constant: %s" % name)
    return json.loads(text, object_pairs_hook=_no_dup_keys,
                      parse_constant=reject)


def row_errors(row):
    """Schema errors for one ledger row (header rows excluded by caller)."""
    errs = []
    if not isinstance(row, dict):
        return ["row is not a JSON object"]
    missing = FIELDS - set(row)
    if missing:
        errs.append("missing fields: %s" % ",".join(sorted(missing)))
    extra = set(row) - FIELDS - {"grandfathered"}
    if extra:
        errs.append("unknown fields: %s" % ",".join(sorted(extra)))
    sha = row.get("pdf_sha256")
    if not isinstance(sha, str) or not SHA256_RE.fullmatch(sha):
        errs.append("pdf_sha256 is not full 64-hex (prefix-only refused): %r" % (sha,))
    head = row.get("head")
    if not isinstance(head, str) or not HEAD_RE.fullmatch(head):
        errs.append("head is not a git sha: %r" % (head,))
    score = row.get("score")
    if not isinstance(score, int) or isinstance(score, bool) or not 0 <= score <= 100:
        errs.append("score is not an int in 0..100: %r" % (score,))
    date = row.get("date")
    if not isinstance(date, str) or not DATE_RE.fullmatch(date):
        errs.append("date is not YYYY-MM-DD: %r" % (date,))
    else:
        try:
            parsed = datetime.date.fromisoformat(date)
        except ValueError:
            errs.append("date is not a real calendar date: %r" % (date,))
        else:
            # Planted 2999-01-01 appended exit 0. One day of grace
            # covers a scorer a timezone ahead of the checker.
            if parsed > datetime.date.today() + datetime.timedelta(days=1):
                errs.append("date is in the future: %r" % (date,))
    for f in ("unit", "version", "pdf_path", "scorer", "review_file"):
        if not isinstance(row.get(f), str) or not row[f].strip():
            errs.append("%s is not a non-empty string: %r" % (f, row.get(f)))
    if isinstance(row.get("unit"), str) and not UNIT_RE.fullmatch(row["unit"]):
        errs.append("unit is not canonical unit-NN: %r" % (row["unit"],))
    if isinstance(row.get("version"), str) and not VERSION_RE.fullmatch(
            row["version"]):
        errs.append("version is not canonical vN (no leading zero): %r"
                    % (row["version"],))
    scorer = row.get("scorer")
    if isinstance(scorer, str) and scorer.strip() and (
            scorer != scorer.strip()
            or any(ord(c) < 32 or ord(c) == 127 for c in scorer)):
        errs.append("scorer has padding/control characters: %r" % (scorer,))
    def path_bad(p):
        # Repo-relative per the r-2406 row shape. Planted exit 0
        # before: Windows drive/UNC paths (isabs is POSIX-only),
        # backslashes, NUL/trailing-space, "." and empty segments.
        return (os.path.isabs(p) or "\\" in p or re.match(r"[A-Za-z]:", p)
                or any(ord(c) <= 32 or ord(c) == 127 for c in p)
                or any(seg in ("", ".", "..") for seg in p.split("/")))
    pdf_path = row.get("pdf_path")
    if isinstance(pdf_path, str) and pdf_path.strip():
        if path_bad(pdf_path):
            errs.append("pdf_path is not repo-relative: %r" % (pdf_path,))
    # Unit/version must agree with the pdf_path they claim to score:
    # planted unit-06 row pointing at unit-08 v8 bytes (and v99 label
    # on v8 bytes) appended exit 0, corrupting calibration truth.
    if isinstance(pdf_path, str) and pdf_path.strip():
        base_name = pdf_path.replace("\\", "/").rsplit("/", 1)[-1]
        m = PDF_NAME_RE.fullmatch(base_name)
        if not m:
            errs.append("pdf_path basename does not carry unit+version "
                        "as unit-NN-...-vN.pdf: %r" % (pdf_path,))
        else:
            if row.get("unit") != m.group(1):
                errs.append("unit %r does not match pdf_path %r"
                            % (row.get("unit"), pdf_path))
            if row.get("version") != m.group(2):
                errs.append("version %r does not match pdf_path %r"
                            % (row.get("version"), pdf_path))
        seg = [x for x in pdf_path.replace("\\", "/").split("/")
               if UNIT_RE.fullmatch(x)]
        if seg and row.get("unit") not in seg:
            errs.append("unit %r not in pdf_path segments %r"
                        % (row.get("unit"), pdf_path))
    review_file = row.get("review_file")
    if isinstance(review_file, str) and review_file.strip():
        if path_bad(review_file):
            errs.append("review_file is not repo-relative: %r"
                        % (review_file,))
    if "grandfathered" in row and row["grandfathered"] is not True:
        errs.append("grandfathered, when present, must be true")
    return errs


def load_ledger(path):
    """Return (rows, errors); rows = [(lineno, dict)], header row skipped."""
    rows, errs = [], []
    with open(path, encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                errs.append("line %d: blank line" % lineno)
                continue
            try:
                obj = _strict_loads(line)
            except ValueError as e:
                errs.append("line %d: invalid JSON (%s)" % (lineno, e))
                continue
            if isinstance(obj, dict) and obj.get("header") is True:
                if lineno != 1:
                    errs.append("line %d: header row only allowed at line 1" % lineno)
                # A header carrying scored-row fields hides that row from
                # the same-sha gate (planted: header+pdf_sha256, then the
                # same sha appended clean). Notes stay allowed.
                hidden = FIELDS & set(obj)
                if hidden:
                    errs.append("line %d: header row carries scored-row "
                                "fields: %s" % (lineno, ",".join(sorted(hidden))))
                continue
            rows.append((lineno, obj))
    return rows, errs


def check_ledger(path, root=None):
    rows, errs = load_ledger(path)
    seen = {}
    seen_uv = {}
    for lineno, row in rows:
        for e in row_errors(row):
            errs.append("line %d: %s" % (lineno, e))
        # One blind score per unit+version: planted same unit+version
        # under different bytes appended exit 0 (version redefinition).
        if isinstance(row, dict):
            uv = (row.get("unit"), row.get("version"))
            if all(isinstance(x, str) and x.strip() for x in uv):
                if uv in seen_uv:
                    errs.append("line %d: duplicate unit+version %s %s "
                                "(first at line %d) — version already "
                                "blind-scored" % (lineno, uv[0], uv[1],
                                                  seen_uv[uv]))
                else:
                    seen_uv[uv] = lineno
        sha = row.get("pdf_sha256") if isinstance(row, dict) else None
        if isinstance(sha, str) and SHA256_RE.fullmatch(sha):
            if sha in seen:
                errs.append("line %d: duplicate pdf_sha256 %s (first at line %d) "
                            "— same-sha refusal" % (lineno, sha, seen[sha]))
            else:
                seen[sha] = lineno
            if root:
                pdf = os.path.join(root, row.get("pdf_path", ""))
                # Symlink inside root pointing out hashes outside bytes
                # as if repo bytes (planted, exit 0 before).
                if os.path.commonpath([os.path.realpath(root),
                                        os.path.realpath(pdf)]) != os.path.realpath(root):
                    errs.append("line %d: pdf_path escapes root: %s"
                                % (lineno, row.get("pdf_path")))
                elif not os.path.isfile(pdf):
                    errs.append("line %d: pdf_path not found under root: %s"
                                % (lineno, row.get("pdf_path")))
                else:
                    h = hashlib.sha256()
                    with open(pdf, "rb") as fh:
                        for chunk in iter(lambda: fh.read(1 << 20), b""):
                            h.update(chunk)
                    if h.hexdigest() != sha:
                        errs.append("line %d: sha mismatch, bytes hash to %s, "
                                    "row says %s" % (lineno, h.hexdigest(), sha))
    return errs


def append_row(path, row):
    """Append row unless refused. Returns list of refusal errors."""
    errs = ["new row: %s" % e for e in row_errors(row)]
    if errs:
        return errs
    # Hold an exclusive lock across read-check-append: the unlocked
    # shape is a TOCTOU race where two same-sha appends both pass the
    # check before either writes (planted with a delayed writer).
    with open(path, "a+", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.seek(0)
        rows, load_errs = [], []
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                load_errs.append("line %d: blank line" % lineno)
                continue
            try:
                obj = _strict_loads(line)
            except ValueError as e:
                load_errs.append("line %d: invalid JSON (%s)" % (lineno, e))
                continue
            if isinstance(obj, dict) and obj.get("header") is True:
                if lineno != 1 or FIELDS & set(obj):
                    load_errs.append("line %d: bad header row" % lineno)
                continue
            rows.append((lineno, obj))
        if load_errs:
            return ["ledger unreadable: %s" % e for e in load_errs]
        # Existing rows must themselves be valid: appending onto a
        # ledger whose rows are schema-invalid (uppercase/whitespace/
        # prefix sha, score 999, internal duplicates) previously
        # passed exit 0 and laundered the bad ledger (planted).
        seen = {}
        seen_uv = {}
        for lineno, existing in rows:
            for e in row_errors(existing):
                load_errs.append("line %d: %s" % (lineno, e))
            if isinstance(existing, dict):
                uv = (existing.get("unit"), existing.get("version"))
                if all(isinstance(x, str) and x.strip() for x in uv):
                    if uv in seen_uv:
                        load_errs.append("line %d: duplicate unit+version "
                                         "%s %s (first at line %d)"
                                         % (lineno, uv[0], uv[1],
                                            seen_uv[uv]))
                    seen_uv.setdefault(uv, lineno)
                    if uv == (row.get("unit"), row.get("version")):
                        return ["duplicate unit+version refusal: %s %s "
                                "already blind-scored at line %d "
                                "(score %s by %s); a version is scored "
                                "once, new bytes need a new version"
                                % (uv[0], uv[1], lineno,
                                   existing.get("score"),
                                   existing.get("scorer"))]
            esha = existing.get("pdf_sha256") if isinstance(existing, dict) else None
            if isinstance(esha, str):
                # Normalized comparison: case/whitespace variants of the
                # same sha are the same bytes, not a new score.
                norm = esha.strip().lower()
                if norm in seen:
                    load_errs.append("line %d: duplicate pdf_sha256 "
                                     "(first at line %d)" % (lineno, seen[norm]))
                seen.setdefault(norm, lineno)
                if norm == row["pdf_sha256"]:
                    return ["same-sha refusal: pdf_sha256 %s already in ledger "
                            "at line %d (%s %s scored %s by %s); identical bytes "
                            "are not blind-scored twice"
                            % (row["pdf_sha256"], lineno, existing.get("unit"),
                               existing.get("version"), existing.get("score"),
                               existing.get("scorer"))]
        if load_errs:
            return ["ledger invalid, refusing to append: %s" % e
                    for e in load_errs]
        size = os.fstat(fh.fileno()).st_size
        if size > 0:
            # Planted: appending onto a ledger whose last line lacks
            # a trailing newline glued the rows together — append
            # exit 0, the ledger then failed check.
            fh.seek(size - 1)
            if fh.read(1) != "\n":
                fh.seek(0, os.SEEK_END)
                fh.write("\n")
        fh.seek(0, os.SEEK_END)
        fh.write(json.dumps(row, sort_keys=True) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    return []


def _selftest():
    cases = []

    def run(name, fn):
        try:
            ok, detail = fn()
        except Exception as e:  # planted case must never traceback-pass
            ok, detail = False, "exception %r" % (e,)
        cases.append((name, ok, detail))

    base = {"unit": "unit-06", "version": "v99",
            "pdf_path": "section-zero/jobs/plans/context/units/unit-06/unit-06-ravi-v99.pdf",
            "pdf_sha256": "a" * 64, "head": "20429a3360d2fa864edecaef780b14d72e0e4c1c",
            "score": 50, "scorer": "noema", "date": "2026-12-19",
            "review_file": "plans/hq/review_u1_u5/NOEMA-U1U5-REVIEW-9999.md"}

    with tempfile.TemporaryDirectory() as td:
        ledger = os.path.join(td, "blind_scores.jsonl")
        with open(ledger, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"header": True, "grandfathered": True}) + "\n")

        def clean_append():
            errs = append_row(ledger, dict(base))
            return (not errs and not check_ledger(ledger)), "errs=%s" % errs
        run("clean append + check passes (exit 0)", clean_append)

        def dup_append():
            row = dict(base, version="v100", score=99,  # same sha, new claim
                       pdf_path=base["pdf_path"].replace("v99", "v100"))
            errs = append_row(ledger, row)
            return bool(errs) and "same-sha refusal" in errs[0], "errs=%s" % errs
        run("planted same-sha append refuses (nonzero)", dup_append)

        def prefix_sha():
            errs = append_row(ledger, dict(base, pdf_sha256="675bf5d1"))
            return bool(errs), "errs=%s" % errs
        run("planted prefix-only sha refuses", prefix_sha)

        def dup_in_file():
            bad = os.path.join(td, "dup.jsonl")
            with open(bad, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(base) + "\n")
                fh.write(json.dumps(dict(base, version="v100")) + "\n")
            errs = check_ledger(bad)
            return any("duplicate pdf_sha256" in e for e in errs), "errs=%s" % errs
        run("planted duplicate sha inside ledger refuses", dup_in_file)

        def byte_mismatch():
            root = os.path.join(td, "root")
            pdf = os.path.join(root, base["pdf_path"])
            os.makedirs(os.path.dirname(pdf))
            with open(pdf, "wb") as fh:
                fh.write(b"not the scored bytes")
            errs = check_ledger(ledger, root=root)
            return any("sha mismatch" in e for e in errs), "errs=%s" % errs
        run("planted byte mismatch vs --root refuses", byte_mismatch)

        def byte_match():
            root = os.path.join(td, "root2")
            pdf = os.path.join(root, base["pdf_path"])
            os.makedirs(os.path.dirname(pdf))
            data = b"scored bytes"
            with open(pdf, "wb") as fh:
                fh.write(data)
            row = dict(base, pdf_sha256=hashlib.sha256(data).hexdigest())
            led2 = os.path.join(td, "ok.jsonl")
            with open(led2, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(row) + "\n")
            errs = check_ledger(led2, root=root)
            return not errs, "errs=%s" % errs
        run("matching bytes under --root passes", byte_match)

        # Plants 2026-12-19 (all exit 0 before the fix).
        def newline_sha():
            errs = append_row(ledger, dict(base, pdf_sha256="b" * 64 + "\n"))
            return bool(errs), "errs=%s" % errs
        run("planted sha trailing newline refuses", newline_sha)

        def bad_date():
            errs = append_row(ledger, dict(base, pdf_sha256="b" * 64,
                                           date="2026-02-30"))
            return bool(errs), "errs=%s" % errs
        run("planted impossible calendar date refuses", bad_date)

        def header_hides_row():
            bad = os.path.join(td, "hdr.jsonl")
            with open(bad, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(dict(base, header=True)) + "\n")
            errs = check_ledger(bad)
            dup = append_row(bad, dict(
                base, version="v100",
                pdf_path=base["pdf_path"].replace("v99", "v100")))
            return bool(errs) and bool(dup), "errs=%s dup=%s" % (errs, dup)
        run("planted header hiding scored row refuses", header_hides_row)

        def append_onto_invalid():
            bad = os.path.join(td, "inv.jsonl")
            with open(bad, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(dict(base, pdf_sha256="A" * 64)) + "\n")
            errs = append_row(bad, dict(base, unit="unit-07"))
            return bool(errs), "errs=%s" % errs
        run("planted append onto uppercase-sha ledger refuses",
            append_onto_invalid)

        def dup_keys_hide():
            bad = os.path.join(td, "dk.jsonl")
            with open(bad, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(base) + "\n")
                fh.write('{"unit":"unit-07","version":"v1","pdf_path":"x.pdf",'
                         '"pdf_sha256":"' + "a" * 64 + '","pdf_sha256":"'
                         + "b" * 64 + '","head":"abc1234","score":1,'
                         '"scorer":"x","date":"2026-12-19",'
                         '"review_file":"r.md"}\n')
            return bool(check_ledger(bad)), "errs=%s" % check_ledger(bad)
        run("planted duplicate JSON keys hiding dup sha refuses",
            dup_keys_hide)

        def root_escape():
            root = os.path.join(td, "root3")
            os.makedirs(root)
            outside = os.path.join(td, "outside.pdf")
            with open(outside, "wb") as fh:
                fh.write(b"outside")
            row = dict(base, pdf_path="../outside.pdf",
                       pdf_sha256=hashlib.sha256(b"outside").hexdigest())
            led = os.path.join(td, "esc.jsonl")
            with open(led, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(row) + "\n")
            errs = check_ledger(led, root=root)
            return bool(errs), "errs=%s" % errs
        run("planted --root dotdot escape refuses", root_escape)

        # Plants 2026-12-19 wake0227 (all exit 0 before the fix).
        def unit_path_mismatch():
            errs = append_row(ledger, dict(
                base, unit="unit-08", version="v8", pdf_sha256="c" * 64,
                pdf_path="section-zero/jobs/plans/context/units/unit-08/"
                         "unit-08-ravi-v8.pdf"))
            # ledger already holds unit-06 v99; use fresh ledger instead
            led = os.path.join(td, "uv.jsonl")
            open(led, "w").close()
            errs = append_row(led, dict(
                base, unit="unit-06", version="v8", pdf_sha256="c" * 64,
                pdf_path="section-zero/jobs/plans/context/units/unit-08/"
                         "unit-08-ravi-v8.pdf"))
            return bool(errs), "errs=%s" % errs
        run("planted unit label vs pdf_path mismatch refuses",
            unit_path_mismatch)

        def version_path_mismatch():
            led = os.path.join(td, "uv2.jsonl")
            open(led, "w").close()
            errs = append_row(led, dict(
                base, unit="unit-08", version="v99", pdf_sha256="d" * 64,
                pdf_path="section-zero/jobs/plans/context/units/unit-08/"
                         "unit-08-ravi-v8.pdf"))
            return bool(errs), "errs=%s" % errs
        run("planted version label vs pdf_path mismatch refuses",
            version_path_mismatch)

        def dup_unit_version():
            led = os.path.join(td, "uv3.jsonl")
            with open(led, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(dict(
                    base, unit="unit-08", version="v8",
                    pdf_path="section-zero/jobs/plans/context/units/"
                             "unit-08/unit-08-ravi-v8.pdf")) + "\n")
            errs = append_row(led, dict(
                base, unit="unit-08", version="v8", score=99,
                pdf_sha256="b" * 64,
                pdf_path="section-zero/jobs/plans/context/units/unit-08/"
                         "unit-08-ravi-v8.pdf"))
            return bool(errs) and "unit+version" in errs[0], "errs=%s" % errs
        run("planted same unit+version new bytes refuses",
            dup_unit_version)

        def review_escape():
            led = os.path.join(td, "uv4.jsonl")
            open(led, "w").close()
            errs = append_row(led, dict(base, pdf_sha256="e" * 64,
                                        review_file="../../etc/passwd"))
            return bool(errs), "errs=%s" % errs
        run("planted review_file escape refuses", review_escape)

        # Plants 2026-12-19 wake0233 (all exit 0 before the fix).
        def alias_and_label_bypasses():
            bad_rows = [
                dict(base, unit="unit-08", version="v08", pdf_sha256="f" * 64,
                     pdf_path="section-zero/jobs/plans/context/units/"
                              "unit-08/unit-08-ravi-v08.pdf"),
                dict(base, unit="unit-8", pdf_sha256="f" * 64),
                dict(base, unit="unit-99", version="v1",
                     pdf_sha256="f" * 64, pdf_path="foo/bar.pdf"),
                dict(base, pdf_sha256="f" * 64,
                     pdf_path="C:\\repo\\unit-06-ravi-v99.pdf"),
                dict(base, pdf_sha256="f" * 64, date="2999-01-01"),
                dict(base, version="v\uff19\uff19", pdf_sha256="f" * 64),
            ]
            errs = [append_row(ledger, r) for r in bad_rows]
            return all(errs), "errs=%s" % errs
        run("planted alias/label/future-date bypasses refuse",
            alias_and_label_bypasses)

        def append_no_trailing_newline():
            led = os.path.join(td, "nonl.jsonl")
            with open(led, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(base))  # no trailing newline
            errs = append_row(led, dict(
                base, unit="unit-07", version="v1", pdf_sha256="1" * 64,
                pdf_path="section-zero/jobs/plans/context/units/unit-07/"
                         "unit-07-ravi-v1.pdf"))
            return not errs and not check_ledger(led), "errs=%s" % errs
        run("append onto no-trailing-newline ledger stays valid",
            append_no_trailing_newline)

    failed = 0
    for name, ok, detail in cases:
        print("%s %s (%s)" % ("PASS" if ok else "FAIL", name, detail))
        failed += 0 if ok else 1
    print("selftest: %d/%d passed" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


def main(argv):
    if argv == ["--selftest"]:
        return _selftest()
    if len(argv) >= 2 and argv[0] == "check":
        root = None
        rest = argv[2:]
        if rest[:1] == ["--root"] and len(rest) == 2:
            root = rest[1]
        elif rest:
            print(__doc__, file=sys.stderr)
            return 2
        try:
            errs = check_ledger(argv[1], root=root)
        except OSError as e:
            print("unreadable: %s" % e, file=sys.stderr)
            return 2
        for e in errs:
            print("REFUSE %s" % e)
        print("blind_ledger_check: %s (%d refusal(s))"
              % ("OK" if not errs else "REFUSED", len(errs)), file=sys.stderr)
        return 1 if errs else 0
    if len(argv) == 3 and argv[0] == "append":
        try:
            row = _strict_loads(argv[2])
        except ValueError as e:
            print("row is not JSON: %s" % e, file=sys.stderr)
            return 2
        try:
            errs = append_row(argv[1], row)
        except OSError as e:
            print("unwritable: %s" % e, file=sys.stderr)
            return 2
        for e in errs:
            print("REFUSE %s" % e)
        if not errs:
            print("appended %s %s sha %s" % (row["unit"], row["version"],
                                             row["pdf_sha256"][:8]))
        return 1 if errs else 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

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
import hashlib
import json
import os
import re
import sys
import tempfile

FIELDS = {"unit", "version", "pdf_path", "pdf_sha256", "head", "score",
          "scorer", "date", "review_file"}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
HEAD_RE = re.compile(r"^[0-9a-f]{7,40}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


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
    if not isinstance(sha, str) or not SHA256_RE.match(sha):
        errs.append("pdf_sha256 is not full 64-hex (prefix-only refused): %r" % (sha,))
    head = row.get("head")
    if not isinstance(head, str) or not HEAD_RE.match(head):
        errs.append("head is not a git sha: %r" % (head,))
    score = row.get("score")
    if not isinstance(score, int) or isinstance(score, bool) or not 0 <= score <= 100:
        errs.append("score is not an int in 0..100: %r" % (score,))
    date = row.get("date")
    if not isinstance(date, str) or not DATE_RE.match(date):
        errs.append("date is not YYYY-MM-DD: %r" % (date,))
    for f in ("unit", "version", "pdf_path", "scorer", "review_file"):
        if not isinstance(row.get(f), str) or not row[f].strip():
            errs.append("%s is not a non-empty string: %r" % (f, row.get(f)))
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
                obj = json.loads(line)
            except ValueError as e:
                errs.append("line %d: invalid JSON (%s)" % (lineno, e))
                continue
            if isinstance(obj, dict) and obj.get("header") is True:
                if lineno != 1:
                    errs.append("line %d: header row only allowed at line 1" % lineno)
                continue
            rows.append((lineno, obj))
    return rows, errs


def check_ledger(path, root=None):
    rows, errs = load_ledger(path)
    seen = {}
    for lineno, row in rows:
        for e in row_errors(row):
            errs.append("line %d: %s" % (lineno, e))
        sha = row.get("pdf_sha256") if isinstance(row, dict) else None
        if isinstance(sha, str) and SHA256_RE.match(sha):
            if sha in seen:
                errs.append("line %d: duplicate pdf_sha256 %s (first at line %d) "
                            "— same-sha refusal" % (lineno, sha, seen[sha]))
            else:
                seen[sha] = lineno
            if root:
                pdf = os.path.join(root, row.get("pdf_path", ""))
                if not os.path.isfile(pdf):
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
    if os.path.exists(path):
        rows, load_errs = load_ledger(path)
        if load_errs:
            return ["ledger unreadable: %s" % e for e in load_errs]
        for lineno, existing in rows:
            if isinstance(existing, dict) and \
                    existing.get("pdf_sha256") == row["pdf_sha256"]:
                return ["same-sha refusal: pdf_sha256 %s already in ledger "
                        "at line %d (%s %s scored %s by %s); identical bytes "
                        "are not blind-scored twice"
                        % (row["pdf_sha256"], lineno, existing.get("unit"),
                           existing.get("version"), existing.get("score"),
                           existing.get("scorer"))]
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")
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
            "pdf_path": "section-zero/jobs/plans/context/units/unit-06/x.pdf",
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
            row = dict(base, version="v100", score=99)  # same sha, new claim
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
            row = json.loads(argv[2])
        except ValueError as e:
            print("row is not JSON: %s" % e, file=sys.stderr)
            return 2
        errs = append_row(argv[1], row)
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
